"""Negative controls for signed real-step resumption. No private key is needed."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    p = argparse.ArgumentParser()
    for name in ('project', 'templates', 'rows', 'results', 'checkpoint', 'mathlib'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    script = Path(__file__).with_name('checked_neutral_campaign.py')
    with tempfile.TemporaryDirectory(prefix='floquet-neutral-test-') as tmp:
        base = Path(tmp)
        for case in ('valid', 'signature', 'source', 'log', 'weakened', 'duplicate', 'missing', 'input'):
            out = base/case/'out'
            row = out/'rows'/'0799'
            if case != 'missing':
                shutil.copytree(a.results/'rows'/'0799', row)
            rows = a.rows
            if case == 'signature':
                path = row/'receipt.json'
                data = json.loads(path.read_text(encoding='utf-8'))
                data['payload']['seconds'] = 0
                path.write_text(json.dumps(data), encoding='utf-8')
            elif case == 'source':
                with (row/'Neutral0799.lean').open('a', encoding='utf-8') as f:
                    f.write('\n-- altered\n')
            elif case == 'log':
                with (row/'lean.log').open('a', encoding='utf-8') as f:
                    f.write('\nchanged\n')
            elif case == 'weakened':
                path = row/'Neutral0799.lean'
                text = path.read_text(encoding='utf-8')
                old = 'def certified_step : StepCertificate X center expectedEnd expectedU nominalTime'
                if text.count(old) != 1:
                    raise ValueError('statement not found')
                path.write_text(text.replace(old, 'def certified_step : True'), encoding='utf-8')
            elif case == 'duplicate':
                (out/'rows'/'0799-copy').mkdir()
            elif case == 'input':
                rows = base/case/'inputs'
                shutil.copytree(a.rows/'0799', rows/'0799')
                with (rows/'0799'/'Row0799.lean').open('a', encoding='utf-8') as f:
                    f.write('\n-- altered input\n')
            command = [sys.executable, '-X', 'utf8', '-OO', str(script), '--action', 'verify',
                '--project', str(a.project), '--templates', str(a.templates), '--rows', str(rows),
                '--out', str(out), '--checkpoint', str(a.checkpoint), '--mathlib', str(a.mathlib),
                '--start', '799', '--stop', '800', '--workers', '1']
            result = subprocess.run(command, capture_output=True, timeout=180)
            if (result.returncode == 0) != (case == 'valid'):
                raise RuntimeError(f'{case}: unexpected exit {result.returncode}')
            print(case, 'accepted' if result.returncode == 0 else 'rejected', flush=True)


if __name__ == '__main__':
    main()
