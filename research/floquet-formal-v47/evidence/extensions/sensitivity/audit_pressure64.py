"""Verify a retained memory-pressure failure and its successful exact retry."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import generate_sealed37 as sealed
import generate_wide50 as wide
from audit_wide58 import printed

def sha(x): return hashlib.sha256(x).hexdigest()
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, why):
    if not ok: raise ValueError(why)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True); p.add_argument('--evidence', type=Path, required=True)
    a = p.parse_args(); root, e = a.research.resolve(), a.evidence.resolve()
    sys.path[:0] = [str(root), str(root / 'evidence/extensions/sensitivity')]
    import campaign as c
    from shared import statement
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text())['public_key'], validate=True))
    def signed(raw):
        d = json.loads(raw); require(set(d) == {'payload', 'signature'}, 'shape')
        pub.verify(base64.b64decode(d['signature'], validate=True), canonical(d['payload']))
        return d['payload']
    m = signed((e / 'manifest.json').read_bytes())
    require(m['format'] == 'floquet-pressure-64-1' and m['audit_sha256'] == sha(Path(__file__).read_bytes()), 'manifest')
    files = {f.relative_to(e).as_posix(): f for f in e.rglob('*') if f.is_file() and f != e / 'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files) == set(m['files']) and
            all(sha(f.read_bytes()) == m['files'][n] for n, f in files.items()), 'files')
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    prefix = 'research/floquet-formal-v47/evidence/extensions/'
    def gitshow(commit, name):
        return subprocess.check_output(['git', 'show', commit + ':' + prefix + name], cwd=top)
    def historical(folder, name):
        manifest = signed(gitshow(m['baseline_commit'], folder + '/manifest.json'))
        raw = gitshow(m['baseline_commit'], folder + '/' + name)
        require(sha(raw) == manifest['files'][name], 'historical file')
        return raw
    baseline = signed(gitshow(m['baseline_commit'], 'wide50/manifest.json'))
    core = historical('sealed44', 'core.jsonl').splitlines(keepends=True)
    centers = historical('ledger46', 'sealed-centers.jsonl').splitlines(keepends=True)
    def node(raw):
        d = signed(raw); b, r = d['binding'], d['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0, 'dependency')
        return (b['module'], sha(raw), r['olean_sha256'])
    deps = [node(x) for x in core] + [node(centers[720//50])]
    raw = (e / 'failure.receipt.json').read_bytes(); d = signed(raw); b, r = d['binding'], d['result']
    rows, inputs = [], []
    for k in range(720, 720 + wide.width(720)):
        f = root / 'evidence/rows' / f'{k:04d}'
        row, receipt = (f / f'Row{k:04d}.lean').read_bytes(), (f / 'receipt.json').read_bytes()
        q = signed(receipt); qb = q['binding']
        require(q['status'] == 'accepted' and q['exit_code'] == 0 and qb['index'] == k and
                qb['source_sha256'] == sha(row) and qb['statement_sha256'] ==
                sha(statement(row.decode().replace('\r\n', '\n'), k).encode()), 'row')
        rows.append(row); inputs.append(dict(index=k, receipt_sha256=sha(receipt), source_sha256=sha(row),
            statement_sha256=qb['statement_sha256'], input_row_sha256=qb['input_row_sha256']))
    source, roots = wide.chunk(720, rows, root / 'evidence/extensions/sensitivity')
    log = (e / 'failure.log').read_bytes()
    require(b['module'] == 'WideChunk0720' and b['kind'] == 'chunk' and b['roots'] == roots and b['inputs'] == inputs and
        b['source_sha256'] == sha(sealed.chunk(source).encode()) and b['dependencies_sha256'] == sha(canonical(deps)) and
        b['identity']['commit'] == baseline['origin_commit'] and
        b['identity']['runner_sha256'] == baseline['tools']['run_wide51.py'] and
        b['identity']['generator_sha256'] == baseline['tools']['generate_wide50.py'] and
        r['status'] == 'memory_pressure' and r['exit_code'] != 0 and r['peak_working_set_bytes'] > 0 and
        r['seconds'] > 0 and r['log_sha256'] == sha(log), 'failure binding')
    retry_manifest = signed((e.parent / 'wide58d/manifest.json').read_bytes())
    bundle = (e.parent / 'wide58d/objects.jsonl').read_bytes()
    require(sha(bundle) == retry_manifest['files']['objects.jsonl'], 'retry bundle')
    retry = next(x for x in map(json.loads, bundle.splitlines()) if x['module'] == 'WideChunk0720')
    rr = signed(retry['receipt'].encode()); result = rr['result']
    require(rr['binding'] == b and result['status'] == 'accepted' and result['exit_code'] == 0 and
        result['log_sha256'] == sha(retry['log'].encode()) and printed(retry['log'].encode()) == result['roots'] and
        all(set(v) <= {'Classical.choice', 'Quot.sound', 'propext'} for v in result['roots'].values()), 'retry')
    print('VERIFIED pressure failure and exact accepted retry', b['module'])

if __name__ == '__main__': main()
