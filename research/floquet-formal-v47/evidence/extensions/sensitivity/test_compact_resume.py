"""Check signed compact resumption on disposable copies of a retained row."""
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
    p.add_argument('--runner', type=Path, default=Path(__file__).with_name('neutral_campaign_compact.py'))
    p.add_argument('--build-dir', type=Path, action='append', required=True)
    p.add_argument('--index', type=int, default=2399)
    a = p.parse_args()
    if not 0 <= a.index < 2400:
        raise ValueError('index')
    lake_env = json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=a.mathlib, text=True, encoding='utf-8'))
    env = os.environ.copy()
    env.update(lake_env)
    env['LEAN_PATH'] = os.pathsep.join([str(d.resolve()) for d in a.build_dir]+[env.get('LEAN_PATH', '')])
    tag = f'{a.index:04d}'
    base = [sys.executable, '-X', 'utf8', '-OO', str(a.runner.resolve()),
            '--start', str(a.index), '--stop', str(a.index+1)]
    for n in ('project', 'templates', 'rows', 'checkpoint', 'mathlib', 'dependencies'):
        base += ['--'+n, str(getattr(a, n).resolve())]
    def run(out, action='verify', extra=()):
        return subprocess.run(base+['--out', str(out.resolve()), '--action', action, *extra], env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    if run(a.out) != 0:
        raise ValueError('baseline verification')
    with tempfile.TemporaryDirectory(prefix='floquet-compact-test-') as temp:
        temp = Path(temp)
        if run(a.out, 'materialize', ('--materialize-dir', str(temp/'objects'))) != 0:
            raise ValueError('materialization')
        print('VERIFIED_AND_MATERIALIZED', tag, flush=True)
        for case in ('signature', 'source', 'log', 'compressed', 'missing', 'extra'):
            out = temp/case
            row = out/'rows'/tag
            row.parent.mkdir(parents=True)
            shutil.copytree(a.out/'rows'/tag, row)
            if case == 'signature':
                path = row/'receipt.json'
                v = json.loads(path.read_text(encoding='utf-8'))
                v['payload']['binding']['statement_sha256'] = '0'*64
                path.write_text(json.dumps(v), encoding='utf-8')
            elif case in ('source', 'log', 'compressed'):
                name = {'source':'Neutral'+tag+'.lean', 'log':'lean.log',
                        'compressed':'Neutral'+tag+'.olean.zlib'}[case]
                with (row/name).open('ab') as f:
                    f.write(b'changed')
            elif case == 'missing':
                (row/('Neutral'+tag+'.olean.zlib')).unlink()
            else:
                (row/'extra').write_text('unexpected', encoding='utf-8')
            if run(out) == 0:
                raise ValueError('accepted corruption '+case)
            print('REJECTED', case, flush=True)


if __name__ == '__main__':
    main()
