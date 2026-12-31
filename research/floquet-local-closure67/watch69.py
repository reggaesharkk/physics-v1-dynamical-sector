"""Resume final Floquet composition with a bounded memory fallback."""
import datetime, hashlib, os, shutil, subprocess, sys, time
from pathlib import Path
from checkpoint65 import base, root, signed
from run_center_blocks22 import available_memory
from split_campaign15 import exclusive

os.chdir(base)
env = os.environ.copy()
env['PATH'] = str(Path.home()/'.elan/toolchains/leanprover--lean4---v4.35.0/bin') + os.pathsep + env.get('PATH', '')
args = ['run_verified_return69.py', '--research', str(root), '--mathlib', 'mathlib',
        '--sealed', 'sealed-run41', '--wide', 'wide-run50', '--centers', 'center-union33',
        '--key-file', 'private/signing.key', '--legacy-core', 'port-prod36',
        '--commit', '13a039e54e4f9212be51fb728e23bde32a0bc20f', '--out', 'final57',
        '--return-53', 'return53-tests', '--return-54', 'return54-tests',
        '--return-55', 'return55-tests', '--ledger', 'ledger56-tests']
out = base/'final57'
final = out/'VerifiedReturn57'/'receipt.json'

def log(*items):
    print(datetime.datetime.now().isoformat(timespec='seconds'), *items, flush=True)

def attempts():
    return set(out.glob('attempt-VerifiedReturn57-*'))

def main():
    retries = 0
    limit = 2048
    while True:
        if not final.exists():
            mem, disk = available_memory()//2**20, shutil.disk_usage(base).free//2**30
            if mem < limit + 448 or disk < 4:
                log('WAIT resources', 'available_MiB', mem, 'free_GiB', disk)
                time.sleep(90)
                continue
        before = attempts()
        log('START final verification', 'verify_only' if final.exists() else 'compile')
        command = [sys.executable, '-B', '-u', *args, '--final-memory-mib', str(limit)]
        if final.exists(): command.append('--verify-only')
        runlog = base/'closure69-run.log'
        offset = runlog.stat().st_size if runlog.exists() else 0
        with runlog.open('ab', buffering=0) as f:
            result = subprocess.run(command, env=env, stdout=f, stderr=subprocess.STDOUT)
        if result.returncode == 0:
            d = signed(final.read_bytes())['result']
            if d['status'] != 'accepted' or d['exit_code'] != 0 or set(d['roots']) != {'FloquetConcreteLedger.verified_floquet_return'}:
                raise RuntimeError('Unexpected final verdict')
            log('ACCEPTED_FINAL', 'exit', d['exit_code'], 'seconds', d['seconds'], 'peak_bytes', d['peak_working_set_bytes'], 'roots', d['roots'])
            return
        failures = []
        for folder in attempts()-before:
            receipt, logpath = folder/'receipt.json', folder/'lean.log'
            if receipt.is_file() and logpath.is_file():
                d = signed(receipt.read_bytes())['result']
                raw = logpath.read_bytes()
                if hashlib.sha256(raw).hexdigest() != d['log_sha256']:
                    raise RuntimeError('Failed log hash mismatch')
                if d['status'] == 'memory_limit' and limit == 2048:
                    limit = 2400
                    failures.append(True)
                else:
                    failures.append(d['status'] == 'memory_pressure' or
                        (d['status'] == 'error' and b'failed to read file' in raw))
        if not failures:
            with runlog.open('rb') as f:
                f.seek(offset)
                tail = f.read(1048576)
            if b'missing object or insufficient memory VerifiedReturn57' in tail:
                failures.append(True)
        log('FAILED', result.returncode, 'retryable_attempts', failures)
        if not failures or not all(failures) or retries >= 5:
            raise RuntimeError('Non-retryable failure retained in final57; see closure69-run.log')
        retries += 1
        log('RETRY after resource cooldown', retries)
        time.sleep(180)

if __name__ == '__main__':
    with exclusive(base/'resume67-lock'):
        main()
