"""Consolidate signed historical inputs and resume the pinned Colab campaign."""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import uuid

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


def require(ok, message):
    if not ok:
        raise ValueError(message)


def intervals(values):
    values = sorted(values)
    if not values:
        return
    first = previous = values[0]
    for k in values[1:]:
        if k != previous+1:
            yield first, previous+1
            first = k
        previous = k
    yield first, previous+1


def select_previous_real_roots(folders, stop, split, legacy, by_receipt, view, public, canonical):
    """Select the exact signed integer receipt bound by each prior real step."""
    seen = set()
    for folder in folders:
        require(folder.is_dir() and not folder.is_symlink(), 'previous real rows')
        for path in folder.iterdir():
            require(path.is_dir() and not path.is_symlink() and re.fullmatch('[0-9]{4}', path.name), 'previous real row')
            k = int(path.name)
            require(k < 2400 and k not in seen and k not in legacy, 'duplicate or invalid previous real row')
            seen.add(k)
            if k >= stop or k in split:
                continue
            signed = json.loads((path/'receipt.json').read_text(encoding='utf-8'))
            public.verify(base64.b64decode(signed['signature'], validate=True), canonical(signed['payload']))
            binding = signed['payload']['binding']
            require(signed['payload']['status'] == 'accepted' and binding['index'] == k, 'previous real receipt')
            key = (k, binding['root_receipt_sha256'])
            require(key in by_receipt, 'missing matching previous integer receipt '+str(k))
            for name in (f'Row{k:04d}.lean', 'lean.log', 'receipt.json'):
                shutil.copyfile(by_receipt[key]/name, view/f'{k:04d}'/name)


def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'checkpoint', 'work', 'cache', 'local-build'):
        p.add_argument('--'+n, type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--dependency-commit', required=True)
    p.add_argument('--previous-rows', type=Path, action='append', default=[])
    p.add_argument('--previous-real-rows', type=Path, action='append', default=[])
    p.add_argument('--previous-dependencies', type=Path, action='append', default=[])
    p.add_argument('--key-file', type=Path)
    p.add_argument('--action', choices=('run', 'verify'), default='run')
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--real-workers', type=int, default=1)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--check-only', action='store_true')
    a = p.parse_args()
    require(re.fullmatch('[0-9a-f]{40}', a.commit) and re.fullmatch('[0-9a-f]{40}', a.dependency_commit) and
            0 < a.stop <= 2400 and min(a.workers, a.real_workers) > 0, 'options')
    root, ml, work = a.research.resolve(), a.mathlib.resolve(), a.work.resolve()
    require(not a.work.is_symlink() and not work.is_relative_to(root), 'private output path')
    sens, ext = root/'evidence/extensions/sensitivity', root/'evidence/extensions'
    sys.path[:0] = [str(root), str(sens)]
    import campaign as c
    from split_campaign15 import exclusive
    from build_analytic7 import plan
    from colab_compact11 import capture, run, validate_bundle

    require(capture(['git', 'rev-parse', 'HEAD'], root) == a.commit and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], root), 'research checkout')
    require(capture(['git', 'rev-parse', 'HEAD'], ml) == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], ml), 'mathlib checkout')
    lean, tc = c.toolchain(shutil.which('lean'))
    policy = json.loads((root/'policy.json').read_text(encoding='utf-8'))
    public_raw = c.un64(policy['public_key'])
    public = Ed25519PublicKey.from_public_bytes(public_raw)
    if a.action == 'run' and not a.check_only:
        require(a.key_file is not None, 'private signing key required')
        key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
        require(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw) == public_raw,
                'signing key mismatch')
    env = os.environ.copy()
    env.update(PYTHONDONTWRITEBYTECODE='1', PYTHONOPTIMIZE='2')
    py = [sys.executable, '-X', 'utf8', '-OO', '-B']
    run([*py, sens/'verify_delta16.py', '--research', root, '--checkpoint', a.checkpoint], env=env)
    run([*py, sens/'verify_split_sources15.py', '--research', root, '--checkpoint', a.checkpoint], env=env)
    run([*py, sens/'verify_split_sources17.py', '--research', root, '--checkpoint', a.checkpoint], env=env)
    run([*py, sens/'verify_delta20.py', '--research', root, '--checkpoint', a.checkpoint], env=env)
    run([*py, sens/'verify_split_sources20.py', '--research', root, '--checkpoint', a.checkpoint], env=env)
    ds = c.Dataset(a.checkpoint)

    def signed_row(path, k):
        data = json.loads((path/'receipt.json').read_text(encoding='utf-8'))
        public.verify(c.un64(data['signature']), c.canonical(data['payload']))
        old = data['payload']['binding']['toolchain']
        require(set(old) == {'git', 'version', 'executable_sha256'} and old['git'] == tc['git'] and
                'version 4.35.0,' in old['version'] and re.fullmatch('[0-9a-f]{64}', old['executable_sha256']),
                'historical row toolchain')
        return c.verify_record(path, ds, k, old, public)

    def collect(folder, selected, alternate):
        if not folder.exists():
            return
        require(folder.is_dir() and not folder.is_symlink(), 'row source directory')
        for path in sorted(folder.iterdir()):
            require(path.is_dir() and not path.is_symlink() and re.fullmatch('[0-9]{4}', path.name) and
                    int(path.name) < 2400, 'row index')
            k = int(path.name)
            if k >= a.stop:
                continue
            payload = signed_row(path, k)
            binding = payload['binding']
            identity = tuple(binding[n] for n in ('source_sha256', 'statement_sha256', 'input_row_sha256'))
            receipt = c.digest(path/'receipt.json')
            by_receipt[(k, receipt)] = path
            if k in selected:
                require(selected[k][1] == identity, 'conflicting historical row '+str(k))
                alternate.setdefault(str(k), []).append(receipt)
            else:
                selected[k] = (path, identity, receipt)

    try:
        with exclusive(work):
            fresh = work/'integer/rows'
            if fresh.exists():
                for path in list(fresh.iterdir()):
                    require(path.is_dir() and not path.is_symlink() and re.fullmatch('[0-9]{4}', path.name), 'partial row')
                    if not (path/'receipt.json').is_file():
                        recovery = work/'recovered-partials'
                        recovery.mkdir(exist_ok=True)
                        path.rename(recovery/(path.name+'-'+str(uuid.uuid4())))
            selected, alternate, by_receipt = {}, {}, {}
            for folder in [root/'evidence/rows', fresh, *a.previous_rows]:
                collect(folder, selected, alternate)
            missing = set(range(a.stop))-selected.keys()
            if a.check_only:
                print('CHECKED_HISTORICAL_ROWS', len(selected), 'missing', len(missing), flush=True)
                return
            if missing:
                require(a.action == 'run', 'missing integer rows '+str(min(missing)))
                for first, end in intervals(missing):
                    run([*py, root/'checked_campaign.py', 'run', '--checkpoint', a.checkpoint, '--out', work/'integer',
                         '--start', first, '--stop', end, '--workers', a.workers, '--batch-size', 8,
                         '--timeout', 240, '--memory-mib', 1600, '--key-file', a.key_file], env=env)
                selected, alternate, by_receipt = {}, {}, {}
                for folder in [root/'evidence/rows', fresh, *a.previous_rows]:
                    collect(folder, selected, alternate)
                require(set(selected) == set(range(a.stop)), 'incomplete integer coverage')
            ledger = dict(commit=a.commit, checkpoint_sha256=c.CHECKPOINT,
                          selected={str(k): v[2] for k, v in selected.items()}, alternate=alternate)
            c.atomic(work/'ledgers'/(str(uuid.uuid4())+'.json'), c.canonical(ledger)+b'\n')

            expected = plan(root, a.dependency_commit)
            cache, local = a.cache.resolve(), a.local_build.resolve()
            require(not a.cache.is_symlink() and not a.local_build.is_symlink() and cache != local and
                    not cache.is_relative_to(local) and not local.is_relative_to(cache), 'cache paths')
            if not cache.exists():
                require(a.action == 'run' and not local.exists(), 'authenticated cache required')
                cache.parent.mkdir(parents=True, exist_ok=True)
                local.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(dir=local.parent) as tmp:
                    staged = Path(tmp)/'bundle'
                    run([*py, sens/'build_analytic7.py', '--research', root, '--commit', a.dependency_commit,
                         '--project', ml, '--build-dir', staged], env=env)
                    run([*py, sens/'make_dependency_manifest.py', '--research', root, '--commit', a.dependency_commit,
                         '--build-dir', staged, '--build-report', staged/'build-report.json',
                         '--out', staged/'dependencies.json'], env=env)
                    (staged/'dependencies.sig').write_bytes(key.sign((staged/'dependencies.json').read_bytes()))
                    validate_bundle(staged, a.dependency_commit, expected, public)
                    with tempfile.TemporaryDirectory(dir=cache.parent) as dest:
                        copy = Path(dest)/'bundle'
                        shutil.copytree(staged, copy)
                        validate_bundle(copy, a.dependency_commit, expected, public)
                        copy.rename(cache)
                    staged.rename(local)
            identity = validate_bundle(cache, a.dependency_commit, expected, public)
            if not local.exists():
                local.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(dir=local.parent) as tmp:
                    staged = Path(tmp)/'bundle'
                    shutil.copytree(cache, staged)
                    require(validate_bundle(staged, a.dependency_commit, expected, public) == identity, 'cache copy')
                    staged.rename(local)
            require(validate_bundle(local, a.dependency_commit, expected, public) == identity, 'local cache')
            lake = json.loads(capture(['lake', 'env', sys.executable, '-c',
                'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'], ml))
            env.update(lake)
            env['LEAN_PATH'] = str(local)+os.pathsep+env.get('LEAN_PATH', '')
            with tempfile.TemporaryDirectory(prefix='floquet-rows-') as tmp:
                view = Path(tmp)/'rows'
                view.mkdir()
                for k, (path, _, _) in sorted(selected.items()):
                    target = view/f'{k:04d}'
                    target.mkdir()
                    for name in (f'Row{k:04d}.lean', 'lean.log', 'receipt.json'):
                        shutil.copyfile(path/name, target/name)
                key_args = ['--key-file', a.key_file] if a.action == 'run' else []
                for kind, folder, script, steps in (
                    ('tube', 'tube-campaign', 'step_campaign.py', 'steps'),
                    ('inflated', 'inflated-campaign', 'inflated_campaign.py', 'inflated'),
                    ('affine', 'affine-campaign', 'affine_campaign.py', 'affine')):
                    end = a.stop//50
                    published = ext/folder/'shards'
                    prior = set()
                    for path in published.iterdir():
                        require(path.is_dir() and not path.is_symlink() and re.fullmatch('[0-9]{2}', path.name) and
                                int(path.name) < 48, 'published shard index')
                        prior.add(int(path.name))
                    historical = {k for k in prior if k < end}
                    groups = {}
                    for k in historical:
                        s = json.loads((published/f'{k:02d}'/'receipt.json').read_text(encoding='utf-8'))
                        groups.setdefault(c.canonical(s['payload']['binding']['toolchain']), set()).add(k)
                    common = [*py, sens/'portable_shards15.py', '--script', ext/folder/script, '--project', root,
                              '--steps', ext/steps, '--rows', view, '--checkpoint', a.checkpoint]
                    for group in groups.values():
                        for first, last in intervals(group):
                            run([*common, '--out', ext/folder, '--first', first, '--end', last, '--historical', 'verify'], env=env)
                    output = work/kind
                    if (output/'shards').exists():
                        existing = {int(x.name) for x in (output/'shards').iterdir()}
                        require(not (existing & prior), 'duplicate published shard')
                    for first, last in intervals(set(range(end))-historical):
                        run([*common, '--out', output, '--first', first, '--end', last, a.action,
                             '--workers', a.workers, *key_args], env=env)
                indices = [json.loads((sens/n).read_text(encoding='utf-8'))['rows']
                           for n in ('split15-index.json', 'split17-index.json', 'split20-index.json')]
                require(len(set().union(*(x.keys() for x in indices))) == sum(map(len, indices)), 'duplicate split snapshot')
                split = {int(k) for table in indices for k in table if int(k) < a.stop}
                legacy_dirs = [ext/n/'rows' for n in ('neutral-olean-samples', 'neutral-verified-sources', 'neutral-compact-samples')]
                legacy = set()
                for folder in legacy_dirs:
                    for path in folder.iterdir():
                        k = int(path.name)
                        require(k not in legacy and k not in split, 'duplicate historical real step')
                        legacy.add(k)
                select_previous_real_roots(a.previous_real_rows, a.stop, split, legacy, by_receipt, view, public, c.canonical)
                common = [*py, sens/'split_campaign15.py', '--project', root, '--templates', sens, '--rows', view,
                    '--out', work/'real', '--checkpoint', a.checkpoint, '--mathlib', ml,
                    '--dependencies', local/'dependencies.json', '--prior-dependencies',
                    ext/'neutral-olean-samples/dependencies-existing-local.json', '--legacy-sources-only',
                    '--workers', a.real_workers, '--batch-size', 8]
                for folder in legacy_dirs:
                    common += ['--legacy-rows', folder]
                for folder in a.previous_real_rows:
                    require(folder.is_dir() and not folder.is_symlink(), 'previous real rows')
                    common += ['--prior-split-rows', folder]
                for dep in a.previous_dependencies:
                    common += ['--prior-dependencies', dep]
                for first, last in intervals(set(range(a.stop))-split):
                    run([*common, '--action', a.action, '--start', first, '--stop', last, *key_args], env=env)
                print('COVERAGE', a.stop, 'real steps', len(split), 'published split steps', flush=True)
    finally:
        ds.close()


if __name__ == '__main__':
    main()
