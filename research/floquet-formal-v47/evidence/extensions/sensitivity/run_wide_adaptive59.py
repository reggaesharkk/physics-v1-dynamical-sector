"""Resume wide shards with memory-aware admission and bounded pressure retries.

The kernel runner remains unchanged. Every completed object is reverified by
that runner, and only signed memory-pressure failures are retried.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

def admission(available_mib, active, maximum):
    if not 0 <= active <= maximum: raise ValueError('active count')
    return active < maximum and available_mib >= 2784 + active*2400 + 512

def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'objects', 'out', 'key-file', 'original-centers'):
        p.add_argument('--' + n, type=Path, required=True)
    p.add_argument('--legacy-core', type=Path); p.add_argument('--commit', required=True)
    p.add_argument('--workers', type=int, default=2); p.add_argument('--start', type=int, default=5)
    p.add_argument('--stop', type=int, default=48); p.add_argument('--pressure-retries', type=int, default=20)
    a = p.parse_args()
    root, ml, objects, out, keyfile, centers = (getattr(a, n.replace('-', '_')).resolve() for n in
        ('research', 'mathlib', 'objects', 'out', 'key-file', 'original-centers'))
    if not (1 <= a.workers <= 4 and 5 <= a.start < a.stop <= 48 and 0 <= a.pressure_retries <= 100 and
            not out.is_relative_to(root) and not keyfile.is_relative_to(out) and not keyfile.is_relative_to(root)):
        raise ValueError('arguments')
    sys.path[:0] = [str(root), str(root / 'evidence/extensions/sensitivity')]
    import campaign as c
    from generate_center_block22 import canonical, sha
    from run_center_blocks22 import available_memory
    from memory_limits55 import bounded_available_memory
    here = Path(__file__).resolve().parent; runner = here / 'run_wide51.py'
    _, tc = c.toolchain(__import__('shutil').which('lean'))
    if tc['git'] != 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc': raise ValueError('Lean')
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    plan = dict(commit=a.commit, lean=tc, mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679',
        scheduler_sha256=c.digest(Path(__file__)), runner_sha256=c.digest(runner), workers=a.workers,
        blocks=[a.start, a.stop], pressure_retries=a.pressure_retries, reserve_mib=512)
    planhash = sha(canonical(plan)); logdir = out / 'adaptive-logs'; logdir.mkdir(parents=True, exist_ok=True)
    planfile = logdir / ('plan-' + planhash + '.json')
    def signfile(path, obj):
        with path.open('xb') as f: f.write(canonical(c.sign(obj, key)) + b'\n')
    if planfile.exists():
        d=json.loads(planfile.read_bytes()); key.public_key().verify(c.un64(d['signature']), canonical(d['payload']))
        if d['payload'] != plan: raise ValueError('plan changed')
    else: signfile(planfile, plan)
    common = [sys.executable, '-B', str(runner), '--research', str(root), '--mathlib', str(ml),
        '--objects', str(objects), '--out', str(out), '--key-file', str(keyfile),
        '--original-centers', str(centers), '--commit', a.commit, '--mode', 'shards']
    if a.legacy_core: common += ['--legacy-core', str(a.legacy_core.resolve())]
    attempts = out / 'attempts'; attempts.mkdir(parents=True, exist_ok=True)
    def pressure_receipts(block, before):
        found=[]
        for f in attempts.iterdir():
            if f.name in before or not (f / 'receipt.json').is_file(): continue
            match = re.match(r'^(?:WideChunk|WideShard)(\d{4})-', f.name)
            if not match or int(match[1])//50 != block: continue
            raw=(f/'receipt.json').read_bytes(); d=json.loads(raw)
            key.public_key().verify(c.un64(d['signature']), canonical(d['payload']))
            r=d['payload']['result']; found.append((r['status'], sha(raw)))
        return found
    pending = list(range(a.start, a.stop)); active = {}; retry = {}; not_before = {}; cap = a.workers
    while pending or active:
        for block, job in list(active.items()):
            proc, stream, logfile, before, verify = job
            code = proc.poll()
            if code is None: continue
            stream.close(); del active[block]
            failures = pressure_receipts(block, before) if code else []
            status = 'accepted' if code == 0 else 'memory_pressure' if failures and all(x[0] == 'memory_pressure' for x in failures) else 'failed'
            receipt = dict(plan_sha256=planhash, block=block, verify_only=verify, status=status, exit_code=code,
                log_sha256=c.digest(logfile), failure_receipt_sha256=[h for _, h in failures])
            signfile(logfile.with_suffix('.json'), receipt)
            print('ADAPTIVE', block, status, flush=True)
            if code:
                if status != 'memory_pressure':
                    raise RuntimeError('non-memory failure; retained ' + str(logfile))
                retry[block] = retry.get(block, 0) + 1
                if retry[block] > a.pressure_retries: raise RuntimeError('pressure retry limit')
                cap = 1; pending.insert(0, block)
                not_before[block] = time.monotonic() + min(300, 30 * retry[block])
        launched = False
        for block in list(pending):
            if len(active) >= cap or time.monotonic() < not_before.get(block, 0): continue
            verify = (out / 'objects' / f'WideShard{block*50:04d}' / 'receipt.json').is_file()
            available = bounded_available_memory(available_memory()) // 2**20
            if not verify and not admission(available, len(active), cap): continue
            if verify and active: continue
            if any(j[4] for j in active.values()): continue
            before = {f.name for f in attempts.iterdir()}
            logfile = logdir / (f'block-{block:02d}-' + uuid.uuid4().hex + '.log')
            stream = logfile.open('xb')
            cmd = common + ['--start', str(block), '--stop', str(block+1)] + (['--verify-only'] if verify else [])
            try: proc = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT)
            except BaseException: stream.close(); raise
            active[block] = (proc, stream, logfile, before, verify); pending.remove(block); launched = True
            print('ADAPTIVE_START', block, 'verify' if verify else 'build', 'available_mib', available, flush=True)
            if verify: break
        if not launched and (pending or active): time.sleep(5 if active else 30)
    print('ADAPTIVE_COMPLETE', flush=True)

if __name__ == '__main__': main()
