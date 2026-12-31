"""Check the V47g notebook, source pins and helper binding without Colab."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess

CODE = 'ebc58fffed79be467ac0e8d4395ff98924caa2d9'
DEPENDENCIES = 'ec996913d8a85b8df47072adb69ab8a86fa3fdd8'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--notebook', type=Path, required=True)
    p.add_argument('--checkout', type=Path, required=True)
    a = p.parse_args()
    raw = a.notebook.read_bytes()
    require(a.notebook.with_suffix('.ipynb.sha256').read_text(encoding='utf-8').split()[0] ==
            hashlib.sha256(raw).hexdigest(), 'notebook hash')
    cells = json.loads(raw)['cells']
    for cell in cells:
        if cell['cell_type'] == 'code':
            ast.parse(''.join(cell['source']))
            require(not cell.get('outputs'), 'unexpected stored outputs')
    source = '\n'.join(''.join(c['source']) for c in cells)
    require('CODE_COMMIT = "'+CODE+'"' in source and 'DEPENDENCY_COMMIT = "'+DEPENDENCIES+'"' in source and
            all(x in source for x in ('--legacy-out', '--dependency-commit', '--plan-only')), 'notebook pins')
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=a.checkout, text=True).strip()
    require(head == CODE, 'checkout identity')
    path = 'research/floquet-formal-v47/evidence/extensions/sensitivity/colab_compact11.py'
    committed = subprocess.check_output(['git', 'show', CODE+':'+path], cwd=a.checkout)
    require(hashlib.sha256(committed).hexdigest() in source, 'helper pin')
    require((a.checkout/path).read_bytes() == committed, 'modified helper')
    subprocess.run(['git', 'cat-file', '-e', DEPENDENCIES+'^{commit}'], cwd=a.checkout, check=True)
    print('VERIFIED_NOTEBOOK', len(cells), 'cells', CODE, DEPENDENCIES)


if __name__ == '__main__':
    main()
