"""Check the signed return-map proofs, exact dependencies and preserved failures."""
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
    'return54': {'FloquetReturnData.projected_matrix_norm', 'FloquetReturnData.returnOnSection_certified_norm'},
    'return55': {'FloquetReturnData.center_crossing_residual_half', 'FloquetReturnData.section_fixed_point_interior',
                 'FloquetReturnData.returnOnSection_fixed_derivative', 'FloquetReturnData.section_floquet_return_simple'},
}
def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, message):
    if not ok: raise ValueError(message)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--tools', type=Path, default=Path(__file__).resolve().parent)
    a = p.parse_args()
    root, e, tools = (v.resolve() for v in (a.research, a.evidence, a.tools))
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text(encoding='utf-8'))['public_key'], validate=True))
    def signed(raw):
        d = json.loads(raw)
        require(set(d) == {'payload', 'signature'}, 'signature shape')
        pub.verify(base64.b64decode(d['signature'], validate=True), canonical(d['payload']))
        return d['payload']
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    def gitshow(commit, path):
        return subprocess.check_output(['git', 'show', commit + ':research/floquet-formal-v47/evidence/extensions/' + path], cwd=top)
    m = signed((e / 'manifest.json').read_bytes())
    require(m['format'] == 'floquet-return-55-1' and m['audit_sha256'] == sha(Path(__file__).read_bytes()), 'manifest')
    files = {f.relative_to(e).as_posix(): f for f in e.rglob('*') if f.is_file() and f != e / 'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files) == set(m['files']), 'files')
    for n, f in files.items(): require(sha(f.read_bytes()) == m['files'][n], 'file ' + n)
    for n, h in m['tools'].items():
        require(Path(n).name == n and sha((tools / n).read_bytes()) == h, 'tool ' + n)
    old_raw = gitshow(m['analytic_commit'], 'analytic53/manifest.json')
    require(sha(old_raw) == m['analytic_manifest_sha256'], 'previous manifest')
    old = signed(old_raw)
    sm = signed(gitshow(old['sealed_commit'], 'sealed44/manifest.json'))
    cr = gitshow(old['sealed_commit'], 'sealed44/core.jsonl')
    require(sha(cr) == sm['files']['core.jsonl'], 'core')
    deps = []
    for raw in cr.splitlines(keepends=True):
        d = signed(raw); b, r = d['binding'], d['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0, 'core verdict')
        deps.append((b['module'], sha(raw), r['olean_sha256']))
    require(len(deps) == 94, 'core count')
    r53 = gitshow(m['analytic_commit'], 'analytic53/return53b.receipt.json')
    d53 = signed(r53); b53, v53 = d53['binding'], d53['result']
    s53 = gitshow(m['analytic_commit'], 'analytic53/return53b.lean')
    require(sha(s53) == b53['source_sha256'] == sha((tools / 'SignedReturnJoint53b.lean').read_bytes()) and
            b53['dependencies_sha256'] == sha(canonical(deps)) and v53['status'] == 'accepted' and
            b53['runner_sha256'] == old['tools']['run_return53b.py'], 'previous return')
    deps.append(('SignedReturnJoint53b', sha(r53), v53['olean_sha256']))
    for label in ('return54', 'return55'):
        raw = (e / (label + '.receipt.json')).read_bytes()
        d = signed(raw); b, r = d['binding'], d['result']
        source = (e / (label + '.lean')).read_bytes()
        runner = 'run_' + label + '.py'
        require(b['commit'] == old['origin_commit'] and b['lean']['git'] == LEAN and b['mathlib'] == MATHLIB and
                b['runner_sha256'] == m['tools'][runner] and b['source_sha256'] == sha(source) and
                b['dependencies_sha256'] == sha(canonical(deps)) and set(b['roots']) == ROOTS[label] and
                not re.search(rb'\b(?:sorry|admit|sorryAx)\b', source), 'binding ' + label)
        if label == 'return54':
            require(b['prior_runner_sha256'] == old['tools']['run_return53b.py'] and
                    source == (tools / 'ReturnFloquet54.lean').read_bytes(), '54 predecessor')
        else:
            require(b['prior_runner_sha256'] == m['tools']['run_return54.py'] and
                    b['older_runner_sha256'] == old['tools']['run_return53b.py'], '55 predecessor')
        log = (e / (label + '.log')).read_bytes()
        require(r['status'] == 'accepted' and r['exit_code'] == 0 and r['log_sha256'] == sha(log) and
                set(r['roots']) == ROOTS[label] and all(set(v) <= ALLOWED for v in r['roots'].values()), 'verdict ' + label)
        text = log.decode().replace('\r\n', '\n')
        found = {n: sorted(x.strip() for x in v.split(',') if x.strip()) for n, v in
                 re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", text, re.M)}
        found.update({n: [] for n in re.findall(r"^'([^']+)' does not depend on any axioms$", text, re.M)})
        require(found == r['roots'], 'printed roots ' + label)
        if label == 'return54': deps.append(('ReturnFloquet54', sha(raw), r['olean_sha256']))
    for label, rec in m['failed'].items():
        d = signed((e / (label + '.receipt.json')).read_bytes()); b, r = d['binding'], d['result']
        require(b['source_sha256'] == sha((e / (label + '.lean')).read_bytes()) and
                b['runner_sha256'] == m['tools'][rec['runner']] and r['status'] != 'accepted' and r['exit_code'] != 0 and
                r['log_sha256'] == rec['original_log_sha256'] and
                sha((e / (label + '.log')).read_bytes()) == rec['published_log_sha256'], 'failed attempt ' + label)
    print('VERIFIED', len(ROOTS['return54']) + len(ROOTS['return55']), 'new roots and',
          len(m['failed']), 'failed attempts')

if __name__ == '__main__': main()
