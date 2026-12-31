"""Check the cgroup-aware Colab notebook and every pinned Git source."""
import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path
import subprocess

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def require(ok, message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(obj): return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--notebook', type=Path, required=True)
    p.add_argument('--manifest', type=Path)
    a = p.parse_args()
    if a.manifest:
        public = Ed25519PublicKey.from_public_bytes(base64.b64decode(
            json.loads((a.research / 'policy.json').read_text(encoding='utf-8'))['public_key'], validate=True))
        doc = json.loads(a.manifest.read_bytes())
        require(set(doc) == {'payload', 'signature'}, 'manifest shape')
        public.verify(base64.b64decode(doc['signature'], validate=True), canonical(doc['payload']))
        m = doc['payload']
        require(m['format'] == 'floquet-colab-55-1' and m['notebook_sha256'] == sha(a.notebook.read_bytes()) and
                m['audit_sha256'] == sha(Path(__file__).read_bytes()), 'signed notebook binding')
        files = {f.relative_to(a.manifest.parent).as_posix(): f for f in a.manifest.parent.rglob('*')
                 if f.is_file() and f != a.manifest}
        require(set(files) == set(m['files']) and all(sha(f.read_bytes()) == m['files'][n]
                for n, f in files.items()), 'notebook files')
    nb = json.loads(a.notebook.read_text(encoding='utf-8'))
    require(nb['nbformat'] == 4 and len(nb['cells']) == 7, 'notebook format')
    constants = {}; code = ''
    for cell in nb['cells']:
        if cell['cell_type'] != 'code': continue
        require(cell['outputs'] == [] and cell['execution_count'] is None, 'saved output')
        source = ''.join(cell['source']); code += source + '\n'
        tree = ast.parse(source)
        for n in tree.body:
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                if n.targets[0].id in ('BASE_COMMIT', 'TOOLS_COMMIT', 'MATHLIB_COMMIT', 'LEAN_COMMIT', 'PINNED', 'HELPERS'):
                    constants[n.targets[0].id] = ast.literal_eval(n.value)
    require(constants['BASE_COMMIT'] == '13a039e54e4f9212be51fb728e23bde32a0bc20f' and
        constants['TOOLS_COMMIT'] == 'bb5e5222dd9fa0c68ab9e993a11f414a5c0faaae' and
        constants['MATHLIB_COMMIT'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
        constants['LEAN_COMMIT'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc', 'versions')
    if a.manifest:
        require(m['base_commit'] == constants['BASE_COMMIT'] and m['tools_commit'] == constants['TOOLS_COMMIT'],
                'manifest versions')
    require('run_wide_batches55.py' in constants['PINNED'] and 'memory_limits55.py' in constants['PINNED'] and
            'bounded_available_memory(available_memory())' in code and 'runs-v50' in code, 'scheduler and resume')
    prefix = 'research/floquet-formal-v47/evidence/extensions/sensitivity/'
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=a.research, text=True).strip()
    for field, commit in (('PINNED', constants['TOOLS_COMMIT']), ('HELPERS', constants['BASE_COMMIT'])):
        for name, digest in constants[field].items():
            require(Path(name).name == name, 'name')
            raw = subprocess.check_output(['git', 'show', commit + ':' + prefix + name], cwd=top)
            require(sha(raw) == digest, 'pin ' + name)
    print('VERIFIED notebook syntax and', sum(len(constants[k]) for k in ('PINNED', 'HELPERS')), 'Git pins')


if __name__ == '__main__': main()
