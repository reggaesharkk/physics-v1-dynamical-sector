"""Audit the published concrete-ledger evidence without rerunning arithmetic."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}
LEAN = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB = '56a005855ea17e0b0958f73ec801ae140b0a1679'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()

def require(ok, message):
    if not ok:
        raise ValueError(message)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--tools', type=Path, default=Path(__file__).resolve().parent)
    a = p.parse_args()
    root, evidence = a.research.resolve(), a.evidence.resolve()
    tools = a.tools.resolve()
    sys.path[:0] = [str(tools), str(root), str(root/'evidence/extensions/sensitivity')]
    import generate_sealed37 as gen
    from generate_center_block22 import render as center_render
    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root/'policy.json').read_text(encoding='utf-8'))['public_key'], validate=True))
    def signed(raw):
        doc = json.loads(raw)
        require(set(doc) == {'payload', 'signature'}, 'signature shape')
        key.verify(base64.b64decode(doc['signature'], validate=True), canonical(doc['payload']))
        return doc['payload']
    manifest = signed((evidence/'manifest.json').read_bytes())
    require(manifest['format'] == 'floquet-concrete-ledger-1', 'format')
    files = {f.relative_to(evidence).as_posix(): f for f in evidence.rglob('*')
             if f.is_file() and f != evidence/'manifest.json'}
    require(not any(f.is_symlink() for f in evidence.rglob('*')) and set(files) == set(manifest['files']), 'files')
    for n, f in files.items():
        require(sha(f.read_bytes()) == manifest['files'][n], 'file ' + n)
    require(sha(Path(__file__).read_bytes()) == manifest['audit_sha256'], 'audit source')
    origin = manifest['origin_commit']
    require(subprocess.run(['git', 'merge-base', '--is-ancestor', origin, 'HEAD'], cwd=root).returncode == 0,
            'origin')
    previous = manifest['previous']
    old = subprocess.check_output(['git', 'show', previous['commit'] + ':' + previous['path']], cwd=root)
    require(sha(old) == previous['sha256'], 'previous core')
    core = []
    for raw in old.splitlines(keepends=True):
        doc = signed(raw)
        b, r = doc['binding'], doc['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0 and
                b['identity']['lean']['git'] == LEAN and b['identity']['mathlib'] == MATHLIB, 'core')
        core.append((b['module'], sha(raw), r['olean_sha256']))
    require(len(core) == 94, 'core count')
    original = (evidence/'original-centers.jsonl').read_bytes().splitlines(keepends=True)
    sealed = (evidence/'sealed-centers.jsonl').read_bytes().splitlines(keepends=True)
    logs = (evidence/'center-logs.jsonl').read_text(encoding='utf-8').splitlines()
    require(len(original) == len(sealed) == len(logs) == 48, 'center coverage')
    centers = []
    def verdict(r, source, rawlog):
        require(r['status'] == 'accepted' and r['exit_code'] == 0 and
                r['log_sha256'] == sha(rawlog) and
                len(r['roots']) == source.count('#print axioms ') and
                all(set(v) <= ALLOWED for v in r['roots'].values()), 'verdict')
        log = rawlog.decode().replace('\r\n', '\n')
        roots = {n: sorted(x.strip() for x in v.split(',') if x.strip()) for n, v in
                 re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", log, re.M)}
        roots.update({n: [] for n in re.findall(r"^'([^']+)' does not depend on any axioms$", log, re.M)})
        require(roots == r['roots'], 'log roots')
    for b in range(48):
        name = f'CenterBlock{b*50:04d}'
        affine = root/'evidence/extensions/affine-campaign/shards'/f'{b:02d}'
        ar = (affine/f'Affine{b*50:04d}.lean').read_bytes()
        arr = (affine/'receipt.json').read_bytes()
        ad = signed(arr)
        require(ad['status'] == 'accepted' and ad['binding']['source_sha256'] == sha(ar), 'affine')
        source = center_render(b, ar.decode().replace('\r\n', '\n'))
        od = signed(original[b])
        ob, ores = od['binding'], od['result']
        require(ob['shard'] == b and ob['source_sha256'] == sha(source.encode()) and
                ob['input_receipt_sha256'] == sha(arr) and ores['status'] == 'accepted' and
                ores['exit_code'] == 0, 'original center')
        sd = signed(sealed[b])
        sb, sr = sd['binding'], sd['result']
        port = gen.port(source)
        require(sb['module'] == name and sb['kind'] == 'center' and
                sb['identity']['commit'] == origin and sb['identity']['lean']['git'] == LEAN and
                sb['identity']['mathlib'] == MATHLIB and sb['source_sha256'] == sha(port.encode()) and
                sb['inputs'] == dict(original_source_sha256=sha(source.encode()),
                                     original_receipt_sha256=sha(original[b])) and
                sb['dependencies_sha256'] == sha(canonical(core)), 'center binding')
        verdict(sr, port, base64.b64decode(json.loads(logs[b]), validate=True))
        centers.append((name, sha(sealed[b]), sr['olean_sha256']))
    d = signed((evidence/'ledger.receipt.json').read_bytes())
    b, r = d['binding'], d['result']
    path = root/'evidence/extensions/sensitivity/ConcreteLedger28.lean'
    source = gen.port(path.read_text(encoding='utf-8'))
    require((evidence/'ledger.lean').read_bytes() == source.encode() and
            b['source_sha256'] == sha(source.encode()) and b['kind'] == 'ledger' and
            b['inputs'] == dict(original_source_sha256=sha(path.read_bytes())) and
            b['identity']['commit'] == origin and b['identity']['lean']['git'] == LEAN and
            b['identity']['mathlib'] == MATHLIB and
            b['dependencies_sha256'] == sha(canonical(core + centers)), 'ledger binding')
    verdict(r, source, (evidence/'ledger.log').read_bytes())
    require('FloquetConcreteLedger.concrete_if_steps' in r['roots'], 'ledger root')
    print('VERIFIED 48 original centers, 48 sealed centers and concrete_if_steps; 2400 real steps remain separate')

if __name__ == '__main__':
    main()
