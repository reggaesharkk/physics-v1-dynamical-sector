"""Exercise the actual resume verifier against isolated, altered copies."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    p = argparse.ArgumentParser()
    for name in ('project', 'steps', 'rows', 'out'):
        p.add_argument('--' + name, required=True, type=Path)
    p.add_argument('--checkpoint', required=True)
    p.add_argument('--lean', default='lean')
    a = p.parse_args()
    runner = Path(__file__).with_name('affine_campaign.py').resolve()
    with tempfile.TemporaryDirectory(prefix='floquet-resume-tests-') as tmp:
        root = Path(tmp)
        rows = root/'rows'
        rows.mkdir()
        for k in range(50):
            shutil.copytree(a.rows/f'{k:04d}', rows/f'{k:04d}')
        out = root/'out'
        shard = out/'shards'/'00'
        shutil.copytree(a.out/'shards'/'00', shard)
        cmd = [sys.executable, '-OO', str(runner), 'verify', '--project', str(a.project.resolve()),
               '--steps', str(a.steps.resolve()), '--rows', str(rows), '--out', str(out),
               '--checkpoint', a.checkpoint, '--lean', a.lean, '--first', '0', '--end', '1']

        def check(label, accepted):
            result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    encoding='utf-8', errors='replace')
            if (result.returncode == 0) != accepted:
                raise ValueError(label + '\n' + result.stdout[-2000:])
            print(label, 'ACCEPTED' if accepted else 'REJECTED', flush=True)

        check('baseline', True)
        for label, path, change in (
            ('forged signature', shard/'receipt.json', lambda b: b.replace(b'"accepted"', b'"forged"')),
            ('weakened theorem', shard/'Affine0000.lean', lambda b: b.replace(
                b'theorem checked_0000 : ', b'theorem checked_0000 : True -- ', 1)),
            ('duplicate index', shard/'Affine0000.lean', lambda b: b.replace(
                b'checked_0001', b'checked_0000')),
            ('altered inputs', shard/'inputs.json', lambda b: b.replace(b'"0000"', b'"9999"', 1)),
            ('altered log', shard/'lean.log', lambda b: b + b'forged\n'),
            ('altered original source', rows/'0000'/'Row0000.lean', lambda b: b + b'\n'),
        ):
            original = path.read_bytes()
            changed = change(original)
            if changed == original:
                raise ValueError('test did not mutate ' + label)
            try:
                path.write_bytes(changed)
                check(label, False)
            finally:
                path.write_bytes(original)
        path = rows/'0049'/'receipt.json'
        raw = path.read_bytes()
        try:
            path.unlink()
            check('missing original row', False)
        finally:
            path.write_bytes(raw)
        check('restored baseline', True)


if __name__ == '__main__':
    main()
