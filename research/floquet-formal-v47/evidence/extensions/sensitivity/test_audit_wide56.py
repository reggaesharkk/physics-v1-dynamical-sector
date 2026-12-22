"""Test rejection of altered incremental evidence using disposable copies."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

p = argparse.ArgumentParser()
for n in ('research', 'evidence', 'tools', 'key-file'): p.add_argument('--' + n, type=Path, required=True)
a = p.parse_args()
key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def sha(x): return hashlib.sha256(x).hexdigest()
def sign(x): return dict(payload=x, signature=base64.b64encode(key.sign(canonical(x))).decode())
def run(folder):
    return subprocess.run([sys.executable, '-B', str(a.tools / 'audit_wide56.py'), '--research', str(a.research),
        '--evidence', str(folder), '--tools', str(a.tools)], stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode
if run(a.evidence): raise ValueError('baseline failed')
with tempfile.TemporaryDirectory(prefix='floquet-audit-test-') as tmp:
    temp_root = Path(tmp).resolve()
    if not temp_root.name.startswith('floquet-audit-test-'): raise ValueError('temporary path')
    for case in ('signature', 'missing', 'duplicate', 'altered-log', 'forged-receipt',
                 'weakened-root', 'altered-source', 'shard-dependencies', 'shard-root',
                 'shard-log', 'duplicate-shard'):
        folder = temp_root / case; shutil.copytree(a.evidence, folder)
        mf = folder / 'manifest.json'; doc = json.loads(mf.read_bytes()); m = doc['payload']
        receipt = folder / f"WideChunk{m['starts'][0]:04d}.receipt.json"
        if case == 'signature':
            sig = bytearray(base64.b64decode(doc['signature'])); sig[0] ^= 1
            doc['signature'] = base64.b64encode(sig).decode()
        else:
            if case == 'missing': m['indices'].pop()
            elif case == 'duplicate': m['starts'].append(m['starts'][0]); m['indices'] += m['indices']
            elif case == 'duplicate-shard': m['shards'].append(m['shards'][0])
            elif case.startswith('shard-'):
                receipt = folder / f"WideShard{m['shards'][0]*50:04d}.receipt.json"
                if case == 'shard-log':
                    log = receipt.with_name(receipt.name.replace('.receipt.json', '.log'))
                    log.write_bytes(log.read_bytes() + b'changed\n'); m['files'][log.name] = sha(log.read_bytes())
                else:
                    r = json.loads(receipt.read_bytes()); b = r['payload']['binding']
                    if case == 'shard-dependencies': b['dependencies_sha256'] = '0' * 64
                    else: b['roots'].pop()
                    receipt.write_bytes(canonical(sign(r['payload'])) + b'\n')
                    m['files'][receipt.name] = sha(receipt.read_bytes())
            elif case == 'altered-log':
                log = receipt.with_name(receipt.name.replace('.receipt.json', '.log'))
                log.write_bytes(log.read_bytes() + b'changed\n'); m['files'][log.name] = sha(log.read_bytes())
            else:
                r = json.loads(receipt.read_bytes()); b = r['payload']['binding']
                if case == 'forged-receipt':
                    sig = bytearray(base64.b64decode(r['signature'])); sig[0] ^= 1
                    r['signature'] = base64.b64encode(sig).decode()
                elif case == 'weakened-root':
                    b['roots'].pop(); r = sign(r['payload'])
                else:
                    b['source_sha256'] = '0' * 64; r = sign(r['payload'])
                receipt.write_bytes(canonical(r) + b'\n'); m['files'][receipt.name] = sha(receipt.read_bytes())
            doc = sign(m)
        mf.write_bytes(canonical(doc) + b'\n')
        if run(folder) == 0: raise ValueError('accepted invalid ' + case)
        print('REJECTED', case)
