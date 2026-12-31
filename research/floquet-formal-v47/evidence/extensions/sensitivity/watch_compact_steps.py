"""Advance compact signed real-step proofs as integer roots become available."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


def main():
    p = argparse.ArgumentParser()
    for name in ('project', 'templates', 'rows', 'out', 'checkpoint', 'mathlib', 'key-file'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--batch-size', type=int, default=8)
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('--memory-mib', type=int, default=2400)
    p.add_argument('--poll-seconds', type=int, default=30)
    p.add_argument('--build-dir', type=Path, action='append', default=[])
    p.add_argument('--dependencies', type=Path, required=True)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--min-free-mib', type=int, default=1024)
    p.add_argument('--stop', type=int, default=2400)
    a = p.parse_args()
    if min(a.workers, a.batch_size, a.timeout, a.memory_mib, a.poll_seconds) < 1:
        raise ValueError('positive limits required')
    lake = shutil.which('lake')
    if not lake or not all(p.is_dir() for p in a.build_dir):
        raise ValueError('Lake and existing build directories required')
    env = os.environ.copy()
    env.update(json.loads(subprocess.check_output([lake, 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=a.mathlib, text=True, encoding='utf-8')))
    env['LEAN_PATH'] = os.pathsep.join([str(p.resolve()) for p in a.build_dir]+[env.get('LEAN_PATH', '')])
    if not 0 <= a.start < a.stop <= 2400 or a.min_free_mib < 0:
        raise ValueError('invalid stop')
    runner = Path(__file__).with_name('neutral_campaign_compact.py').resolve()
    shared = [sys.executable, '-X', 'utf8', '-OO', str(runner), '--action', 'run']
    for name in ('project', 'templates', 'rows', 'out', 'checkpoint', 'mathlib', 'key_file'):
        shared += ['--'+name.replace('_', '-'), str(getattr(a, name).resolve())]
    shared += ['--workers', str(a.workers), '--batch-size', str(a.batch_size),
               '--timeout', str(a.timeout), '--memory-mib', str(a.memory_mib),
               '--min-free-mib', str(a.min_free_mib), '--dependencies', str(a.dependencies.resolve())]
    first = a.start
    while first < a.stop:
        end = first
        while end < a.stop and (a.rows/f'{end:04d}'/'receipt.json').is_file():
            end += 1
        if end == first:
            time.sleep(a.poll_seconds)
            continue
        # The runner authenticates every existing receipt in this range.
        subprocess.run(shared+['--start', str(first), '--stop', str(end)], check=True, env=env)
        print('COMPLETED_RANGE', first, end, flush=True)
        first = end


if __name__ == '__main__':
    main()
