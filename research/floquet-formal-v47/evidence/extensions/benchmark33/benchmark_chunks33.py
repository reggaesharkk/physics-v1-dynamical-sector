"""Measure a five-row combined module without changing existing certificates."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

b = Path(__file__).resolve().parent
root = b/'repro-checkout-8bd/research/floquet-formal-v47'
sens = root/'evidence/extensions/sensitivity'
sys.path[:0] = [str(b/'math-next18'), str(root), str(sens)]
import campaign as c
from generate_chunk33 import render
from generate_center_block22 import canonical, require, sha
from run_center_blocks22 import available_memory, digest, roots
from shared import statement

commit = '7ee2b12eeb8e8b89738a80865b59ac3477b4b944'
center = b/'center-batches25b/worker-00'
pilot = b/'generated-pilot30'
out = b/'chunk-bench33c'
require(not out.exists(), 'new benchmark directory required')
subprocess.run([sys.executable, '-B', str(sens/'run_generated_steps30.py'), '--research', str(root), '--commit', commit,
    '--mathlib', str(b/'mathlib'), '--center-build', str(center), '--out', str(pilot), '--start', '165', '--stop', '170',
    '--verify-only'], check=True, stdout=subprocess.DEVNULL)
public = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
rows, inputs = [], []
for k in range(170, 172):
    d = root/'evidence/rows'/f'{k:04d}'
    doc = json.loads((d/'receipt.json').read_text())
    public.verify(c.un64(doc['signature']), canonical(doc['payload']))
    v, raw = doc['payload'], (d/f'Row{k:04d}.lean').read_bytes()
    require(v['status'] == 'accepted' and v['binding']['index'] == k and v['binding']['source_sha256'] == sha(raw) and
        v['binding']['statement_sha256'] == sha(statement(raw.decode().replace('\r\n', '\n'), k).encode()) and
        v['log_sha256'] == digest(d/'lean.log') and not c.FORBIDDEN.search(raw.decode()), 'row')
    rows.append(raw)
    inputs.append(dict(index=k, receipt_sha256=digest(d/'receipt.json'), source_sha256=sha(raw)))
source, expected = render(170, rows, sens)
require(not c.FORBIDDEN.search(source), 'forbidden source')
out.mkdir()
src, log = out/'Chunk0170.lean', out/'lean.log'
src.write_text(source, encoding='utf-8', newline='\n')
lean, tc = c.toolchain(shutil.which('lean'))
require(tc['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc', 'Lean')
env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
    'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
    cwd=b/'mathlib', env=env, text=True)))
import tempfile
from compact_olean import materialize
with tempfile.TemporaryDirectory(prefix='objects-', dir=out) as tmp:
    tmp = Path(tmp)
    doc = json.loads((center/'blocks/03/receipt.json').read_text())
    public.verify(c.un64(doc['signature']), canonical(doc['payload']))
    cr = doc['payload']['result']
    materialize(center/'blocks/03/CenterBlock0150.olean.zlib', tmp/'CenterBlock0150.olean',
                cr['olean_sha256'], cr['uncompressed_bytes'])
    search = [tmp]+[d for d in (pilot/'support').iterdir() if d.is_dir()]+[center/'base-objects']+\
             [d for d in (center/'dependencies').iterdir() if d.is_dir()]
    env['LEAN_PATH'] = os.pathsep.join([str(d) for d in search]+[env.get('LEAN_PATH', '')])
    start, peak, status, code = time.monotonic(), 0, 'error', None
    while available_memory() < 2784*2**20 and time.monotonic()-start < 900:
        time.sleep(5)
    if available_memory() < 2784*2**20:
        status = 'memory_pressure'
        log.write_text('Insufficient available memory.\n')
    else:
        with log.open('wb') as f:
            p = subprocess.Popen([lean, '-j', '1', '-M', '2400', '-R', str(out), '-o', str(out/'Chunk0170.olean'), str(src)],
                                 cwd=b/'mathlib', env=env, stdout=f, stderr=subprocess.STDOUT)
            while p.poll() is None:
                peak = max(peak, c.rss(p.pid, p))
                if peak > 2400*2**20 or time.monotonic()-start > 900 or available_memory() < 384*2**20:
                    status = 'memory_limit' if peak > 2400*2**20 else 'timeout' if time.monotonic()-start > 900 else 'memory_pressure'
                    p.kill()
                    break
                time.sleep(.1)
            code = p.wait()
verdict = None
if status == 'error' and code == 0:
    verdict = roots(log.read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected))
    require(set(verdict) == set(expected), 'kernel roots')
    status = 'accepted'
result = dict(status=status, exit_code=code, seconds=round(time.monotonic()-start, 3), peak_working_set_bytes=peak,
    toolchain=tc, mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679', source_sha256=digest(src), log_sha256=digest(log),
    origin_commit=commit, inputs=inputs, center_receipt_sha256=digest(center/'blocks/03/receipt.json'),
    generator_sha256=digest(b/'math-next18/generate_chunk33.py'), roots=verdict)
(out/'report.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8', newline='\n')
print('CHUNK_BENCHMARK', status, result['seconds'], peak, flush=True)
sys.exit(0 if status == 'accepted' else 1)
