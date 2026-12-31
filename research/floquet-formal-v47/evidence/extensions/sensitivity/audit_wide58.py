"""Check incremental signed wide objects and their exact generated statements."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import wide_history58
import generate_wide50 as wide
import generate_sealed37 as sealed

def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, why):
    if not ok: raise ValueError(why)

def printed(raw):
    t = raw.decode().replace('\r\n', '\n')
    found = {n: sorted(x.strip() for x in v.split(',') if x.strip()) for n, v in
             re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", t, re.M)}
    found.update({n: [] for n in re.findall(r"^'([^']+)' does not depend on any axioms$", t, re.M)})
    return found

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--tools', type=Path, default=Path(__file__).resolve().parent)
    a = p.parse_args(); root, e, tools = (x.resolve() for x in (a.research, a.evidence, a.tools))
    sys.path[:0] = [str(root), str(root / 'evidence/extensions/sensitivity')]
    from shared import statement
    import campaign as c
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text())['public_key'], validate=True))
    def signed(raw):
        doc = json.loads(raw); require(set(doc) == {'payload', 'signature'}, 'signature shape')
        pub.verify(base64.b64decode(doc['signature'], validate=True), canonical(doc['payload']))
        return doc['payload']
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    prefix = 'research/floquet-formal-v47/evidence/extensions/'
    def gitshow(commit, path):
        require(re.fullmatch('[0-9a-f]{40}', commit) and '..' not in path, 'git reference')
        return subprocess.check_output(['git', 'show', commit + ':' + prefix + path], cwd=top)
    m = signed((e / 'manifest.json').read_bytes())
    require(m['format'] == 'floquet-wide-increment-58-1' and
            m['audit_sha256'] == sha(Path(__file__).read_bytes()), 'manifest')
    for name, digest in m['tools'].items():
        require(Path(name).name == name and sha((tools / name).read_bytes()) == digest, 'tool ' + name)
    files = {f.relative_to(e).as_posix(): f for f in e.rglob('*') if f.is_file() and f != e / 'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files) == set(m['files']), 'files')
    for name, f in files.items(): require(sha(f.read_bytes()) == m['files'][name], 'file ' + name)
    prevraw, _, seen, oldchunks, oldshards = wide_history58.history(
        m['previous_commit'], m['previous_name'], gitshow, signed, sha, wide.width)
    require(sha(prevraw) == m['previous_manifest_sha256'], 'previous manifest')
    baseline = signed(gitshow(m['baseline_commit'], 'wide50/manifest.json'))
    sm = signed(gitshow(baseline['sealed_commit'], 'sealed44/manifest.json'))
    core_raw = gitshow(baseline['sealed_commit'], 'sealed44/core.jsonl')
    require(sha(core_raw) == sm['files']['core.jsonl'], 'core')
    core = []
    for raw in core_raw.splitlines(keepends=True):
        d = signed(raw); b, r = d['binding'], d['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0, 'core verdict')
        core.append((b['module'], sha(raw), r['olean_sha256']))
    require(len(core) == 94, 'core count')
    lm = signed(gitshow(baseline['ledger_commit'], 'ledger46/manifest.json'))
    center_raw = gitshow(baseline['ledger_commit'], 'ledger46/sealed-centers.jsonl')
    require(sha(center_raw) == lm['files']['sealed-centers.jsonl'], 'centers')
    centers = center_raw.splitlines(keepends=True); require(len(centers) == 48, 'center count')
    bundle = {}
    for line in (e / 'objects.jsonl').read_text(encoding='utf-8').splitlines():
        obj = json.loads(line); name = obj['module']
        require(name not in bundle and set(obj) == {'module', 'receipt', 'log'}, 'bundle entry')
        bundle[name] = (obj['receipt'].encode(), obj['log'].encode())
    expected_names = {f'WideChunk{k:04d}' for k in m['starts']} | {f'WideShard{b*50:04d}' for b in m['shards']}
    require(set(bundle) == expected_names and len(m['starts']) == len(set(m['starts'])) and
            len(m['shards']) == len(set(m['shards'])), 'bundle coverage')
    def verdict(name, expected, source_hash, deps):
        raw, log = bundle[name]; d = signed(raw); b, r = d['binding'], d['result']; ident = b['identity']
        require(b['module'] == name and b['source_sha256'] == source_hash and b['roots'] == expected and
            b['dependencies_sha256'] == sha(canonical(deps)) and ident['commit'] == baseline['origin_commit'] and
            ident['lean']['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
            ident['mathlib'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
            ident['runner_sha256'] in (baseline['tools']['run_wide50.py'], baseline['tools']['run_wide51.py']) and
            ident['generator_sha256'] == baseline['tools']['generate_wide50.py'] and
            ident['sealed_generator_sha256'] == sm['tools']['generate_sealed37.py'] and
            ident['chunk_generator_sha256'] == sha((root / 'evidence/extensions/sensitivity/generate_chunk33.py').read_bytes()) and
            ident['planner_sha256'] == sha((root / 'evidence/extensions/sensitivity/build_analytic7.py').read_bytes()) and
            ident['memory_mib'] == 2400 and ident['timeout_seconds'] == 1200, 'binding ' + name)
        require(r['status'] == 'accepted' and r['exit_code'] == 0 and r['log_sha256'] == sha(log) and
            printed(log) == r['roots'] and set(r['roots']) == set(expected) and
            all(set(x) <= {'Classical.choice', 'Quot.sound', 'propext'} for x in r['roots'].values()), 'verdict ' + name)
        return b, r, raw
    covered = []
    for first in m['starts']:
        require(first not in oldchunks, 'repeated chunk')
        name = f'WideChunk{first:04d}'; center_raw = centers[first // 50]
        cd = signed(center_raw); cb, cr = cd['binding'], cd['result']
        require(cb['module'] == f'CenterBlock{first//50*50:04d}' and cr['status'] == 'accepted', 'center')
        rows, inputs = [], []
        for k in range(first, first + wide.width(first)):
            folder = root / 'evidence/rows' / f'{k:04d}'
            raw, rr = (folder / f'Row{k:04d}.lean').read_bytes(), (folder / 'receipt.json').read_bytes()
            d = signed(rr); b = d['binding']
            require(d['status'] == 'accepted' and d['exit_code'] == 0 and b['index'] == k and
                b['source_sha256'] == sha(raw) and d['log_sha256'] == sha((folder / 'lean.log').read_bytes()) and
                b['statement_sha256'] == sha(statement(raw.decode().replace('\r\n', '\n'), k).encode()), 'row')
            rows.append(raw); inputs.append(dict(index=k, receipt_sha256=sha(rr), source_sha256=sha(raw),
                statement_sha256=b['statement_sha256'], input_row_sha256=b['input_row_sha256']))
        source, expected = wide.chunk(first, rows, root / 'evidence/extensions/sensitivity')
        b, _, _ = verdict(name, expected, sha(sealed.chunk(source).encode()), core + [(cb['module'], sha(center_raw), cr['olean_sha256'])])
        require(b['kind'] == 'chunk' and b['inputs'] == inputs, 'chunk inputs')
        covered.extend(range(first, first + wide.width(first)))
    require(len(covered) == len(set(covered)), 'overlap')
    new = [i for i in covered if i not in seen]; reused = [i for i in covered if i in seen]
    require(new == m['indices'] and reused == m['reused_indices'] and
            m['accepted_count'] == len(seen) + len(new) and m['remaining_count'] == 2400 - len(seen) - len(new), 'counts')
    def chunk_receipt(k):
        name = f'WideChunk{k:04d}'
        if k in m['starts']: return bundle[name][0]
        commit, folder = oldchunks[k]
        if folder.startswith('wide58'):
            lines = gitshow(commit, folder + '/objects.jsonl').splitlines()
            return next(json.loads(line)['receipt'].encode() for line in lines if json.loads(line)['module'] == name)
        return gitshow(commit, folder + '/' + name + '.receipt.json')
    for block in m['shards']:
        require(5 <= block < 48 and block not in oldshards, 'shard range')
        name = f'WideShard{block*50:04d}'; cr = centers[block]; cd = signed(cr); cb, cv = cd['binding'], cd['result']
        deps = core + [(cb['module'], sha(cr), cv['olean_sha256'])]
        for first in wide.starts(block):
            raw = chunk_receipt(first); d = signed(raw); b, r = d['binding'], d['result']
            require(b['module'] == f'WideChunk{first:04d}' and r['status'] == 'accepted', 'shard chunk')
            deps.append((b['module'], sha(raw), r['olean_sha256']))
        b, _, _ = verdict(name, [f'FloquetWideShard.B{block*50:04d}.certs'], sha(wide.shard(block).encode()), deps)
        require(b['kind'] == 'shard' and b['inputs'] == dict(block=block), 'shard input')
    print('VERIFIED', len(new), 'new steps,', len(reused), 'rechecked steps,', len(m['shards']), 'shards,',
          m['accepted_count'], 'total')

if __name__ == '__main__': main()
