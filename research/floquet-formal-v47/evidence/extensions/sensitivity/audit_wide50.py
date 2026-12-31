"""Verify exported wide certificates without re-evaluating integer rows."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

p = argparse.ArgumentParser()
p.add_argument('--research', type=Path, required=True)
p.add_argument('--evidence', type=Path, required=True)
p.add_argument('--tools', type=Path, default=Path(__file__).resolve().parent)
a = p.parse_args()
root, e, tools = (x.resolve() for x in (a.research, a.evidence, a.tools))
sys.path[:0] = [str(tools), str(root), str(root / 'evidence/extensions/sensitivity')]
import generate_wide50 as wide
import generate_sealed37 as sealed
from shared import statement

def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(obj): return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, msg):
    if not ok: raise ValueError(msg)

pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(json.loads((root / 'policy.json').read_text(encoding='utf-8'))['public_key'], validate=True))
def signed(raw):
    doc = json.loads(raw)
    require(set(doc) == {'payload', 'signature'}, 'shape')
    pub.verify(base64.b64decode(doc['signature'], validate=True), canonical(doc['payload']))
    return doc['payload']
def gitshow(commit, path):
    return subprocess.check_output(['git', 'show', commit + ':' + path], cwd=root)
def verdict(r, log, expected):
    require(r['status'] == 'accepted' and r['exit_code'] == 0 and r['log_sha256'] == sha(log) and
            set(r['roots']) == set(expected) and all(set(v) <= {'propext', 'Classical.choice', 'Quot.sound'}
            for v in r['roots'].values()), 'verdict')
    text = log.decode().replace('\r\n', '\n')
    found = {n: sorted(x.strip() for x in v.split(',') if x.strip()) for n, v in re.findall(
        r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", text, re.M)}
    found.update({n: [] for n in re.findall(r"^'([^']+)' does not depend on any axioms$", text, re.M)})
    require(found == r['roots'], 'log roots')

manifest = signed((e / 'manifest.json').read_bytes())
require(manifest['format'] == 'floquet-wide-50-1' and manifest['audit_sha256'] == sha(Path(__file__).read_bytes()), 'manifest')
files = {f.relative_to(e).as_posix(): f for f in e.rglob('*') if f.is_file() and f != e / 'manifest.json'}
require(not any(f.is_symlink() for f in e.rglob('*')) and set(files) == set(manifest['files']), 'files')
for name, f in files.items(): require(sha(f.read_bytes()) == manifest['files'][name], 'file ' + name)
for name, h in manifest['tools'].items():
    require(Path(name).name == name and sha((tools / name).read_bytes()) == h, 'tool ' + name)
prefix = 'research/floquet-formal-v47/evidence/extensions/'
prior_manifest = signed(gitshow(manifest['previous_commit'], prefix + 'shard47/manifest.json'))
prior_raw = gitshow(manifest['previous_commit'], prefix + 'shard47/coverage.json')
require(sha(prior_raw) == prior_manifest['files']['coverage.json'], 'previous coverage')
prior = json.loads(prior_raw)
prev = prior['previous']
older_raw = gitshow(prev['commit'], prev['path'])
require(sha(older_raw) == prev['sha256'], 'older coverage')
older = json.loads(older_raw)
base = older['previous']
base_raw = gitshow(base['commit'], base['path'])
require(sha(base_raw) == base['sha256'], 'base coverage')
previous_indices = ({x['index'] for x in json.loads(base_raw)['records']} |
                    {x['index'] for x in older['new_records']} | {x['index'] for x in prior['new_records']})
require(len(previous_indices) == 236, 'previous count')
oldmanifest = signed(gitshow(manifest['sealed_commit'], prefix + 'sealed44/manifest.json'))
rawcore = gitshow(manifest['sealed_commit'], prefix + 'sealed44/core.jsonl')
require(sha(rawcore) == oldmanifest['files']['core.jsonl'], 'core hash')
core = []
for raw in rawcore.splitlines(keepends=True):
    d = signed(raw); b, r = d['binding'], d['result']
    require(r['status'] == 'accepted' and r['exit_code'] == 0, 'core verdict')
    core.append((b['module'], sha(raw), r['olean_sha256']))
require(len(core) == 94, 'core count')
lm = signed(gitshow(manifest['ledger_commit'], prefix + 'ledger46/manifest.json'))
centerraw = gitshow(manifest['ledger_commit'], prefix + 'ledger46/sealed-centers.jsonl')
require(sha(centerraw) == lm['files']['sealed-centers.jsonl'], 'center hash')
centers = centerraw.splitlines(keepends=True)
require(len(centers) == 48, 'center count')
records = []
for first in manifest['starts']:
    name = f'WideChunk{first:04d}'
    raw = (e / (name + '.receipt.json')).read_bytes()
    d = signed(raw); b, r = d['binding'], d['result']; identity = b['identity']
    require(b['module'] == name and b['kind'] == 'chunk' and identity['commit'] == manifest['origin_commit'] and
        identity['lean']['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
        identity['mathlib'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
        identity['runner_sha256'] in {manifest['tools']['run_wide50.py'], manifest['tools']['run_wide51.py']} and
        identity['generator_sha256'] == manifest['tools']['generate_wide50.py'] and
        identity['sealed_generator_sha256'] == oldmanifest['tools']['generate_sealed37.py'] and
        identity['chunk_generator_sha256'] == sha((root / 'evidence/extensions/sensitivity/generate_chunk33.py').read_bytes()) and
        identity['planner_sha256'] == sha((root / 'evidence/extensions/sensitivity/build_analytic7.py').read_bytes()), 'identity')
    cr = centers[first // 50]; cd = signed(cr); cb, cres = cd['binding'], cd['result']
    require(cb['module'] == f'CenterBlock{first//50*50:04d}' and cres['status'] == 'accepted' and
        b['dependencies_sha256'] == sha(canonical(core + [(cb['module'], sha(cr), cres['olean_sha256'])])), 'deps')
    rows, inputs = [], []
    for k in range(first, first + wide.width(first)):
        folder = root / 'evidence/rows' / f'{k:04d}'
        row, rr = (folder / f'Row{k:04d}.lean').read_bytes(), (folder / 'receipt.json').read_bytes()
        rd = signed(rr); rb = rd['binding']
        require(rd['status'] == 'accepted' and rd['exit_code'] == 0 and rb['index'] == k and
            rb['source_sha256'] == sha(row) and rd['log_sha256'] == sha((folder / 'lean.log').read_bytes()) and
            rb['statement_sha256'] == sha(statement(row.decode().replace('\r\n', '\n'), k).encode()), 'row')
        rows.append(row)
        inputs.append(dict(index=k, receipt_sha256=sha(rr), source_sha256=sha(row),
            statement_sha256=rb['statement_sha256'], input_row_sha256=rb['input_row_sha256']))
    source, expected = wide.chunk(first, rows, root / 'evidence/extensions/sensitivity')
    source = sealed.chunk(source)
    require(b['source_sha256'] == sha(source.encode()) and b['inputs'] == inputs and b['roots'] == expected and
        (e / (name + '.lean')).read_bytes() == source.encode(), 'source')
    verdict(r, (e / (name + '.log')).read_bytes(), expected)
    records.extend(range(first, first + wide.width(first)))
require(len(records) == len(set(records)) and records == manifest['indices'], 'coverage')
require(not previous_indices.intersection(records) and manifest['accepted_count'] == 236 + len(records) and
        manifest['remaining_count'] == 2400 - 236 - len(records), 'coverage totals')
print('VERIFIED', len(records), 'wide real-step roots', records)
