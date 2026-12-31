"""Run completed groups of affine shards as the primary campaign advances."""
import argparse
from pathlib import Path
import subprocess
import sys
import time


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rows', type=Path, required=True)
    p.add_argument('--first', type=int, default=0)
    p.add_argument('--end', type=int, default=48)
    p.add_argument('--batch-shards', type=int, default=4)
    p.add_argument('--interval', type=float, default=60)
    a, args = p.parse_known_args()
    if not (0 <= a.first < a.end <= 48 and a.batch_shards > 0 and a.interval > 0):
        raise ValueError('invalid range or polling interval')
    runner = Path(__file__).with_name('affine_campaign.py').resolve()
    for first in range(a.first, a.end, a.batch_shards):
        end = min(first+a.batch_shards, a.end)
        while not all((a.rows/f'{k:04d}'/'receipt.json').is_file()
                      for k in range(first*50, end*50)):
            print('WAITING FOR ROOTS', first*50, end*50-1, flush=True)
            time.sleep(a.interval)
        result = subprocess.run([sys.executable, '-OO', str(runner), 'run', '--rows', str(a.rows),
                                 '--first', str(first), '--end', str(end), *args])
        if result.returncode:
            raise SystemExit(result.returncode)
    print('ALL REQUESTED SHARDS COMPLETE', flush=True)


if __name__ == '__main__':
    main()
