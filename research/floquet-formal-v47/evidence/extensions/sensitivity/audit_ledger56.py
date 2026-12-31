"""Audit the concrete-return lifting proof and its exact signed predecessors."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ROOTS = {'FloquetReturnData.validated_floquet_return_simple',
         'FloquetReturnData.sharded_floquet_return_simple',
         'FloquetConcreteLedger.concrete_return_if_steps'}
ALLOWED = {'Classical.choice', 'Quot.sound', 'propext'}
LEAN = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB = '56a005855ea17e0b0958f73ec801ae140b0a1679'

def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(obj): return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, message):
    if not ok: raise ValueError(message)

def printed(log):
    text = log.decode().replace('\r\n', '\n')
    found = {n: sorted(x.strip() for x in v.split(',') if x.strip()) for n, v in
             re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", text, re.M)}
    found.update({n: [] for n in re.findall(r"^'([^']+)' does not depend on any axioms$", text, re.M)})
    return found

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--tools', type=Path, default=Path(__file__).resolve().parent)
    a = p.parse_args()
    root, e, tools = (x.resolve() for x in (a.research, a.evidence, a.tools))
    sys.path[:0] = [str(tools), str(root), str(root / 'evidence/extensions/sensitivity')]
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text())['public_key'], validate=True))
    def signed(raw):
        d = json.loads(raw)
        require(set(d) == {'payload', 'signature'}, 'signature shape')
        pub.verify(base64.b64decode(d['signature'], validate=True), canonical(d['payload']))
        return d['payload']
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    prefix = ':research/floquet-formal-v47/evidence/extensions/'
    def gitshow(commit, path):
        require(re.fullmatch('[0-9a-f]{40}', commit), 'commit')
        return subprocess.check_output(['git', 'show', commit + prefix + path], cwd=top)
    m = signed((e / 'manifest.json').read_bytes())
    require(m['format'] == 'floquet-ledger-56-1' and m['audit_sha256'] == sha(Path(__file__).read_bytes()), 'manifest')
    files = {f.relative_to(e).as_posix(): f for f in e.rglob('*') if f.is_file() and f != e / 'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files) == set(m['files']), 'files')
    for n, f in files.items(): require(sha(f.read_bytes()) == m['files'][n], 'file ' + n)
    for n, h in m['tools'].items():
        require(Path(n).name == n and sha((tools / n).read_bytes()) == h, 'tool ' + n)
    oldraw = gitshow(m['previous_commit'], 'analytic55/manifest.json')
    require(sha(oldraw) == m['previous_manifest_sha256'], 'previous manifest')
    old = signed(oldraw)
    require(subprocess.run(['git', 'merge-base', '--is-ancestor', m['baseline_commit'], m['previous_commit']],
                           cwd=top).returncode == 0, 'baseline ancestry')
    baseline = signed(gitshow(m['baseline_commit'], 'wide50/manifest.json'))
    sealed = signed(gitshow(baseline['sealed_commit'], 'sealed44/manifest.json'))
    core = gitshow(baseline['sealed_commit'], 'sealed44/core.jsonl')
    require(sha(core) == sealed['files']['core.jsonl'], 'core hash')
    deps = []
    for raw in core.splitlines(keepends=True):
        d = signed(raw); b, r = d['binding'], d['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0, 'core verdict')
        deps.append((b['module'], sha(raw), r['olean_sha256']))
    require(len(deps) == 94, 'core count')
    raw53 = gitshow(old['analytic_commit'], 'analytic53/return53b.receipt.json')
    d53 = signed(raw53); b53, r53 = d53['binding'], d53['result']
    require(b53['dependencies_sha256'] == sha(canonical(deps)) and r53['status'] == 'accepted', '53')
    deps.append(('SignedReturnJoint53b', sha(raw53), r53['olean_sha256']))
    for label, name in (('return54', 'ReturnFloquet54'), ('return55', 'ReturnInterior55')):
        raw = gitshow(m['previous_commit'], 'analytic55/' + label + '.receipt.json')
        d = signed(raw); b, r = d['binding'], d['result']
        source = gitshow(m['previous_commit'], 'analytic55/' + label + '.lean')
        log = gitshow(m['previous_commit'], 'analytic55/' + label + '.log')
        require(sha(source) == b['source_sha256'] and sha(log) == r['log_sha256'] and
                b['dependencies_sha256'] == sha(canonical(deps)) and r['status'] == 'accepted' and
                r['exit_code'] == 0 and printed(log) == r['roots'], label)
        deps.append((name, sha(raw), r['olean_sha256']))
    ledgerraw = (e / 'concrete28.receipt.json').read_bytes()
    dl = signed(ledgerraw); bl, rl = dl['binding'], dl['result']
    ledger_source = (e / 'concrete28.lean').read_bytes()
    original = gitshow(baseline['origin_commit'], 'sensitivity/ConcreteLedger28.lean').decode().replace('\r\n', '\n')
    lines = original.splitlines()
    imports = [i for i, line in enumerate(lines) if re.match(r'^import\s+', line)]
    for i in imports: lines[i] = 'public ' + lines[i]
    pos = imports[-1] + 1 if imports else 0
    lines[pos:pos] = ['', '@[expose] public section', '']
    ported = ('module\n' + '\n'.join(lines) + '\nend\n').encode()
    require(bl['module'] == 'ConcreteLedger28' and bl['kind'] == 'ledger' and
            bl['inputs']['original_source_sha256'] == sha(original.encode()) and
            ledger_source == ported and sha(ledger_source) == bl['source_sha256'] and
            sha((e / 'concrete28.log').read_bytes()) == rl['log_sha256'] and
            printed((e / 'concrete28.log').read_bytes()) == rl['roots'] and
            rl['status'] == 'accepted' and rl['exit_code'] == 0, 'concrete ledger')
    ledger = signed(gitshow(baseline['ledger_commit'], 'ledger46/manifest.json'))
    centers = gitshow(baseline['ledger_commit'], 'ledger46/sealed-centers.jsonl')
    require(sha(centers) == ledger['files']['sealed-centers.jsonl'], 'center manifest')
    center_deps = []
    for raw in centers.splitlines(keepends=True):
        d = signed(raw); b, r = d['binding'], d['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0, 'center verdict')
        center_deps.append((b['module'], sha(raw), r['olean_sha256']))
    require(len(center_deps) == 48 and bl['dependencies_sha256'] == sha(canonical(deps[:94] + center_deps)), 'ledger dependencies')
    deps.append(('ConcreteLedger28', sha(ledgerraw), rl['olean_sha256']))
    d = signed((e / 'return56.receipt.json').read_bytes()); b, r = d['binding'], d['result']
    source, log = (e / 'return56.lean').read_bytes(), (e / 'return56.log').read_bytes()
    require(b['commit'] == baseline['origin_commit'] and b['lean']['git'] == LEAN and b['mathlib'] == MATHLIB and
            b['runner_sha256'] == m['tools']['run_ledger56b.py'] and
            b['prior_runner_sha256'] == old['tools']['run_return55.py'] and
            b['source_sha256'] == sha(source) == m['tools']['ReturnLedger56.lean'] and
            b['dependencies_sha256'] == sha(canonical(deps)) and set(b['roots']) == ROOTS and
            not re.search(rb'\b(?:sorry|admit|sorryAx)\b', source), 'return binding')
    require(r['status'] == 'accepted' and r['exit_code'] == 0 and sha(log) == r['log_sha256'] and
            printed(log) == r['roots'] and set(r['roots']) == ROOTS and
            all(set(x) <= ALLOWED for x in r['roots'].values()), 'return verdict')
    for label, f in m['failed'].items():
        d = signed((e / (label + '.receipt.json')).read_bytes()); b, r = d['binding'], d['result']
        require(b['source_sha256'] == sha((e / (label + '.lean')).read_bytes()) and
                b['runner_sha256'] == m['tools'][f['runner']] and r['status'] != 'accepted' and
                r['exit_code'] != 0 and r['log_sha256'] == f['original_log_sha256'] and
                sha((e / (label + '.log')).read_bytes()) == f['published_log_sha256'], 'failed attempt')
    print('VERIFIED', len(ROOTS), 'conditional return roots and', len(m['failed']), 'failed attempts')

if __name__ == '__main__': main()
