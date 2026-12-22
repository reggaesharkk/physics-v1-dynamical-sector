"""Check the notebook structure, source pin and embedded helper checksum."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

PIN = 'ec996913d8a85b8df47072adb69ab8a86fa3fdd8'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, default=Path(__file__).resolve().parents[3])
    a = p.parse_args()
    book = a.research/'FloquetV47f.ipynb'
    raw = book.read_bytes()
    require(sha(raw) == book.with_suffix('.ipynb.sha256').read_text(encoding='utf-8').split()[0], 'notebook hash')
    nb = json.loads(raw)
    require(nb['nbformat'] == 4, 'notebook format')
    code = [''.join(c['source']) for c in nb['cells'] if c['cell_type'] == 'code']
    trees = [ast.parse(src) for src in code]
    assignments = {}
    for tree in trees:
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                if name in ('CODE_COMMIT', 'COLAB_SOURCE', 'COLAB_SHA256'):
                    require(name not in assignments, 'duplicate assignment '+name)
                    assignments[name] = ast.literal_eval(node.value)
    helper = a.research/'evidence/extensions/sensitivity/colab_olean8.py'
    require(assignments['CODE_COMMIT'] == PIN and assignments['COLAB_SOURCE'].encode() == helper.read_bytes() and
            assignments['COLAB_SHA256'] == sha(helper.read_bytes()), 'embedded helper or pin')
    require(all(not c.get('outputs') for c in nb['cells'] if c['cell_type'] == 'code'), 'stored output')
    print('VERIFIED_NOTEBOOK', len(code), 'code cells', 'commit', PIN, 'sha256', sha(raw))


if __name__ == '__main__':
    main()
