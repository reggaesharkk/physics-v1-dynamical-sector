"""Resume the final Floquet composition from authenticated, existing objects.

The row campaign is complete. This builds only missing module interfaces, shards,
and the final theorem. Failed attempts and all earlier receipts remain on disk.
"""
import datetime
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from checkpoint65 import base, root, scan, signed, check
from run_center_blocks22 import available_memory
from split_campaign15 import exclusive

os.chdir(base)
lean_bin = Path.home()/'.elan'/'toolchains'/'leanprover--lean4---v4.35.0'/'bin'
env = os.environ.copy()
env['PATH'] = str(lean_bin) + os.pathsep + env.get('PATH', '')
common = ['--research', str(root), '--mathlib', 'mathlib', '--key-file', 'private/signing.key',
          '--legacy-core', 'port-prod36', '--commit', '13a039e54e4f9212be51fb728e23bde32a0bc20f']
centers = ['--original-centers', 'center-union33']
attempt_dirs = [base/x/'attempts' for x in ('sealed-run41', 'wide-run50', 'singles67')]
attempt_dirs += [base/'final57', base/'final57'/'groups']

def log(*values):
    print(datetime.datetime.now().isoformat(timespec='seconds'), *values, flush=True)

def attempts():
    return {p for d in attempt_dirs if d.exists() for p in d.iterdir()
            if p.is_dir() and (p.name.startswith('attempt-') or d.name == 'attempts')}

def run(script, args, minimum):
    for retry in range(21):
        while available_memory() < minimum*2**20 or shutil.disk_usage(base).free < 4*2**30:
            log('waiting for resources', round(available_memory()/2**20), 'MiB available')
            time.sleep(90)
        before = attempts()
        log('start', script, args[-4:], 'attempt', retry)
        p = subprocess.run([sys.executable, '-B', script, *args], env=env)
        if p.returncode == 0:
            log('complete', script)
            return
        failures = []
        for d in attempts()-before:
            f = d/'receipt.json'
            if f.exists():
                failures.append(signed(f.read_bytes())['result']['status'])
        log('worker exit', p.returncode, failures)
        if not failures or any(x != 'memory_pressure' for x in failures) or retry == 20:
            raise RuntimeError('non-retryable failure retained')
        time.sleep(min(300, 30*(retry+1)))

def exists(folder, name):
    return (base/folder/'objects'/name/'receipt.json').is_file()

def main():
    check(len(scan()) == 2400, 'row campaign incomplete')
    version = subprocess.check_output([str(lean_bin/'lean.exe'), '--githash'], text=True).strip()
    check(version == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc', 'Lean toolchain')
    # These two certificates fill the pilot groups without rebuilding their neighbors.
    for k in (1599, 2399):
        if not exists('singles67', f'Single{k:04d}'):
            run('run_single67.py', common+centers+['--objects','sealed-run41','--out','singles67',
                '--mode','chunks','--start',str(k),'--stop',str(k+1)], 2400)
    # Original history contains accepted individual step proofs. These interfaces
    # are needed as actual kernel imports for the final theorem.
    missing = [k for k in range(0, 250, 2) if not exists('sealed-run41', f'Chunk{k:04d}')]
    if missing:
        run('run_sealed67.py', common+centers+['--out','sealed-run41','--mode','chunks',
            '--start',str(min(missing)), '--stop',str(max(missing)+2)], 2350)
    if any(not exists('sealed-run41', f'RealShard{b*50:04d}') for b in range(5)):
        run('run_sealed67.py', common+centers+['--out','sealed-run41','--mode','shards',
            '--start','0','--stop','5'], 2350)
    missing_blocks = [b for b in range(5,48) if not exists('wide-run50', f'WideShard{b*50:04d}')]
    # Consecutive ranges avoid rechecking completed shards unnecessarily.
    ranges = []
    for b in missing_blocks:
        if ranges and ranges[-1][1] == b: ranges[-1][1] = b+1
        else: ranges.append([b,b+1])
    for lo, hi in ranges:
        run('run_wide67.py', common+centers+['--objects','sealed-run41','--out','wide-run50',
            '--mode','shards','--start',str(lo),'--stop',str(hi)], 2750)
    final_exists = (base/'final57/VerifiedReturn57/receipt.json').is_file()
    final_args = ['--research',str(root),'--mathlib','mathlib',
            '--sealed','sealed-run41','--wide','wide-run50','--centers','center-union33',
            '--key-file','private/signing.key','--legacy-core','port-prod36',
            '--commit','13a039e54e4f9212be51fb728e23bde32a0bc20f', '--out','final57',
            '--return-53','return53-tests','--return-54','return54-tests',
            '--return-55','return55-tests','--ledger','ledger56-tests']
    if final_exists: final_args.append('--verify-only')
    run('run_verified_return67.py', final_args, 0 if final_exists else 2950)
    log('final composition receipt present; verify and export before publication')

if __name__ == '__main__':
    with exclusive(base/'resume67-lock'):
        main()
