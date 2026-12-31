"""Resume the bounded Floquet campaign using authenticated existing objects."""
import argparse
from pathlib import Path
import subprocess
import sys
import time


def main():
    p = argparse.ArgumentParser()
    for name in ('research', 'mathlib', 'sealed', 'wide', 'centers', 'key-file'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--legacy-core', type=Path)
    p.add_argument('--commit', required=True)
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--local-signer', action='store_true')
    p.add_argument('--phase', choices=('all', 'first-wide', 'narrow', 'wide', 'final'), default='all')
    a = p.parse_args()
    tools = Path(__file__).resolve().parent
    common = ['--research', str(a.research.resolve()), '--mathlib', str(a.mathlib.resolve()),
              '--key-file', str(a.key_file.resolve()), '--commit', a.commit,
              '--original-centers', str(a.centers.resolve())]
    if a.legacy_core:
        common += ['--legacy-core', str(a.legacy_core.resolve())]

    def run(label, args):
        start = time.monotonic()
        print('START', label, flush=True)
        subprocess.run([sys.executable, '-B', *map(str, args)], check=True)
        print('DONE', label, round(time.monotonic() - start, 3), flush=True)

    def wide(phase, start, stop):
        run(f'wide-{phase}-{start}-{stop}', [tools / 'run_wide_batches51.py', *common,
            '--objects', a.sealed.resolve(), '--out', a.wide.resolve(), '--workers', a.workers,
            '--phase', phase, '--start', start, '--stop', stop])

    def sealed(mode, start=None, stop=None):
        args = [tools / 'run_sealed40.py', *common, '--out', a.sealed.resolve(), '--mode', mode]
        if a.local_signer:
            args.append('--local-signer')
        if start is not None:
            args += ['--start', start, '--stop', stop]
        run('sealed-' + mode, args)

    if a.phase in ('all', 'first-wide'):
        wide('shards', 5, 6)
    if a.phase in ('all', 'narrow'):
        sealed('chunks', 0, 250)
        sealed('ledger')
        sealed('shards', 0, 5)
    if a.phase in ('all', 'wide'):
        wide('shards', 6, 48)
    if a.phase in ('all', 'final'):
        wide('final', 5, 48)


if __name__ == '__main__':
    main()
