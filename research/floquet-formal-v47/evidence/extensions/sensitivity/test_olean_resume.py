"""Exercise signed object resume rejection without altering accepted evidence."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    p = argparse.ArgumentParser()
    for n in ('project', 'templates', 'rows', 'out', 'checkpoint', 'mathlib', 'dependencies'):
        p.add_argument('--'+n, type=Path, required=True)
    p.add_argument('--build-dir', type=Path, action='append', required=True)
    a = p.parse_args()
    lake = shutil.which('lake')
    env = os.environ.copy()
    env.update(json.loads(subprocess.check_output([lake, 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=a.mathlib, text=True)))
    env['LEAN_PATH'] = os.pathsep.join([str(x.resolve()) for x in a.build_dir]+[env.get('LEAN_PATH', '')])
    runner = Path(__file__).with_name('neutral_campaign_olean.py').resolve()
    cmd = [sys.executable, '-X', 'utf8', '-OO', str(runner), '--action', 'verify', '--start', '0', '--stop', '1']
    for n in ('project', 'templates', 'rows', 'checkpoint', 'mathlib', 'dependencies'):
        cmd += ['--'+n, str(getattr(a, n).resolve())]
    def verify(out):
        return subprocess.run(cmd+['--out', str(out.resolve())], env=env, capture_output=True).returncode
    if verify(a.out) != 0:
        raise ValueError('baseline resume failed')
    for case in ('signature', 'source', 'object', 'log', 'missing', 'extra'):
        with tempfile.TemporaryDirectory(prefix='floquet-negative-') as tmp:
            out = Path(tmp)
            row = out/'rows'/'0000'
            row.parent.mkdir()
            shutil.copytree(a.out/'rows'/'0000', row)
            if case == 'signature':
                receipt = json.loads((row/'receipt.json').read_text(encoding='utf-8'))
                receipt['signature'] = 'A'*88
                (row/'receipt.json').write_text(json.dumps(receipt), encoding='utf-8')
            elif case in ('source', 'object', 'log'):
                name = {'source':'Neutral0000.lean', 'object':'Neutral0000.olean', 'log':'lean.log'}[case]
                with (row/name).open('ab') as f:
                    f.write(b'changed')
            elif case == 'missing':
                (row/'Neutral0000.olean').unlink()
            else:
                (row/'extra').write_text('unexpected', encoding='utf-8')
            if verify(out) == 0:
                raise ValueError('accepted corrupted '+case)
            print('REJECTED', case, flush=True)


if __name__ == '__main__':
    main()
