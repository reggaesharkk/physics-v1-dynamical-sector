"""Exercise rejection paths against copies of a signed wide pilot."""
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
for n in ('research', 'evidence', 'tools', 'key-file'):
    p.add_argument('--' + n, type=Path, required=True)
a = p.parse_args()
key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def sha(raw): return hashlib.sha256(raw).hexdigest()
def sign(payload): return dict(payload=payload, signature=base64.b64encode(key.sign(canonical(payload))).decode())
def run(folder):
    return subprocess.run([sys.executable, '-B', str(a.tools / 'audit_wide50.py'), '--research', str(a.research),
        '--evidence', str(folder), '--tools', str(a.tools)], stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode

if run(a.evidence) != 0:
    raise ValueError('baseline failed')
with tempfile.TemporaryDirectory() as tmp:
    for case in ('signature', 'source', 'duplicate', 'missing', 'receipt', 'weakened'):
        folder = Path(tmp) / case
        shutil.copytree(a.evidence, folder)
        mf = folder / 'manifest.json'
        doc = json.loads(mf.read_bytes())
        m = doc['payload']
        if case == 'signature':
            sig = bytearray(base64.b64decode(doc['signature'])); sig[0] ^= 1
            doc['signature'] = base64.b64encode(sig).decode()
        else:
            name = 'WideChunk0252'
            if case == 'source':
                f = folder / (name + '.lean')
                f.write_bytes(f.read_bytes().replace(b'certificate_0252', b'weakened_0252'))
                m['files'][f.name] = sha(f.read_bytes())
            elif case == 'duplicate':
                m['starts'].append(m['starts'][0]); m['indices'] += m['indices']
            elif case == 'missing':
                m['indices'].pop()
            else:
                f = folder / (name + '.receipt.json')
                receipt = json.loads(f.read_bytes())
                if case == 'receipt':
                    sig = bytearray(base64.b64decode(receipt['signature'])); sig[0] ^= 1
                    receipt['signature'] = base64.b64encode(sig).decode()
                else:
                    receipt['payload']['binding']['roots'].pop()
                    receipt = sign(receipt['payload'])
                f.write_bytes(canonical(receipt) + b'\n'); m['files'][f.name] = sha(f.read_bytes())
            doc = sign(m)
        mf.write_bytes(canonical(doc) + b'\n')
        if run(folder) == 0:
            raise ValueError('accepted invalid ' + case)
        print('REJECTED', case)
