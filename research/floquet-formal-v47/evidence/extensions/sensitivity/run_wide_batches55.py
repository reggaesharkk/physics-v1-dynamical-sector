"""Run resumable wide blocks with cgroup-aware memory monitoring."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import threading
import time
import uuid

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

p = argparse.ArgumentParser()
for name in ('research', 'mathlib', 'objects', 'out', 'key-file', 'original-centers'):
    p.add_argument('--' + name, type=Path, required=True)
p.add_argument('--legacy-core', type=Path)
p.add_argument('--commit', required=True)
p.add_argument('--workers', type=int, default=1)
p.add_argument('--start', type=int, default=5)
p.add_argument('--stop', type=int, default=48)
p.add_argument('--phase', choices=('chunks', 'shards', 'final', 'all', 'verify'), default='all')
a = p.parse_args()
root, ml, objects, out, keyfile, centers = (getattr(a, n.replace('-', '_')).resolve() for n in
    ('research', 'mathlib', 'objects', 'out', 'key-file', 'original-centers'))
legacy = a.legacy_core.resolve() if a.legacy_core else None
sys.path[:0] = [str(root), str(root / 'evidence/extensions/sensitivity')]
import campaign as c
from generate_center_block22 import canonical, require, sha
from run_center_blocks22 import available_memory as host_available_memory
from memory_limits55 import bounded_available_memory

def available_memory():
    return bounded_available_memory(host_available_memory())

require(1 <= a.workers <= 4 and 5 <= a.start < a.stop <= 48 and
        not out.is_relative_to(root) and not keyfile.is_relative_to(out) and not keyfile.is_relative_to(root), 'arguments')
require(subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip() == a.commit and
        subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ml, text=True).strip() ==
        '56a005855ea17e0b0958f73ec801ae140b0a1679', 'checkout')
lean, tc = c.toolchain(__import__('shutil').which('lean'))
require(tc['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc', 'lean')
key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
script = Path(__file__).resolve()
runner = script.with_name('run_wide51.py')
plan = dict(commit=a.commit, lean=tc, mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679',
    scheduler_sha256=c.digest(script), runner_sha256=c.digest(runner),
    generator_sha256=c.digest(script.with_name('generate_wide50.py')),
    memory_helper_sha256=c.digest(script.with_name('memory_limits55.py')), workers=a.workers,
    blocks=[5, 48], memory_mib=2400, timeout_seconds=1200)
out.mkdir(parents=True, exist_ok=True)
plans = out / 'batch-plans'
plans.mkdir(exist_ok=True)
planhash = sha(canonical(plan))
planfile = plans / (planhash + '.json')
if planfile.exists():
    doc = json.loads(planfile.read_bytes())
    key.public_key().verify(c.un64(doc['signature']), canonical(doc['payload']))
    require(doc['payload'] == plan, 'plan')
else:
    with planfile.open('xb') as f:
        f.write(canonical(c.sign(plan, key)) + b'\n')
logs = out / 'batch-logs'
logs.mkdir(exist_ok=True)
common = [sys.executable, '-B', str(runner), '--research', str(root), '--mathlib', str(ml),
    '--objects', str(objects), '--out', str(out), '--key-file', str(keyfile),
    '--original-centers', str(centers), '--commit', a.commit]
if legacy:
    common += ['--legacy-core', str(legacy)]
active, guard = set(), threading.Lock()
def stop_process(proc):
    if proc.poll() is not None: return
    try:
        if os.name != 'nt':
            os.killpg(proc.pid, signal.SIGTERM)
        else:
            subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, check=False)
    except ProcessLookupError:
        pass

def run(mode, block=None, verify=False):
    cmd = common + ['--mode', mode]
    if block is not None:
        lo, hi = (block * 50, (block + 1) * 50) if mode == 'chunks' else (block, block + 1)
        cmd += ['--start', str(lo), '--stop', str(hi)]
    if verify:
        cmd.append('--verify-only')
    label = mode + ('-' + str(block) if block is not None else '') + '-' + uuid.uuid4().hex
    log = logs / (label + '.log')
    start = time.monotonic()
    with log.open('xb') as f:
        proc = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, start_new_session=os.name != 'nt')
        with guard:
            active.add(proc)
        try:
            failure = None
            while proc.poll() is None:
                if available_memory() < 384 * 2**20:
                    failure = 'memory_pressure'
                    stop_process(proc)
                    break
                time.sleep(.5)
            code = proc.wait()
        finally:
            with guard:
                active.discard(proc)
    result = dict(plan_sha256=planhash, mode=mode, block=block, verify_only=verify, exit_code=code,
        status='accepted' if code == 0 else (failure or 'failed'), seconds=round(time.monotonic() - start, 3),
        log_sha256=c.digest(log))
    with (logs / (label + '.json')).open('xb') as f:
        f.write(canonical(c.sign(result, key)) + b'\n')
    print('BATCH_RESULT', label, result['status'], result['seconds'], flush=True)
    return code

def stop_children():
    with guard:
        children = list(active)
    for proc in children:
        stop_process(proc)

phases = ('chunks', 'shards', 'final') if a.phase == 'all' else (('final',) if a.phase == 'verify' else (a.phase,))
try:
    for phase in phases:
        if phase == 'final':
            require(run('final', verify=a.phase == 'verify') == 0, 'final')
        else:
            require(available_memory() >= (2400 * a.workers + 512) * 2**20, 'insufficient memory for workers')
            with ThreadPoolExecutor(max_workers=a.workers) as pool:
                futures = [pool.submit(run, phase, block) for block in range(a.start, a.stop)]
                try:
                    codes = [f.result() for f in futures]
                except BaseException:
                    stop_children()
                    raise
            require(not any(codes), 'failed ' + phase)
except BaseException:
    stop_children()
    raise
