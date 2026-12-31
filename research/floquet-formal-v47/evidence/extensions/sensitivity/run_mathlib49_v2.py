"""Check a standalone analytic lemma with bounded resources and signed receipts."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

p = argparse.ArgumentParser()
for name in ('research', 'mathlib', 'source', 'out', 'key-file'):
    p.add_argument('--' + name, type=Path, required=True)
p.add_argument('--root', required=True)
a = p.parse_args()
root, ml, src, out, keyfile = (q.resolve() for q in (a.research, a.mathlib, a.source, a.out, a.key_file))
sys.path[:0] = [str(root), str(root / 'evidence/extensions/sensitivity')]
import campaign as c
from generate_center_block22 import canonical, require, sha
from run_center_blocks22 import available_memory, roots

require(not out.is_relative_to(root) and not keyfile.is_relative_to(out) and not keyfile.is_relative_to(root), 'paths')
require(subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ml, text=True).strip() ==
        '56a005855ea17e0b0958f73ec801ae140b0a1679', 'mathlib commit')
require(not subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ml, text=True).strip(),
        'modified mathlib')
raw = src.read_bytes()
require(not c.FORBIDDEN.search(raw.decode()), 'forbidden source')
lean, tc = c.toolchain(shutil.which('lean'))
require(tc['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc', 'toolchain')
key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
binding = dict(source_sha256=sha(raw), runner_sha256=c.digest(Path(__file__)), lean=tc,
    mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679', root=a.root,
    limits=dict(memory_mib=2000, timeout_seconds=180))
out.mkdir(parents=True, exist_ok=True)
dest = out / (src.stem + '-' + sha(raw)[:16])
def verify(folder):
    d = json.loads((folder / 'receipt.json').read_bytes())
    key.public_key().verify(c.un64(d['signature']), canonical(d['payload']))
    b, r = d['payload']['binding'], d['payload']['result']
    require(b == binding and r['status'] == 'accepted' and r['exit_code'] == 0 and
        c.digest(folder / (src.stem + '.lean')) == sha(raw) and c.digest(folder / 'lean.log') == r['log_sha256'] and
        c.digest(folder / (src.stem + '.olean')) == r['olean_sha256'] and
        roots((folder / 'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), 1) == r['roots'] and
        set(r['roots']) == {a.root}, 'receipt')
    return r
if dest.exists():
    print('VERIFIED_MATH', json.dumps(verify(dest), sort_keys=True), flush=True)
    sys.exit(0)
tmp = out / ('attempt-' + uuid.uuid4().hex)
tmp.mkdir()
(tmp / (src.stem + '.lean')).write_bytes(raw)
env = {k: v for k, v in os.environ.items() if not k.startswith('LEAN_')}
env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
    'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
    cwd=ml, env=env, text=True, encoding='utf-8')))
start, peak, status, code = time.monotonic(), 0, 'error', -1
with (tmp / 'lean.log').open('wb') as log:
    if available_memory() < 2400 * 2**20:
        status = 'memory_pressure'
        log.write(b'Insufficient memory before launch.\n')
    else:
        proc = subprocess.Popen([lean, '-j', '1', '-M', '2000', '-R', str(tmp), '-o',
            str(tmp / (src.stem + '.olean')), str(tmp / (src.stem + '.lean'))], cwd=ml, env=env,
            stdout=log, stderr=subprocess.STDOUT)
        while proc.poll() is None:
            peak = max(peak, c.rss(proc.pid, proc))
            if peak > 2000 * 2**20 or available_memory() < 384 * 2**20 or time.monotonic() - start > 180:
                status = 'memory_limit' if peak > 2000 * 2**20 else 'memory_pressure' if available_memory() < 384 * 2**20 else 'timeout'
                proc.kill()
                break
            time.sleep(.1)
        code = proc.wait()
r = dict(status=status, exit_code=code, seconds=round(time.monotonic() - start, 3),
         peak_working_set_bytes=peak, log_sha256=c.digest(tmp / 'lean.log'))
if code == 0:
    try:
        r['roots'] = roots((tmp / 'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), 1)
        require(set(r['roots']) == {a.root}, 'root')
        r.update(status='accepted', olean_sha256=c.digest(tmp / (src.stem + '.olean')))
    except (ValueError, OSError):
        r['status'] = 'axiom_rejected'
(tmp / 'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding, result=r), key)) + b'\n')
print('MATH_RESULT', json.dumps(r, sort_keys=True), flush=True)
if r['status'] != 'accepted':
    print((tmp / 'lean.log').read_text(encoding='utf-8', errors='replace')[-5000:], flush=True)
    sys.exit(1)
tmp.rename(dest)
verify(dest)
