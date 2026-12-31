"""Run disjoint, resumable center ranges from a verified dependency seed."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

from generate_center_block22 import canonical, require, sha

def copy_immutable(source, destination):
    source, destination = Path(source), Path(destination)
    require(source.is_file() and not source.is_symlink(), 'unsafe seed file')
    try:
        os.link(source, destination)
    except OSError:
        shutil.copyfile(source, destination)

def main():
    p = argparse.ArgumentParser()
    for name in ('research', 'mathlib', 'seed', 'out'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--key-file', type=Path)
    p.add_argument('--local-signer', action='store_true')
    p.add_argument('--workers', type=int, default=2)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=48)
    p.add_argument('--verify-only', action='store_true')
    a = p.parse_args()
    root, seed, out = a.research.resolve(), a.seed.resolve(), a.out.resolve()
    require(1 <= a.workers <= 4 and 0 <= a.start < a.stop <= 48 and
            a.workers <= a.stop-a.start and not out.is_relative_to(root) and
            not out.is_relative_to(seed) and not seed.is_relative_to(out) and
            not a.out.is_symlink() and not a.seed.is_symlink(), 'batch options')
    runner = root/'evidence/extensions/sensitivity/run_center_blocks22.py'
    require(sha(runner.read_bytes()) == sha(Path(__file__).with_name(runner.name).read_bytes()), 'runner identity')
    ranges, first = [], a.start
    for i in range(a.workers):
        stop = first + (a.stop-a.start)//a.workers + (i < (a.stop-a.start)%a.workers)
        ranges.append([first, stop])
        first = stop
    config = dict(schema=1, commit=a.commit, ranges=ranges, local_signer=a.local_signer,
                  runner_sha256=sha(runner.read_bytes()), launcher_sha256=sha(Path(__file__).read_bytes()))
    manifest = out/'batch-plan.json'
    if manifest.exists():
        require(json.loads(manifest.read_text(encoding='utf-8')) == config, 'changed batch plan')
    else:
        require(not a.verify_only and (not out.exists() or not any(out.iterdir())), 'missing batch plan')
        out.mkdir(parents=True, exist_ok=True)
        with manifest.open('xb') as f:
            f.write(canonical(config)+b'\n')
    jobs = []
    for i, (first, stop) in enumerate(ranges):
        folder = out/f'worker-{i:02d}'
        if not folder.exists():
            require(not a.verify_only and (seed/'blocks/00/receipt.json').is_file(), 'incomplete seed')
            tmp = Path(tempfile.mkdtemp(prefix='seed-', dir=out))
            try:
                for name in ('dependencies', 'base-objects'):
                    src = seed/name
                    if src.exists():
                        require(src.is_dir() and not src.is_symlink(), 'unsafe seed directory')
                        require(all(not p.is_symlink() for p in src.rglob('*')), 'unsafe seed contents')
                        shutil.copytree(src, tmp/name, copy_function=copy_immutable)
                if a.local_signer:
                    copy_immutable(seed/'local-public-key.json', tmp/'local-public-key.json')
                if first == 0:
                    (tmp/'blocks').mkdir()
                    shutil.copytree(seed/'blocks/00', tmp/'blocks/00', copy_function=copy_immutable)
                tmp.rename(folder)
            finally:
                if tmp.exists():
                    shutil.rmtree(tmp)
        cmd = [sys.executable, '-B', str(runner), '--research', str(root), '--commit', a.commit,
               '--mathlib', str(a.mathlib.resolve()), '--out', str(folder), '--start', str(first), '--stop', str(stop)]
        if a.local_signer:
            cmd.append('--local-signer')
        if a.verify_only:
            cmd.append('--verify-only')
        else:
            require(a.key_file is not None, 'signing key required')
            cmd.extend(['--key-file', str(a.key_file.resolve())])
        jobs.append((i, cmd))
    processes = []
    for i, cmd in jobs:
        logpath = out/f'worker-{i:02d}-{uuid.uuid4().hex}.log'
        log = logpath.open('wb')
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
        processes.append((i, proc, log, logpath, time.monotonic()))
    results = []
    for i, proc, log, logpath, start in processes:
        code = proc.wait()
        log.close()
        results.append(dict(worker=i, exit_code=code, elapsed_seconds=round(time.monotonic()-start, 3),
                            log_sha256=hashlib.sha256(logpath.read_bytes()).hexdigest()))
    receipt = out/f'batch-run-{uuid.uuid4().hex}.json'
    receipt.write_bytes(canonical(dict(plan_sha256=sha(canonical(config)), workers=results))+b'\n')
    print('BATCH_RESULTS', json.dumps(results), flush=True)
    sys.exit(0 if all(r['exit_code'] == 0 for r in results) else 1)

if __name__ == '__main__':
    main()
