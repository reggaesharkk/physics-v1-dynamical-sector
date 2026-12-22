"""Resume the complete Floquet verification using a private object store."""
import argparse
from pathlib import Path
import subprocess
import sys
import time

def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'work', 'key-file'):
        p.add_argument('--' + n, type=Path, required=True)
    p.add_argument('--legacy-core', type=Path)
    p.add_argument('--commit', required=True)
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--phase', choices=('all', 'centers', 'core', 'analytics', 'wide', 'narrow', 'final', 'verify'),
                   default='all')
    a = p.parse_args()
    root, ml, work, key = (x.resolve() for x in (a.research, a.mathlib, a.work, a.key_file))
    here = Path(__file__).resolve().parent
    if work.is_relative_to(root) or key.is_relative_to(root) or key.is_relative_to(work):
        raise ValueError('private workspace and key must be separate from the checkout')
    if not 1 <= a.workers <= 4: raise ValueError('worker count')
    centers, sealed, wide = (work / x for x in ('original-centers', 'sealed', 'wide'))
    r53, r54, r55, ledger, final = (work / x for x in ('return53', 'return54', 'return55', 'ledger56', 'final57'))
    attraction, attracting_final = work / 'attraction61', work / 'attracting-final62'
    common = ['--research', root, '--mathlib', ml, '--commit', a.commit]
    keyed = common + ['--key-file', key]
    legacy = ['--legacy-core', a.legacy_core.resolve()] if a.legacy_core else []

    def run(script, args):
        print('START', script, flush=True)
        start = time.monotonic()
        subprocess.run([sys.executable, '-B', str(here / script), *map(str, args)], check=True)
        print('DONE', script, round(time.monotonic() - start, 3), flush=True)

    def center(verify=False):
        script = root / 'evidence/extensions/sensitivity/run_center_blocks22.py'
        args = common + ['--out', centers, '--start', 0, '--stop', 48, '--local-signer']
        args += ['--verify-only'] if verify else ['--key-file', key]
        print('START center blocks', flush=True)
        subprocess.run([sys.executable, '-B', str(script), *map(str, args)], check=True)

    def seal(mode, start=None, stop=None, verify=False):
        args = keyed + legacy + ['--out', sealed, '--original-centers', centers, '--mode', mode, '--local-signer']
        if start is not None: args += ['--start', start, '--stop', stop]
        if verify: args.append('--verify-only')
        run('run_sealed40.py', args)

    def analytics():
        seal('ledger')
        run('run_return53b.py', keyed + legacy + ['--objects', sealed, '--source', here / 'SignedReturnJoint53b.lean',
            '--out', r53])
        run('run_return54.py', keyed + legacy + ['--objects', sealed, '--source', here / 'ReturnFloquet54.lean',
            '--out', r54, '--prior', r53])
        run('run_return55.py', keyed + legacy + ['--objects', sealed, '--source', here / 'ReturnInterior55.lean',
            '--out', r55, '--prior', r54, '--prior-older', r53])
        run('run_ledger57.py', keyed + legacy + ['--objects', sealed, '--source', here / 'ReturnLedger56.lean',
            '--out', ledger, '--prior', r55, '--prior-54', r54, '--prior-53', r53, '--centers', centers])
        run('run_attraction61.py', keyed + legacy + ['--objects', sealed, '--out', attraction,
            '--prior', r55, '--prior-54', r54, '--prior-53', r53, '--ledger', ledger, '--centers', centers])

    def wide_blocks():
        run('run_wide_adaptive59.py', keyed + legacy + ['--objects', sealed, '--out', wide,
            '--original-centers', centers, '--workers', a.workers, '--start', 5, '--stop', 48])

    def narrow():
        seal('chunks', 0, 250); seal('shards', 0, 5)

    def finish(verify=False):
        args = keyed + legacy + ['--sealed', sealed, '--wide', wide, '--centers', centers, '--out', final,
            '--return-53', r53, '--return-54', r54, '--return-55', r55, '--ledger', ledger]
        if not verify: run('run_verified_return57.py', args)
        args = keyed + legacy + ['--sealed', sealed, '--wide', wide, '--centers', centers,
            '--out', attracting_final, '--return-53', r53, '--return-54', r54, '--return-55', r55,
            '--ledger', ledger, '--attraction', attraction, '--prior-final', final]
        if verify: args.append('--verify-only')
        run('run_verified_attraction62.py', args)

    if a.phase == 'all':
        center(); seal('core'); analytics(); wide_blocks(); narrow(); finish()
    elif a.phase == 'centers': center()
    elif a.phase == 'core': seal('core')
    elif a.phase == 'analytics': analytics()
    elif a.phase == 'wide': wide_blocks()
    elif a.phase == 'narrow': narrow()
    elif a.phase == 'final': finish()
    else:
        center(True); seal('chunks', 0, 250, True); finish(True)

if __name__ == '__main__': main()
