"""Check notebook syntax and every immutable Git source pin without execution."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess


def require(ok, message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--notebook', type=Path, required=True)
    a = p.parse_args()
    nb = json.loads(a.notebook.read_text(encoding='utf-8'))
    require(nb['nbformat'] == 4 and len(nb['cells']) == 7, 'notebook format')
    constants = {}
    for cell in nb['cells']:
        if cell['cell_type'] != 'code': continue
        require(cell['outputs'] == [] and cell['execution_count'] is None, 'saved output')
        tree = ast.parse(''.join(cell['source']))
        for n in tree.body:
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                if n.targets[0].id in ('BASE_COMMIT', 'TOOLS_COMMIT', 'MATHLIB_COMMIT', 'LEAN_COMMIT', 'PINNED', 'HELPERS'):
                    constants[n.targets[0].id] = ast.literal_eval(n.value)
    require(constants['BASE_COMMIT'] == '13a039e54e4f9212be51fb728e23bde32a0bc20f' and
        constants['TOOLS_COMMIT'] == 'af54760cadb581ccee0932edd0220993aaec50a9' and
        constants['MATHLIB_COMMIT'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
        constants['LEAN_COMMIT'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc', 'versions')
    prefix = 'research/floquet-formal-v47/evidence/extensions/sensitivity/'
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=a.research, text=True).strip()
    for field, commit in (('PINNED', constants['TOOLS_COMMIT']), ('HELPERS', constants['BASE_COMMIT'])):
        for name, digest in constants[field].items():
            require(Path(name).name == name, 'name')
            raw = subprocess.check_output(['git', 'show', commit + ':' + prefix + name], cwd=top)
            require(sha(raw) == digest, 'pin ' + name)
    print('VERIFIED notebook syntax and', sum(len(constants[k]) for k in ('PINNED', 'HELPERS')), 'Git pins')


if __name__ == '__main__': main()
