"""Check the pinned V62 notebook, its Git sources and reset safeguards."""
import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path
import subprocess

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, why):
    if not ok: raise ValueError(why)

def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'notebook', 'manifest'): p.add_argument('--' + n, type=Path, required=True)
    a = p.parse_args(); root = a.research.resolve()
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(json.loads((root / 'policy.json').read_text())['public_key'], validate=True))
    d = json.loads(a.manifest.read_bytes()); require(set(d) == {'payload', 'signature'}, 'manifest shape')
    pub.verify(base64.b64decode(d['signature'], validate=True), canonical(d['payload'])); m = d['payload']
    require(m['format'] == 'floquet-colab-62-1' and m['notebook_sha256'] == sha(a.notebook.read_bytes()) and
            m['audit_sha256'] == sha(Path(__file__).read_bytes()), 'manifest binding')
    files = {f.relative_to(a.manifest.parent).as_posix(): f for f in a.manifest.parent.rglob('*')
             if f.is_file() and f != a.manifest}
    require(not any(f.is_symlink() for f in a.manifest.parent.rglob('*')) and set(files) == set(m['files']) and
            all(sha(f.read_bytes()) == m['files'][n] for n, f in files.items()), 'notebook files')
    nb = json.loads(a.notebook.read_text(encoding='utf-8')); require(nb['nbformat'] == 4 and len(nb['cells']) == 7, 'format')
    constants, code = {}, ''
    for cell in nb['cells']:
        if cell['cell_type'] != 'code': continue
        require(cell['outputs'] == [] and cell['execution_count'] is None, 'saved outputs')
        s = ''.join(cell['source']); code += s + '\n'
        for n in ast.parse(s).body:
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                if n.targets[0].id in ('BASE_COMMIT', 'TOOLS_COMMIT', 'MATHLIB_COMMIT', 'LEAN_COMMIT', 'PINNED', 'HELPERS'):
                    constants[n.targets[0].id] = ast.literal_eval(n.value)
    require(constants['BASE_COMMIT'] == m['base_commit'] == '13a039e54e4f9212be51fb728e23bde32a0bc20f' and
            constants['TOOLS_COMMIT'] == m['tools_commit'] and
            constants['MATHLIB_COMMIT'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
            constants['LEAN_COMMIT'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
            'run_verified_return57.py' in constants['PINNED'] and 'run_campaign62.py' in constants['PINNED'] and
            'run_attraction61.py' in constants['PINNED'] and 'run_verified_attraction62.py' in constants['PINNED'] and
            'AttractionShards62.lean' in constants['PINNED'] and 'run_wide_adaptive59.py' in constants['PINNED'] and
            'generate_verified_return57.py' in constants['PINNED'] and 'dont_write_bytecode' in code and
            'bounded_available_memory' in code and 'authenticate_key()' in code and 'runs-v50' in code and
            'git push' not in code and 'FLOQUET_COLAB_V01_V45_CODEX_CHECKPOINT.zip' not in code, 'versions and safeguards')
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    prefix = 'research/floquet-formal-v47/evidence/extensions/sensitivity/'
    for field, commit in (('PINNED', constants['TOOLS_COMMIT']), ('HELPERS', constants['BASE_COMMIT'])):
        for name, h in constants[field].items():
            require(Path(name).name == name, 'name')
            raw = subprocess.check_output(['git', 'show', commit + ':' + prefix + name], cwd=top)
            require(sha(raw) == h, 'pin ' + name)
    print('VERIFIED notebook syntax and', sum(len(constants[k]) for k in ('PINNED', 'HELPERS')), 'Git pins')

if __name__ == '__main__': main()
