"""Audit the signed attraction lemmas and pressure history without arithmetic replay."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import generate_sealed37 as sealed
import generate_wide50 as wide
from audit_wide58 import printed

def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, why):
    if not ok: raise ValueError(why)

def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'evidence'): p.add_argument('--' + n, type=Path, required=True)
    a = p.parse_args(); root, e = a.research.resolve(), a.evidence.resolve()
    tools = Path(__file__).resolve().parent
    sys.path[:0] = [str(root), str(root / 'evidence/extensions/sensitivity')]
    import campaign as c
    from shared import statement
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text())['public_key'], validate=True))
    def signed(raw):
        d = json.loads(raw); require(set(d) == {'payload', 'signature'}, 'signature shape')
        pub.verify(base64.b64decode(d['signature'], validate=True), canonical(d['payload']))
        return d['payload']
    m = signed((e / 'manifest.json').read_bytes())
    require(m['format'] == 'floquet-recovery-62-1' and m['audit_sha256'] == sha(Path(__file__).read_bytes()), 'manifest')
    files = {f.relative_to(e).as_posix(): f for f in e.rglob('*') if f.is_file() and f != e / 'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files) == set(m['files']), 'file set')
    for n, f in files.items(): require(sha(f.read_bytes()) == m['files'][n], 'file ' + n)
    for n, h in m['tools'].items():
        require(Path(n).name == n and sha((tools / n).read_bytes()) == h, 'tool ' + n)
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    prefix = 'research/floquet-formal-v47/evidence/extensions/'
    def gitshow(n):
        require('..' not in n and re.fullmatch('[0-9a-f]{40}', m['baseline_commit']), 'git reference')
        return subprocess.check_output(['git', 'show', m['baseline_commit'] + ':' + prefix + n], cwd=top)
    def historical(folder, name):
        manifest = signed(gitshow(folder + '/manifest.json'))
        raw = gitshow(folder + '/' + name)
        require(manifest['files'][name] == sha(raw), 'historical file ' + name)
        return raw
    baseline = signed(gitshow('wide50/manifest.json'))
    core = historical('sealed44', 'core.jsonl').splitlines(keepends=True)
    centers = historical('ledger46', 'sealed-centers.jsonl').splitlines(keepends=True)
    require(len(core) == 94 and len(centers) == 48, 'historical counts')
    def node(name, raw):
        d = signed(raw); b, r = d['binding'], d['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0 and
                b.get('module', name) == name and re.fullmatch('[0-9a-f]{64}', r['olean_sha256']), 'node ' + name)
        return (name, sha(raw), r['olean_sha256'])
    core_nodes = [node(signed(raw)['binding']['module'], raw) for raw in core]
    center_nodes = [node(f'CenterBlock{k*50:04d}', raw) for k, raw in enumerate(centers)]
    others = [('ConcreteLedger28', 'analytic56', 'concrete28.receipt.json'),
              ('SignedReturnJoint53b', 'analytic53', 'return53b.receipt.json'),
              ('ReturnFloquet54', 'analytic55', 'return54.receipt.json'),
              ('ReturnInterior55', 'analytic55', 'return55.receipt.json'),
              ('ReturnLedger56', 'analytic56', 'return56.receipt.json')]
    deps = core_nodes + [node(n, historical(f, p)) for n, f, p in others] + center_nodes
    expected = [('SectionAttraction60', ['FloquetReturnData.section_return_attracts']),
                ('AttractionLedger61', ['FloquetReturnData.validated_section_attracts']),
                ('AttractionShards62', ['FloquetReturnData.sharded_section_attracts',
                                        'FloquetConcreteLedger.concrete_attraction_if_steps'])]
    records = [json.loads(line) for line in (e / 'objects.jsonl').read_text(encoding='utf-8').splitlines()]
    require([x['module'] for x in records] == [n for n, _ in expected], 'object order')
    for obj, (name, roots) in zip(records, expected, strict=True):
        raw, log = obj['receipt'].encode(), obj['log'].encode()
        d = signed(raw); b, r = d['binding'], d['result']
        require(b['module'] == name and b['commit'] == baseline['origin_commit'] and
            b['lean']['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
            b['mathlib'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
            b['runner_sha256'] == m['tools']['run_attraction61.py'] and
            b['prior_runner_sha256'] == sha((tools / 'run_ledger57.py').read_bytes()) and
            b['source_sha256'] == sha((tools / (name + '.lean')).read_bytes()) and
            b['dependencies_sha256'] == sha(canonical(deps)) and b['roots'] == roots and
            b['memory_mib'] == 2400 and b['timeout_seconds'] == 600, 'binding ' + name)
        require(not c.FORBIDDEN.search((tools / (name + '.lean')).read_text(encoding='utf-8')) and
            r['status'] == 'accepted' and r['exit_code'] == 0 and r['log_sha256'] == sha(log) and
            printed(log) == r['roots'] and set(r['roots']) == set(roots) and
            all(set(x) <= {'Classical.choice', 'Quot.sound', 'propext'} for x in r['roots'].values()), 'verdict ' + name)
        deps.append((name, sha(raw), r['olean_sha256']))

    pressure = [json.loads(line) for line in (e / 'pressure59.jsonl').read_text(encoding='utf-8').splitlines()]
    require(len(pressure) == m['pressure_count'] == 35, 'pressure count')
    seen = set()
    for obj in pressure:
        name, raw, log = obj['module'], obj['receipt'].encode(), obj['log'].encode()
        d = signed(raw); b, r = d['binding'], d['result']; first = int(name.removeprefix('WideChunk'))
        require(name == f'WideChunk{first:04d}' and name not in seen, 'duplicate pressure'); seen.add(name)
        rows, inputs = [], []
        for k in range(first, first + wide.width(first)):
            f = root / 'evidence/rows' / f'{k:04d}'
            row, receipt = (f / f'Row{k:04d}.lean').read_bytes(), (f / 'receipt.json').read_bytes()
            q = signed(receipt); qb = q['binding']
            require(q['status'] == 'accepted' and q['exit_code'] == 0 and qb['index'] == k and
                qb['source_sha256'] == sha(row) and qb['statement_sha256'] ==
                sha(statement(row.decode().replace('\r\n', '\n'), k).encode()), 'row')
            rows.append(row); inputs.append(dict(index=k, receipt_sha256=sha(receipt), source_sha256=sha(row),
                statement_sha256=qb['statement_sha256'], input_row_sha256=qb['input_row_sha256']))
        source, expected_roots = wide.chunk(first, rows, root / 'evidence/extensions/sensitivity')
        require(b['module'] == name and b['kind'] == 'chunk' and b['roots'] == expected_roots and b['inputs'] == inputs and
            b['source_sha256'] == sha(sealed.chunk(source).encode()) and
            b['dependencies_sha256'] == sha(canonical(core_nodes + [center_nodes[first//50]])) and
            b['identity']['runner_sha256'] == baseline['tools']['run_wide51.py'] and
            b['identity']['generator_sha256'] == baseline['tools']['generate_wide50.py'] and
            b['identity']['commit'] == baseline['origin_commit'] and r['status'] == 'memory_pressure' and
            r['exit_code'] == -1 and r['peak_working_set_bytes'] == 0 and 0 <= r['seconds'] < 1 and
            r['log_sha256'] == sha(log) and log == b'Insufficient available memory before launch.\n', 'pressure ' + name)

    plan = signed((e / 'adaptive-plan.json').read_bytes())
    require(plan['scheduler_sha256'] == m['tools']['run_wide_adaptive59.py'] and
        plan['runner_sha256'] == baseline['tools']['run_wide51.py'] and plan['commit'] == baseline['origin_commit'], 'plan')
    jobs = (e / 'adaptive-jobs.jsonl').read_text(encoding='utf-8').splitlines()
    require(len(jobs) == m['scheduler_jobs'], 'scheduler count')
    for line in jobs:
        obj = json.loads(line); job = signed(obj['receipt'].encode())
        require(job['plan_sha256'] == sha(canonical(plan)) and job['log_sha256'] == sha(obj['log'].encode()) and
                job['status'] == 'accepted' and job['exit_code'] == 0 and job['verify_only'], 'adaptive job')
    print('VERIFIED 4 attraction roots,', len(pressure), 'preflight failures and adaptive receipts')

if __name__ == '__main__': main()
