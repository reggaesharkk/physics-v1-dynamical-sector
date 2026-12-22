"""Verify signed analytic verdicts, their source bindings and sanitized logs."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

LEAN = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB = '56a005855ea17e0b0958f73ec801ae140b0a1679'
ALLOWED = {'Classical.choice', 'Quot.sound', 'propext'}
ROOTS = {
    'joint50': {'FloquetBridge.hasFDerivAt_uncurry_of_time',
        'FloquetReturnData.signedCap_joint_continuousAt', 'FloquetReturnData.signedCap_joint_hasFDerivAt'},
    'implicit50': {'FloquetBridge.hasFDerivAt_implicit_of_continuous'},
    'crossing52d': {'FloquetBridge.hasFDerivAt_uncurry_of_time',
        'FloquetReturnData.signedCap_joint_continuousAt', 'FloquetReturnData.signedCap_joint_hasFDerivAt',
        'FloquetBridge.hasFDerivAt_implicit_of_continuous', 'FloquetReturnData.crossingTime_hasFDerivAt'},
    'return53b': {'FloquetBridge.hasFDerivAt_uncurry_of_time',
        'FloquetReturnData.signedCap_joint_continuousAt', 'FloquetReturnData.signedCap_joint_hasFDerivAt',
        'FloquetBridge.hasFDerivAt_implicit_of_continuous', 'FloquetReturnData.crossingTime_hasFDerivAt',
        'FloquetBridge.returnOnSection_certified_joint'},
}


def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(obj): return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, message):
    if not ok: raise ValueError(message)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--tools', type=Path, default=Path(__file__).resolve().parent)
    a = p.parse_args()
    root, e, tools = (x.resolve() for x in (a.research, a.evidence, a.tools))
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text(encoding='utf-8'))['public_key'], validate=True))
    def signed(raw):
        d = json.loads(raw)
        require(set(d) == {'payload', 'signature'}, 'signature shape')
        pub.verify(base64.b64decode(d['signature'], validate=True), canonical(d['payload']))
        return d['payload']
    manifest = signed((e / 'manifest.json').read_bytes())
    require(manifest['format'] == 'floquet-analytic-53-1' and
            manifest['tools']['audit_analysis53.py'] == sha(Path(__file__).read_bytes()), 'manifest')
    files = {f.relative_to(e).as_posix(): f for f in e.rglob('*') if f.is_file() and f != e / 'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files) == set(manifest['files']), 'files')
    for n, f in files.items(): require(sha(f.read_bytes()) == manifest['files'][n], 'file ' + n)
    for n, h in manifest['tools'].items():
        require(Path(n).name == n and sha((tools / n).read_bytes()) == h, 'tool ' + n)

    prefix = 'research/floquet-formal-v47/evidence/extensions/sealed44/'
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    def old(n): return subprocess.check_output(['git', 'show', manifest['sealed_commit'] + ':' + prefix + n], cwd=top)
    sealed = signed(old('manifest.json'))
    core = old('core.jsonl')
    require(sha(core) == sealed['files']['core.jsonl'], 'sealed core')
    deps = []
    for raw in core.splitlines(keepends=True):
        d = signed(raw); b, r = d['binding'], d['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0, 'core verdict')
        deps.append((b['module'], sha(raw), r['olean_sha256']))
    require(len(deps) == 94, 'core count')
    require(set(manifest['accepted']) == set(ROOTS), 'accepted labels')
    for label, item in {**manifest['accepted'], **manifest['failed']}.items():
        d = signed((e / (label + '.receipt.json')).read_bytes()); b, r = d['binding'], d['result']
        source = (e / (label + '.lean')).read_bytes()
        require(b['source_sha256'] == sha(source) == item['source_sha256'] and
            b['lean']['git'] == LEAN and b['mathlib'] == MATHLIB and
            b['runner_sha256'] == manifest['tools'][item['runner']], 'source binding ' + label)
        require(not re.search(rb'\b(?:sorry|admit|sorryAx)\b', source), 'forbidden source ' + label)
        if 'dependencies_sha256' in b:
            require(b['commit'] == manifest['origin_commit'] and b['dependencies_sha256'] == sha(canonical(deps)),
                    'dependencies ' + label)
        log = (e / (label + '.log')).read_bytes()
        require(r['log_sha256'] == item['original_log_sha256'] and sha(log) == item['published_log_sha256'],
                'log binding ' + label)
        if label in ROOTS:
            require(r['status'] == 'accepted' and r['exit_code'] == 0 and set(r['roots']) == ROOTS[label] and
                all(set(v) <= ALLOWED for v in r['roots'].values()), 'verdict ' + label)
            found = {n: sorted(x.strip() for x in v.split(',') if x.strip()) for n, v in
                re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", log.decode(), re.M)}
            found.update({n: [] for n in re.findall(r"^'([^']+)' does not depend on any axioms$", log.decode(), re.M)})
            require(found == r['roots'], 'printed roots ' + label)
        else:
            require(r['status'] == item['status'] and r['status'] != 'accepted' and r['exit_code'] != 0,
                    'failed verdict ' + label)
    print('VERIFIED', len(ROOTS), 'accepted analytic artifacts and', len(manifest['failed']), 'failed attempts')


if __name__ == '__main__': main()
