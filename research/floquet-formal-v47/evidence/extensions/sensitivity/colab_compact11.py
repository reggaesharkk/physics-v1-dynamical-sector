"""Resume compact V47 checks, reusing verified earlier Colab work."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

LEAN = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB = '56a005855ea17e0b0958f73ec801ae140b0a1679'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def capture(args, cwd=None):
    return subprocess.check_output([str(x) for x in args], cwd=cwd, text=True, encoding='utf-8').strip()


def run(args, **kwargs):
    subprocess.run([str(x) for x in args], check=True, **kwargs)


def validate_bundle(folder, commit, plan, public):
    require(folder.is_dir() and not folder.is_symlink(), 'invalid bundle directory')
    paths = list(folder.iterdir())
    require(all(p.is_file() and not p.is_symlink() for p in paths), 'unexpected bundle entry')
    manifest = folder/'dependencies.json'
    signature = folder/'dependencies.sig'
    report_path = folder/'build-report.json'
    public.verify(signature.read_bytes(), manifest.read_bytes())
    dep = json.loads(manifest.read_text(encoding='utf-8'))
    report = json.loads(report_path.read_text(encoding='utf-8'))
    require(dep['version'] == 1 and dep['source_commit'] == commit and dep['lean_git'] == LEAN and
            dep['mathlib_git'] == MATHLIB and dep['origin'] == 'fresh_build_report' and
            dep['build_report_sha256'] == sha(report_path), 'dependency identity')
    require((report['commit'], report['lean'], report['mathlib']) == (commit, LEAN, MATHLIB), 'report identity')
    modules = dep['modules']
    names = [m['module'] for m in modules]
    require(names and len(set(names)) == len(names) and all(re.fullmatch('[A-Za-z_][A-Za-z_0-9]*', n) for n in names),
            'module names')
    require([(m['module'], m['source_sha256']) for m in modules] == [(n, sha(p)) for n, p, _ in plan],
            'source plan')
    require([{k: m[k] for k in ('module', 'source_sha256', 'olean_sha256')} for m in report['modules']] == modules,
            'build report mismatch')
    expected = {'dependencies.json', 'dependencies.sig', 'build-report.json'} | {n+'.olean' for n in names}
    require({p.name for p in paths} == expected, 'bundle layout')
    require(all(sha(folder/(m['module']+'.olean')) == m['olean_sha256'] for m in modules), 'object hash')
    return sha(manifest)


def legacy_prefix(folder):
    if not folder.exists():
        return 0
    require(folder.is_dir() and not folder.is_symlink(), 'invalid legacy output')
    rows = folder/'rows'
    if not rows.exists():
        return 0
    require(rows.is_dir() and not rows.is_symlink(), 'invalid legacy rows')
    entries = list(rows.iterdir())
    require(all(p.is_dir() and not p.is_symlink() and re.fullmatch('[0-9]{4}', p.name)
                for p in entries), 'invalid legacy index')
    indices = sorted(int(p.name) for p in entries)
    require(indices == list(range(len(indices))) and len(indices) <= 2400, 'legacy rows have gaps')
    return len(indices)


def check_compact_indices(folder, legacy):
    if folder.exists():
        require(folder.is_dir() and not folder.is_symlink() and all(p.is_dir() and not p.is_symlink() and
                re.fullmatch('[0-9]{4}', p.name) and legacy <= int(p.name) < 2400
                for p in folder.iterdir()), 'overlapping or invalid compact rows')


def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'rows', 'out', 'legacy-out', 'checkpoint', 'cache', 'local-build'):
        p.add_argument('--'+n, type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--dependency-commit', required=True)
    p.add_argument('--key-file', type=Path)
    p.add_argument('--action', choices=('run', 'verify'), default='run')
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('--memory-mib', type=int, default=2400)
    p.add_argument('--stop', type=int, default=2400)
    a = p.parse_args()
    require(re.fullmatch('[0-9a-f]{40}', a.commit) and re.fullmatch('[0-9a-f]{40}', a.dependency_commit) and 1 <= a.stop <= 2400 and
            min(a.workers, a.timeout, a.memory_mib) > 0, 'options')
    root, mathlib = a.research.resolve(), a.mathlib.resolve()
    sens = root/'evidence/extensions/sensitivity'
    sys.path.insert(0, str(sens))
    import build_analytic7 as builder
    require(capture(['git', 'rev-parse', 'HEAD'], root) == a.commit and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], root), 'research checkout')
    require(capture(['git', 'rev-parse', 'HEAD'], mathlib) == MATHLIB and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], mathlib), 'mathlib checkout')
    require(capture(['lean', '--githash']) == LEAN and 'version 4.35.0,' in capture(['lean', '--version']),
            'Lean toolchain')
    require(all((a.rows/f'{k:04d}'/'receipt.json').is_file() for k in range(a.stop)), 'missing integer receipts')
    plan = builder.plan(root, a.dependency_commit)
    policy = json.loads((root/'policy.json').read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(base64.b64decode(policy['public_key'], validate=True))
    key = None
    if a.action == 'run':
        require(a.key_file is not None, 'private signing key required')
        key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
        require(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw) ==
                base64.b64decode(policy['public_key'], validate=True), 'signing key mismatch')
    cache, local = a.cache.resolve(), a.local_build.resolve()
    require(not a.cache.is_symlink() and not a.local_build.is_symlink() and cache != local and
            not cache.is_relative_to(local) and not local.is_relative_to(cache), 'cache paths')
    local.parent.mkdir(parents=True, exist_ok=True)
    legacy = legacy_prefix(a.legacy_out)
    check_compact_indices(a.out/'rows', legacy)
    require(cache.exists() or legacy == 0, 'legacy receipts require their original authenticated cache')
    if cache.exists():
        cache_hash = validate_bundle(cache, a.dependency_commit, plan, public)
        if not local.exists():
            with tempfile.TemporaryDirectory(prefix='floquet-copy-', dir=local.parent) as tmp:
                staged = Path(tmp)/'bundle'
                shutil.copytree(cache, staged)
                require(validate_bundle(staged, a.dependency_commit, plan, public) == cache_hash, 'copied cache changed')
                staged.rename(local)
        require(validate_bundle(local, a.dependency_commit, plan, public) == cache_hash, 'local cache differs')
    else:
        require(a.action == 'run' and not local.exists(), 'authenticated cache required')
        cache.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='floquet-build-', dir=local.parent) as tmp:
            staged = Path(tmp)/'bundle'
            run([sys.executable, '-X', 'utf8', '-OO', sens/'build_analytic7.py', '--research', root,
                 '--commit', a.dependency_commit, '--project', mathlib, '--build-dir', staged,
                 '--timeout', a.timeout, '--memory-mib', a.memory_mib])
            run([sys.executable, '-X', 'utf8', '-OO', sens/'make_dependency_manifest.py', '--research', root,
                 '--commit', a.dependency_commit, '--build-dir', staged, '--build-report', staged/'build-report.json',
                 '--out', staged/'dependencies.json'])
            (staged/'dependencies.sig').write_bytes(key.sign((staged/'dependencies.json').read_bytes()))
            cache_hash = validate_bundle(staged, a.dependency_commit, plan, public)
            with tempfile.TemporaryDirectory(prefix='floquet-cache-', dir=cache.parent) as dest:
                copied = Path(dest)/'bundle'
                shutil.copytree(staged, copied)
                require(validate_bundle(copied, a.dependency_commit, plan, public) == cache_hash, 'cache copy changed')
                require(not cache.exists(), 'cache appeared during build')
                copied.rename(cache)
            staged.rename(local)
    deps = local/'dependencies.json'
    print('AUTHENTICATED_DEPENDENCIES', sha(deps), flush=True)
    shared = ['--project', root, '--templates', sens, '--rows', a.rows.resolve(), '--out', a.out.resolve(),
              '--checkpoint', a.checkpoint.resolve(), '--mathlib', mathlib]
    lake_env = json.loads(capture(['lake', 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'], mathlib))
    env = os.environ.copy()
    env.update(lake_env)
    env['LEAN_PATH'] = str(local)+os.pathsep+env.get('LEAN_PATH', '')
    start = min(legacy, a.stop)
    if start:
        run([sys.executable, '-X', 'utf8', '-OO', sens/'neutral_campaign_olean.py', '--action', 'verify',
             '--project', root, '--templates', sens, '--rows', a.rows.resolve(), '--out', a.legacy_out.resolve(),
             '--checkpoint', a.checkpoint.resolve(), '--mathlib', mathlib, '--dependencies', deps, '--start', 0, '--stop', start,
             '--workers', a.workers, '--timeout', a.timeout, '--memory-mib', a.memory_mib], env=env)
    print('VERIFIED_LEGACY_PREFIX', start, flush=True)
    if start == a.stop:
        return
    if a.action == 'run':
        run([sys.executable, '-X', 'utf8', '-OO', sens/'watch_compact_steps.py', *shared,
             '--key-file', a.key_file.resolve(), '--dependencies', deps, '--build-dir', local, '--start', start,
             '--workers', a.workers, '--timeout', a.timeout, '--memory-mib', a.memory_mib, '--stop', a.stop])
    else:
        run([sys.executable, '-X', 'utf8', '-OO', sens/'neutral_campaign_compact.py', '--action', 'verify',
             *shared, '--dependencies', deps, '--start', start, '--stop', a.stop,
             '--workers', a.workers, '--timeout', a.timeout, '--memory-mib', a.memory_mib], env=env)


if __name__ == '__main__':
    main()
