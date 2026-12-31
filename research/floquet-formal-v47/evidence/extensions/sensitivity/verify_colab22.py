"""Check notebook syntax, clean outputs and exact Git-pinned helper hashes."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess


def require(ok, message):
    if not ok:
        raise ValueError(message)


def assignment(cells, name):
    found = []
    for cell in cells:
        if cell['cell_type'] != 'code':
            continue
        for node in ast.parse(''.join(cell['source'])).body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
                found.append(ast.literal_eval(node.value))
    require(len(found) == 1, 'assignment '+name)
    return found[0]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--notebook', type=Path, required=True)
    p.add_argument('--checkout', type=Path, required=True)
    a = p.parse_args()
    raw = a.notebook.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(a.notebook.with_suffix('.ipynb.sha256').read_text(encoding='utf-8').strip() ==
            digest+'  '+a.notebook.name, 'notebook hash')
    book = json.loads(raw)
    require(book['nbformat'] == 4, 'notebook format')
    cells = book['cells']
    for cell in cells:
        if cell['cell_type'] == 'code':
            ast.parse(''.join(cell['source']))
            require(cell['execution_count'] is None and not cell['outputs'], 'stored output')
    commit = assignment(cells, 'CODE_COMMIT')
    dependency = assignment(cells, 'DEPENDENCY_COMMIT')
    require(re.fullmatch('[0-9a-f]{40}', commit) and re.fullmatch('[0-9a-f]{40}', dependency), 'commit pins')
    require(assignment(cells, 'LEAN_GIT') == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
            assignment(cells, 'CHECKPOINT_SHA') == 'a6cf79fb694de89726cc2f66866d0238f0fdc293c76c2abc08c48d904a0d6018',
            'toolchain or checkpoint pin')
    helpers = assignment(cells, 'PINNED_HELPERS')
    require(set(helpers) == {'split_source14.py', 'verify_split_sources17.py', 'split_campaign15.py', 'verify_split_sources20.py', 'verify_delta16.py', 'portable_shards15.py', 'verify_split_sources15.py', 'colab_split20.py', 'verify_delta20.py'}, 'helper set')
    for name, expected in helpers.items():
        path = 'research/floquet-formal-v47/evidence/extensions/sensitivity/'+name
        raw = subprocess.check_output(['git', 'show', commit+':'+path], cwd=a.checkout)
        require(hashlib.sha256(raw).hexdigest() == expected, 'helper '+name)
    for oid in (commit, dependency):
        actual = subprocess.check_output(['git', 'rev-parse', oid+'^{commit}'], cwd=a.checkout, text=True).strip()
        require(actual == oid, 'missing pinned commit')
    print('VERIFIED_NOTEBOOK22', commit, len(cells), 'cells', len(helpers), 'helpers', digest)


if __name__ == '__main__':
    main()
