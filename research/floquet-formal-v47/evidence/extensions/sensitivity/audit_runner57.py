"""Audit the accepted four-block composition and its retained failure."""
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
import generate_verified_return57 as generator
import generate_verified_return57a as previous_generator
from audit_wide58 import printed

def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, why):
    if not ok: raise ValueError(why)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True); p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--tools', type=Path, default=Path(__file__).resolve().parent)
    a = p.parse_args(); root, e, tools = (x.resolve() for x in (a.research, a.evidence, a.tools))
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(json.loads((root / 'policy.json').read_text())['public_key'], validate=True))
    def signed(raw):
        d = json.loads(raw); require(set(d) == {'payload', 'signature'}, 'shape')
        pub.verify(base64.b64decode(d['signature'], validate=True), canonical(d['payload'])); return d['payload']
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    def gitshow(commit, path):
        require(re.fullmatch('[0-9a-f]{40}', commit) and '..' not in path, 'git reference')
        return subprocess.check_output(['git', 'show', commit + ':research/floquet-formal-v47/evidence/extensions/' + path], cwd=top)
    m = signed((e / 'manifest.json').read_bytes())
    require(m['format'] == 'floquet-compose-57-1' and m['audit_sha256'] == sha(Path(__file__).read_bytes()), 'manifest')
    files = {f.relative_to(e).as_posix(): f for f in e.rglob('*') if f.is_file() and f != e / 'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files) == set(m['files']), 'files')
    for n, f in files.items(): require(sha(f.read_bytes()) == m['files'][n], 'file ' + n)
    for n, h in m['tools'].items(): require(Path(n).name == n and sha((tools / n).read_bytes()) == h, 'tool ' + n)
    raw, _, _, _, shards = wide_history58.history(m['wide_commit'], 'wide58', gitshow, signed, sha, wide.width)
    require(sha(raw) == m['wide_manifest_sha256'], 'wide manifest')
    ledger_raw = gitshow(m['ledger_commit'], 'analytic56/concrete28.receipt.json'); ledger = signed(ledger_raw)['result']
    deps = [('ConcreteLedger28', sha(ledger_raw), ledger['olean_sha256'])]
    shard_raw = gitshow(m['wide_commit'], 'shard47/shard.receipt.json'); d = signed(shard_raw)
    require(d['binding']['module'] == 'RealShard0200' and d['result']['status'] == 'accepted', 'narrow shard')
    deps.append(('RealShard0200', sha(shard_raw), d['result']['olean_sha256']))
    bundle = {x['module']: x for x in map(json.loads, gitshow(m['wide_commit'], 'wide58/objects.jsonl').splitlines())}
    for block in (5, 6, 7):
        name = f'WideShard{block*50:04d}'; commit, folder = shards[block]
        if folder.startswith('wide58'):
            raw = bundle[name]['receipt'].encode() if (commit, folder) == (m['wide_commit'], 'wide58') else next(
                x['receipt'].encode() for x in map(json.loads, gitshow(commit, folder + '/objects.jsonl').splitlines()) if x['module'] == name)
        else: raw = gitshow(commit, folder + '/' + name + '.receipt.json')
        d = signed(raw); require(d['binding']['module'] == name and d['result']['status'] == 'accepted', 'wide shard')
        deps.append((name, sha(raw), d['result']['olean_sha256']))
    d = signed((e / 'group0200.receipt.json').read_bytes()); b, r = d['binding'], d['result']
    source, log = (e / 'group0200.lean').read_bytes(), (e / 'group0200.log').read_bytes()
    require(b['commit'] == '13a039e54e4f9212be51fb728e23bde32a0bc20f' and
            b['lean']['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
            b['mathlib'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
            b['runner_sha256'] == m['tools']['run_verified_return57.py'] and
            b['generator_sha256'] == m['tools']['generate_verified_return57.py'] and
            b['ledger_runner_sha256'] == m['tools']['run_ledger57.py'] and
            b['source_sha256'] == sha(source) and source == generator.group(1).encode() and
            b['dependencies_sha256'] == sha(canonical(deps)) and b['scope'] == dict(group=1, blocks=[4, 5, 6, 7]) and
            b['roots'] == ['FloquetCertGroup.G0200.certs'], 'group binding')
    require(r['status'] == 'accepted' and r['exit_code'] == 0 and r['log_sha256'] == sha(log) and
            printed(log) == r['roots'] and set(r['roots']) == set(b['roots']) and
            all(set(v) <= {'Classical.choice', 'Quot.sound', 'propext'} for v in r['roots'].values()), 'group verdict')
    d = signed((e / 'failed-group.receipt.json').read_bytes()); b, r = d['binding'], d['result']
    source = (e / 'failed-group.lean').read_bytes()
    require(source == previous_generator.group(1).encode() and b['source_sha256'] == sha(source) and
            b['generator_sha256'] == m['tools']['generate_verified_return57a.py'] and
            b['runner_sha256'] == m['tools']['run_verified_return57.py'] and r['status'] == 'error' and r['exit_code'] != 0 and
            r['log_sha256'] == m['failed_original_log_sha256'] and
            sha((e / 'failed-group.log').read_bytes()) == m['failed_published_log_sha256'], 'failed group')
    print('VERIFIED one four-block group and its failed predecessor')

if __name__ == '__main__': main()
