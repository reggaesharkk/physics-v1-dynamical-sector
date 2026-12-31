"""Reconstruct and audit incremental wide certificates without arithmetic replay."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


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
    root, e, tools = (v.resolve() for v in (a.research, a.evidence, a.tools))
    sys.path[:0] = [str(tools), str(root), str(root / 'evidence/extensions/sensitivity')]
    import generate_wide50 as wide
    import generate_sealed37 as sealed
    from shared import statement
    public = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text(encoding='utf-8'))['public_key'], validate=True))
    def signed(raw):
        d = json.loads(raw)
        require(set(d) == {'payload', 'signature'}, 'signature shape')
        public.verify(base64.b64decode(d['signature'], validate=True), canonical(d['payload']))
        return d['payload']
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    def gitshow(commit, path): return subprocess.check_output(['git', 'show', commit + ':' + path], cwd=top)
    prefix = 'research/floquet-formal-v47/evidence/extensions/'
    manifest = signed((e / 'manifest.json').read_bytes())
    require(manifest['format'] == 'floquet-wide-increment-56-1' and
            manifest['audit_sha256'] == sha(Path(__file__).read_bytes()) and
            manifest['test_sha256'] == sha((tools / 'test_audit_wide56.py').read_bytes()), 'manifest')
    files = {f.relative_to(e).as_posix(): f for f in e.rglob('*') if f.is_file() and f != e / 'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files) == set(manifest['files']), 'files')
    for n, f in files.items(): require(sha(f.read_bytes()) == manifest['files'][n], 'file ' + n)
    previous_raw = gitshow(manifest['previous_commit'], prefix + 'wide54/manifest.json')
    require(sha(previous_raw) == manifest['previous_manifest_sha256'], 'previous manifest')
    previous = signed(previous_raw)
    require(previous['accepted_count'] == 262 and previous['remaining_count'] == 2138, 'previous count')
    prior_raw = gitshow(previous['previous_commit'], prefix + 'wide50/manifest.json')
    require(sha(prior_raw) == previous['previous_manifest_sha256'], 'prior manifest')
    prior = signed(prior_raw)
    require(prior['accepted_count'] == 240 and prior['remaining_count'] == 2160, 'prior count')
    for name in ('generate_wide50.py', 'run_wide50.py', 'run_wide51.py', 'run_wide_batches51.py'):
        require(sha((tools / name).read_bytes()) == prior['tools'][name], 'tool ' + name)
    pm = signed(gitshow(prior['previous_commit'], prefix + 'shard47/manifest.json'))
    coverage_raw = gitshow(prior['previous_commit'], prefix + 'shard47/coverage.json')
    require(sha(coverage_raw) == pm['files']['coverage.json'], 'prior coverage')
    coverage = json.loads(coverage_raw)
    older_raw = gitshow(coverage['previous']['commit'], coverage['previous']['path'])
    require(sha(older_raw) == coverage['previous']['sha256'], 'older coverage')
    older = json.loads(older_raw)
    base = older['previous']; base_raw = gitshow(base['commit'], base['path'])
    require(sha(base_raw) == base['sha256'], 'base coverage')
    seen = ({x['index'] for x in json.loads(base_raw)['records']} |
            {x['index'] for x in older['new_records']} | {x['index'] for x in coverage['new_records']} |
            set(prior['indices']) | set(previous['indices']))
    require(len(seen) == 262, 'prior indices')
    sm = signed(gitshow(prior['sealed_commit'], prefix + 'sealed44/manifest.json'))
    core_raw = gitshow(prior['sealed_commit'], prefix + 'sealed44/core.jsonl')
    require(sha(core_raw) == sm['files']['core.jsonl'], 'core hash')
    core = []
    for raw in core_raw.splitlines(keepends=True):
        d = signed(raw); b, r = d['binding'], d['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0, 'core verdict')
        core.append((b['module'], sha(raw), r['olean_sha256']))
    require(len(core) == 94 and sha((tools / 'generate_sealed37.py').read_bytes()) ==
            sm['tools']['generate_sealed37.py'], 'sealed generator')
    lm = signed(gitshow(prior['ledger_commit'], prefix + 'ledger46/manifest.json'))
    cr = gitshow(prior['ledger_commit'], prefix + 'ledger46/sealed-centers.jsonl')
    require(sha(cr) == lm['files']['sealed-centers.jsonl'], 'centers')
    centers = cr.splitlines(keepends=True); require(len(centers) == 48, 'center count')
    added = []
    for first in manifest['starts']:
        name = f'WideChunk{first:04d}'
        raw = (e / (name + '.receipt.json')).read_bytes()
        d = signed(raw); b, r = d['binding'], d['result']; identity = b['identity']
        require(b['module'] == name and b['kind'] == 'chunk' and identity['commit'] == prior['origin_commit'] and
            identity['lean']['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
            identity['mathlib'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
            identity['runner_sha256'] in (prior['tools']['run_wide50.py'], prior['tools']['run_wide51.py']) and
            identity['generator_sha256'] == prior['tools']['generate_wide50.py'] and
            identity['sealed_generator_sha256'] == sm['tools']['generate_sealed37.py'] and
            identity['chunk_generator_sha256'] == sha((root / 'evidence/extensions/sensitivity/generate_chunk33.py').read_bytes()) and
            identity['planner_sha256'] == sha((root / 'evidence/extensions/sensitivity/build_analytic7.py').read_bytes()) and
            identity['memory_mib'] == 2400 and identity['timeout_seconds'] == 1200, 'identity ' + name)
        center_raw = centers[first // 50]; cd = signed(center_raw); cb, cres = cd['binding'], cd['result']
        require(cb['module'] == f'CenterBlock{first//50*50:04d}' and cres['status'] == 'accepted' and
            b['dependencies_sha256'] == sha(canonical(core + [(cb['module'], sha(center_raw), cres['olean_sha256'])])),
            'dependencies ' + name)
        rows, inputs = [], []
        for k in range(first, first + wide.width(first)):
            folder = root / 'evidence/rows' / f'{k:04d}'
            row, rr = (folder / f'Row{k:04d}.lean').read_bytes(), (folder / 'receipt.json').read_bytes()
            rd = signed(rr); rb = rd['binding']
            require(rd['status'] == 'accepted' and rd['exit_code'] == 0 and rb['index'] == k and
                rb['source_sha256'] == sha(row) and rd['log_sha256'] == sha((folder / 'lean.log').read_bytes()) and
                rb['statement_sha256'] == sha(statement(row.decode().replace('\r\n', '\n'), k).encode()), 'row')
            rows.append(row); inputs.append(dict(index=k, receipt_sha256=sha(rr), source_sha256=sha(row),
                statement_sha256=rb['statement_sha256'], input_row_sha256=rb['input_row_sha256']))
        source, expected = wide.chunk(first, rows, root / 'evidence/extensions/sensitivity')
        require(b['source_sha256'] == sha(sealed.chunk(source).encode()) and b['inputs'] == inputs and b['roots'] == expected,
                'generated source or statements ' + name)
        log = (e / (name + '.log')).read_bytes()
        require(r['status'] == 'accepted' and r['exit_code'] == 0 and r['log_sha256'] == sha(log) and
            set(r['roots']) == set(expected) and all(set(v) <= {'propext', 'Classical.choice', 'Quot.sound'}
            for v in r['roots'].values()), 'kernel verdict ' + name)
        text = log.decode().replace('\r\n', '\n')
        found = {n: sorted(x.strip() for x in v.split(',') if x.strip()) for n, v in
            re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", text, re.M)}
        found.update({n: [] for n in re.findall(r"^'([^']+)' does not depend on any axioms$", text, re.M)})
        require(found == r['roots'], 'printed roots ' + name)
        added.extend(range(first, first + wide.width(first)))
    require(added == manifest['indices'] and len(set(added)) == len(added) and not seen.intersection(added), 'coverage')
    require(manifest['accepted_count'] == len(seen) + len(added) and
            manifest['remaining_count'] == 2400 - len(seen) - len(added), 'counts')
    for block in manifest['shards']:
        name = f'WideShard{block*50:04d}'
        d = signed((e / (name + '.receipt.json')).read_bytes()); b, r = d['binding'], d['result']
        identity = b['identity']
        require(5 <= block < 48 and b['module'] == name and b['kind'] == 'shard' and b['inputs'] == dict(block=block) and
            identity['runner_sha256'] == prior['tools']['run_wide51.py'] and
            identity['commit'] == prior['origin_commit'] and
            identity['lean']['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
            identity['mathlib'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
            identity['generator_sha256'] == prior['tools']['generate_wide50.py'] and
            identity['sealed_generator_sha256'] == sm['tools']['generate_sealed37.py'] and
            identity['chunk_generator_sha256'] == sha((root / 'evidence/extensions/sensitivity/generate_chunk33.py').read_bytes()) and
            identity['planner_sha256'] == sha((root / 'evidence/extensions/sensitivity/build_analytic7.py').read_bytes()) and
            identity['memory_mib'] == 2400 and identity['timeout_seconds'] == 1200 and
            b['source_sha256'] == sha(wide.shard(block).encode()), 'shard source ' + name)
        center_raw = centers[block]; cd = signed(center_raw); cb, cr = cd['binding'], cd['result']
        deps = core + [(cb['module'], sha(center_raw), cr['olean_sha256'])]
        for first in wide.starts(block):
            chunk = f'WideChunk{first:04d}.receipt.json'
            if first in manifest['starts']:
                raw = (e / chunk).read_bytes()
            elif first in previous['starts']:
                raw = gitshow(manifest['previous_commit'], prefix + 'wide54/' + chunk)
            elif first in prior['starts']:
                raw = gitshow(previous['previous_commit'], prefix + 'wide50/' + chunk)
            else:
                raise ValueError('missing shard dependency ' + chunk)
            cd = signed(raw); cb, cr = cd['binding'], cd['result']
            require(cb['module'] == chunk.removesuffix('.receipt.json') and cr['status'] == 'accepted', 'chunk dependency')
            deps.append((cb['module'], sha(raw), cr['olean_sha256']))
        expected = [f'FloquetWideShard.B{block*50:04d}.certs']
        log = (e / (name + '.log')).read_bytes()
        require(b['dependencies_sha256'] == sha(canonical(deps)) and b['roots'] == expected and
            r['status'] == 'accepted' and r['exit_code'] == 0 and r['log_sha256'] == sha(log) and
            set(r['roots']) == set(expected) and all(set(v) <= {'propext', 'Classical.choice', 'Quot.sound'}
            for v in r['roots'].values()), 'shard verdict ' + name)
        text = log.decode().replace('\r\n', '\n')
        found = {n: sorted(x.strip() for x in v.split(',') if x.strip()) for n, v in
            re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", text, re.M)}
        found.update({n: [] for n in re.findall(r"^'([^']+)' does not depend on any axioms$", text, re.M)})
        require(found == r['roots'], 'shard log ' + name)
    require(len(manifest['shards']) == len(set(manifest['shards'])), 'duplicate shards')
    print('VERIFIED', len(added), 'new real steps;', manifest['accepted_count'], 'total')


if __name__ == '__main__': main()
