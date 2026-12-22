"""Partition real-step batches into disjoint, independently resumable workers."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid

from generate_center_block22 import canonical, require, sha

def main():
    p = argparse.ArgumentParser()
    for name in ('research', 'mathlib', 'center-build', 'out'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--key-file', type=Path)
    p.add_argument('--local-signer', action='store_true')
    p.add_argument('--verify-only', action='store_true')
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('--memory-mib', type=int, default=2400)
    a = p.parse_args()
    root, center, out = (x.resolve() for x in (a.research, a.center_build, a.out))
    require(0 <= a.start < a.stop <= 2400 and a.start % 5 == a.stop % 5 == 0 and
            1 <= a.workers <= min(4, (a.stop-a.start)//5) and min(a.timeout, a.memory_mib) > 0 and
            not a.out.is_symlink() and not out.is_relative_to(root) and not out.is_relative_to(center) and
            not center.is_relative_to(out), 'options or output path')
    runner = root/'evidence/extensions/sensitivity/run_generated_steps30.py'
    require(sha(runner.read_bytes()) == sha(Path(__file__).with_name(runner.name).read_bytes()), 'runner')
    ranges, first = [], a.start
    n = (a.stop-a.start)//5
    for i in range(a.workers):
        stop = first + 5*(n//a.workers + (i < n % a.workers))
        ranges.append([first, stop])
        first = stop
    plan = dict(schema=1, commit=a.commit, ranges=ranges, local_signer=a.local_signer,
                timeout=a.timeout, memory_mib=a.memory_mib, runner_sha256=sha(runner.read_bytes()),
                launcher_sha256=sha(Path(__file__).read_bytes()))
    manifest = out/'plan.json'
    if manifest.exists():
        require(json.loads(manifest.read_text(encoding='utf-8')) == plan, 'changed plan')
    else:
        require(not a.verify_only and (not out.exists() or not any(out.iterdir())), 'missing plan')
        out.mkdir(parents=True, exist_ok=True)
        with manifest.open('xb') as f:
            f.write(canonical(plan)+b'\n')
    require(a.verify_only or a.key_file is not None, 'private key required')
    if a.key_file:
        require(not a.key_file.resolve().is_relative_to(root) and not a.key_file.resolve().is_relative_to(out),
                'private key location')
    jobs = []
    for i, (first, stop) in enumerate(ranges):
        cmd = [sys.executable, '-B', str(runner), '--research', str(root), '--commit', a.commit,
               '--mathlib', str(a.mathlib.resolve()), '--center-build', str(center), '--out', str(out/f'worker-{i:02d}'),
               '--start', str(first), '--stop', str(stop), '--timeout', str(a.timeout), '--memory-mib', str(a.memory_mib)]
        if a.local_signer:
            cmd.append('--local-signer')
        if a.verify_only:
            cmd.append('--verify-only')
        else:
            cmd.extend(['--key-file', str(a.key_file.resolve())])
        log = out/f'worker-{i:02d}-{uuid.uuid4().hex}.log'
        f = log.open('wb')
        jobs.append((i, subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT), f, log))
    results = []
    try:
        for i, proc, f, log in jobs:
            code = proc.wait()
            f.close()
            results.append(dict(worker=i, exit_code=code, log_sha256=hashlib.sha256(log.read_bytes()).hexdigest()))
    except BaseException:
        for _, proc, f, _ in jobs:
            if proc.poll() is None:
                proc.terminate()
            f.close()
        raise
    result = dict(plan_sha256=sha(canonical(plan)), workers=results)
    (out/f'run-{uuid.uuid4().hex}.json').write_bytes(canonical(result)+b'\n')
    print('WORKER_RESULTS', json.dumps(results), flush=True)
    sys.exit(0 if all(r['exit_code'] == 0 for r in results) else 1)

if __name__ == '__main__':
    main()
