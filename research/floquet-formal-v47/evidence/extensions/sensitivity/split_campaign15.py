"""Run portable split certificates while preserving earlier signed verdicts."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import uuid
import zlib

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from compact_olean import pack, unpack
from split_source14 import STATEMENT, render, roots
from build_analytic7 import plan

ML = '56a005855ea17e0b0958f73ec801ae140b0a1679'


@contextmanager
def exclusive(folder):
    """An OS-released lock prevents concurrent writers after runtime resets."""
    folder.mkdir(parents=True, exist_ok=True)
    with (folder/'.split-campaign.lock').open('a+b') as f:
        f.seek(0, 2)
        if f.tell() == 0:
            f.write(b'0')
            f.flush()
        f.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            f.seek(0)
            if os.name == 'nt':
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)


def main():
    p = argparse.ArgumentParser()
    for name in ('project', 'templates', 'rows', 'out', 'checkpoint', 'mathlib', 'dependencies'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--legacy-rows', type=Path, action='append', default=[])
    p.add_argument('--prior-split-rows', type=Path, action='append', default=[])
    p.add_argument('--prior-dependencies', type=Path, action='append', default=[])
    p.add_argument('--legacy-sources-only', action='store_true')
    p.add_argument('--key-file', type=Path)
    p.add_argument('--action', choices=('run', 'verify'), required=True)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--batch-size', type=int, default=8)
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('--memory-mib', type=int, default=2400)
    p.add_argument('--available-only', action='store_true')
    p.add_argument('--wait-for-roots', action='store_true')
    a = p.parse_args()
    sys.path.insert(0, str(a.project.resolve()))
    import campaign as c
    c.require(0 <= a.start < a.stop <= 2400 and min(a.workers, a.batch_size, a.timeout, a.memory_mib) > 0 and
              not (a.available_only and a.wait_for_roots), 'options')
    c.require(not a.out.is_symlink() and not (a.out/'rows').is_symlink() and
              not (a.out/'attempts').is_symlink(), 'output symlink')
    lean, tc = c.toolchain(shutil.which('lean'))
    ml = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=a.mathlib, text=True).strip()
    c.require(ml == ML and not subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'],
              cwd=a.mathlib, text=True).strip(), 'mathlib')
    dep = json.loads(a.dependencies.read_text(encoding='utf-8'))
    c.require(dep['lean_git'] == tc['git'] and dep['mathlib_git'] == ml and dep['modules'], 'dependencies')
    prior_deps = {c.digest(a.dependencies)}
    for path in a.prior_dependencies:
        prior = json.loads(path.read_text(encoding='utf-8'))
        c.require(prior['lean_git'] == tc['git'] and prior['mathlib_git'] == ml and prior['modules'], 'prior dependencies')
        prior_deps.add(c.digest(path))
    expected = plan(a.project.resolve(), dep['source_commit'])
    c.require([(v['module'], v['source_sha256']) for v in dep['modules']] ==
              [(n, c.digest(path)) for n, path, _ in expected], 'dependency source plan')
    search = [Path(s) for s in os.environ.get('LEAN_PATH', '').split(os.pathsep) if s]
    seen = set()
    for m in dep['modules']:
        n = m['module']
        c.require(n.isidentifier() and n not in seen, 'dependency name')
        seen.add(n)
        obj = next((d/(n+'.olean') for d in search if (d/(n+'.olean')).is_file()), None)
        c.require(obj is not None and c.digest(obj) == m['olean_sha256'], 'dependency object '+n)
    public_raw = c.un64(json.loads((a.project/'policy.json').read_text(encoding='utf-8'))['public_key'])
    public = Ed25519PublicKey.from_public_bytes(public_raw)
    key = None
    if a.action == 'run':
        c.require(a.key_file is not None, 'signing key required')
        key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
        c.require(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw) == public_raw,
                  'signing key mismatch')
    here = Path(__file__).resolve().parent
    generators = ('split_campaign14.py', 'split_source14.py', 'generate_neutral_row.py', 'generate_closure_row.py',
                  'generate_step_bindings.py', 'checked_neutral_campaign.py', 'compact_olean.py', 'build_analytic7.py')
    files = {n: c.digest(here/n) for n in generators}
    for n in ('CanonicalCenter0000.lean', 'CanonicalStep0000.lean', 'CanonicalNeutralStep0000.lean',
              'AutonomousNeutral.lean', 'CertifiedSteps.lean'):
        files[n] = c.digest(a.templates/n)
    prior_split_files = files.copy()
    files = {**files, 'split_campaign15.py': c.digest(Path(__file__))}
    legacy_files = {n: c.digest(here/n) for n in ('generate_neutral_row.py', 'generate_closure_row.py',
        'generate_step_bindings.py', 'checked_neutral_campaign.py', 'neutral_campaign_olean.py', 'build_analytic7.py')}
    for n in ('CanonicalCenter0000.lean', 'CanonicalStep0000.lean', 'CanonicalNeutralStep0000.lean',
              'AutonomousNeutral.lean', 'CertifiedSteps.lean'):
        legacy_files[n] = c.digest(a.templates/n)
    compact_files = {**legacy_files, **{n: c.digest(here/n) for n in ('compact_olean.py', 'neutral_campaign_compact.py')}}
    statement_hash = c.sha(STATEMENT.encode())
    ds = c.Dataset(a.checkpoint)

    def indices(folder):
        if not folder.exists():
            return set()
        c.require(folder.is_dir() and not folder.is_symlink(), 'row directory')
        found = set()
        for d in folder.iterdir():
            c.require(d.is_dir() and not d.is_symlink() and re.fullmatch('[0-9]{4}', d.name) and
                      int(d.name) < 2400 and all(not x.is_symlink() for x in d.iterdir()), 'invalid row entry')
            found.add(int(d.name))
        return found

    def signed(folder):
        v = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
        c.require(set(v) == {'payload', 'signature'}, 'receipt shape')
        public.verify(c.un64(v['signature']), c.canonical(v['payload']))
        return v['payload']

    def historical_toolchain(value):
        # A signed historical verdict may originate on another operating system.
        c.require(set(value) == {'git', 'version', 'executable_sha256'} and value['git'] == tc['git'] and
                  'version 4.35.0,' in value['version'] and
                  re.fullmatch('[0-9a-f]{64}', value['executable_sha256']), 'historical toolchain')
        return value

    def verdict(log, k):
        return {n: c.axiom_check(log, n) for n in roots(k)}

    def verify_legacy(folder, k, row, root, original):
        v = signed(folder)
        b = v['binding']
        old_tc = historical_toolchain(b['toolchain'])
        c.require(b['dependencies_sha256'] in prior_deps, 'legacy dependency identity')
        compact = b['domain'] == 'floquet-real-step-compact-v1'
        domain = 'floquet-real-step-'+('compact' if compact else 'olean')+'-v1'
        expected = dict(domain=domain, index=k, toolchain=old_tc, mathlib=ml, checkpoint_sha256=c.CHECKPOINT,
            input_row_sha256=root['binding']['input_row_sha256'], root_receipt_sha256=c.digest(row/'receipt.json'),
            source_sha256=c.sha(original.encode()), statement_sha256=statement_hash,
            dependencies_sha256=b['dependencies_sha256'], files_sha256=compact_files if compact else legacy_files)
        source = folder/f'Neutral{k:04d}.lean'
        c.require(b == expected and v['status'] == 'accepted' and v['exit_code'] == 0 and
                  c.digest(source) == b['source_sha256'] and c.digest(folder/'lean.log') == v['log_sha256'] and
                  v['axioms'] == verdict((folder/'lean.log').read_text(encoding='utf-8'), k), 'legacy binding')
        obj = folder/(f'Neutral{k:04d}.olean'+('.zlib' if compact else ''))
        expected_layout = {f'Neutral{k:04d}.lean', 'lean.log', 'receipt.json'}
        if obj.exists():
            expected_layout.add(obj.name)
        c.require({p.name for p in folder.iterdir()} == expected_layout, 'legacy layout')
        if compact:
            c.require(v['storage_codec'] == 'zlib-6', 'legacy codec')
        if obj.exists():
            if compact:
                c.require(c.digest(obj) == v['compressed_sha256'], 'legacy compressed object')
                unpack(obj, v['olean_sha256'], v['uncompressed_bytes'])
            else:
                c.require(c.digest(obj) == v['olean_sha256'], 'legacy object')
        else:
            c.require(a.legacy_sources_only, 'missing legacy object')

    def compile_module(attempt, name, expected_roots):
        log, obj = attempt/(name+'.log'), attempt/(name+'.olean')
        env = os.environ.copy()
        env['LEAN_PATH'] = os.pathsep.join([str(attempt.resolve()), env.get('LEAN_PATH', '')])
        start, peak, status = time.monotonic(), 0, 'error'
        with log.open('wb') as f:
            proc = subprocess.Popen([lean, '-j', '1', '-M', str(a.memory_mib), '-R', str(attempt.resolve()),
                '-o', str(obj.resolve()), str((attempt/(name+'.lean')).resolve())], env=env,
                stdout=f, stderr=subprocess.STDOUT)
            while proc.poll() is None:
                peak = max(peak, c.rss(proc.pid, proc))
                if peak > a.memory_mib*2**20 or time.monotonic()-start > a.timeout:
                    status = 'memory_limit' if peak > a.memory_mib*2**20 else 'timeout'
                    proc.kill()
                    break
                time.sleep(.1)
            code = proc.wait()
        raw = log.read_text(encoding='utf-8', errors='replace')
        ax = {}
        if status == 'error' and code == 0 and 'error:' not in raw and obj.is_file():
            try:
                ax = {n: c.axiom_check(raw, n) for n in expected_roots}
                status = 'accepted'
            except ValueError:
                status = 'axiom_rejected'
        elif status == 'error' and re.search(r'out of memory|allocation failed|memory limit|memory_exception', raw, re.I):
            status = 'memory_limit'
        result = dict(status=status, exit_code=code, seconds=round(time.monotonic()-start, 3),
                      peak_working_set_bytes=peak, log_sha256=c.digest(log), axioms=ax)
        return result

    def split_binding(k, row, root, original_row, source, original, toolchain, dependencies, hashes):
        return dict(domain='floquet-real-step-split-v1', index=k, toolchain=toolchain, mathlib=ml,
            checkpoint_sha256=c.CHECKPOINT, input_row_sha256=root['binding']['input_row_sha256'],
            root_receipt_sha256=c.digest(row/'receipt.json'), row_source_sha256=c.sha(original_row.encode()),
            source_sha256=c.sha(source.encode()), original_source_sha256=c.sha(original.encode()),
            statement_sha256=statement_hash, dependencies_sha256=dependencies, files_sha256=hashes)

    def verify_split(folder, k, binding, sources_only=False):
        names = (f'Row{k:04d}', f'NeutralSplit{k:04d}')
        v = signed(folder)
        expected_files = {'receipt.json'} | {n+s for n in names for s in ('.lean', '.log')}
        objects = {n+'.olean.zlib' for n in names}
        layout = {p.name for p in folder.iterdir()}
        has_objects = objects <= layout
        c.require((layout == expected_files | objects if has_objects else sources_only and layout == expected_files) and
                  v['binding'] == binding and v['status'] == 'accepted' and set(v['modules']) == set(names), 'split receipt')
        for n, expected_roots in zip(names, (roots(k)[:1], roots(k)), strict=True):
            m = v['modules'][n]
            c.require(m['status'] == 'accepted' and m['exit_code'] == 0 and
                      c.digest(folder/(n+'.lean')) == (binding['row_source_sha256'] if n == names[0] else binding['source_sha256']) and
                      c.digest(folder/(n+'.log')) == m['log_sha256'] and
                      re.fullmatch('[0-9a-f]{64}', m['olean_sha256']) and
                      re.fullmatch('[0-9a-f]{64}', m['compressed_sha256']) and
                      0 < m['uncompressed_bytes'] <= 128*2**20 and
                      m['axioms'] == {r: c.axiom_check((folder/(n+'.log')).read_text(encoding='utf-8'), r)
                                      for r in expected_roots}, 'split module binding')
            if has_objects:
                obj = folder/(n+'.olean.zlib')
                c.require(c.digest(obj) == m['compressed_sha256'], 'split object hash')
                unpack(obj, m['olean_sha256'], m['uncompressed_bytes'])

    def process(k, legacy, prior_split, dest):
        row = a.rows/f'{k:04d}'
        row_tc = historical_toolchain(signed(row)['binding']['toolchain'])
        root = c.verify_record(row, ds, k, row_tc, public)
        original_row = (row/f'Row{k:04d}.lean').read_text(encoding='utf-8')
        c.require(c.sha(original_row.encode()) == root['binding']['source_sha256'], 'row encoding')
        source, original = render(k, original_row, a.templates)
        c.require(not c.FORBIDDEN.search(source), 'forbidden source')
        if legacy is not None:
            verify_legacy(legacy, k, row, root, original)
            return 'legacy_verified'
        if prior_split is not None:
            prior = signed(prior_split)['binding']
            old_tc = historical_toolchain(prior['toolchain'])
            c.require(prior['dependencies_sha256'] in prior_deps, 'prior split dependencies')
            binding = split_binding(k, row, root, original_row, source, original, old_tc,
                                    prior['dependencies_sha256'], prior_split_files)
            verify_split(prior_split, k, binding, a.legacy_sources_only)
            return 'prior_split_verified'
        binding = split_binding(k, row, root, original_row, source, original, tc, c.digest(a.dependencies), files)
        names = (f'Row{k:04d}', f'NeutralSplit{k:04d}')
        if dest.exists():
            verify_split(dest, k, binding)
            return 'split_verified'
        c.require(a.action == 'run', f'missing step {k}')
        c.require(shutil.disk_usage(a.out).free > 1024*2**20, 'disk reserve')
        attempt = a.out/'attempts'/f'{k:04d}'/str(uuid.uuid4())
        attempt.mkdir(parents=True)
        c.atomic(attempt/(names[0]+'.lean'), original_row.encode())
        c.atomic(attempt/(names[1]+'.lean'), source.encode())
        modules = {}
        for n, expected_roots in zip(names, (roots(k)[:1], roots(k)), strict=True):
            modules[n] = compile_module(attempt, n, expected_roots)
            if modules[n]['status'] != 'accepted':
                break
        # Keep the row object available until the split module has imported it.
        for n, m in modules.items():
            if m['status'] != 'accepted':
                continue
            obj, packed = attempt/(n+'.olean'), attempt/(n+'.olean.zlib')
            try:
                h, size = pack(obj, packed)
                m.update(olean_sha256=h, uncompressed_bytes=size, compressed_sha256=c.digest(packed))
                obj.unlink()
            except (OSError, ValueError, zlib.error):
                m['status'] = 'storage_error'
        failure = next((m['status'] for m in modules.values() if m['status'] != 'accepted'), None)
        status = failure or ('accepted' if len(modules) == 2 else 'error')
        payload = dict(binding=binding, status=status, modules=modules, limits=dict(seconds=a.timeout, memory_mib=a.memory_mib))
        receipt = c.canonical(c.sign(payload, key))+b'\n'
        if status == 'accepted':
            dest.parent.mkdir(parents=True, exist_ok=True)
            c.atomic(attempt/'receipt.json', receipt)
            os.replace(attempt, dest)
        else:
            c.atomic(attempt/'failure.json', receipt)
            raise RuntimeError(f'step {k} failed with {status}; attempt retained')
        print('ACCEPTED', k, [(n, m['seconds'], m['peak_working_set_bytes']) for n, m in modules.items()], flush=True)
        return 'split_accepted'

    try:
        with exclusive(a.out):
            legacy = {}
            for folder in a.legacy_rows:
                for k in indices(folder):
                    c.require(k not in legacy, 'duplicate legacy index')
                    legacy[k] = folder/f'{k:04d}'
            prior_split = {}
            for folder in a.prior_split_rows:
                for k in indices(folder):
                    c.require(k not in legacy and k not in prior_split, 'duplicate prior split index')
                    prior_split[k] = folder/f'{k:04d}'
            existing = indices(a.out/'rows')
            c.require(not (existing & (legacy.keys() | prior_split.keys())), 'duplicate split and legacy index')
            counts = {}
            with ThreadPoolExecutor(max_workers=a.workers) as pool:
                first = a.start
                while first < a.stop:
                    batch = []
                    while first < a.stop and len(batch) < a.batch_size:
                        if not (a.rows/f'{first:04d}'/'receipt.json').is_file():
                            if batch or a.available_only:
                                break
                            c.require(a.wait_for_roots, f'missing integer root {first}')
                            time.sleep(30)
                            continue
                        batch.append(first)
                        first += 1
                    if not batch:
                        break
                    results = list(pool.map(lambda k: process(k, legacy.get(k), prior_split.get(k),
                                                              a.out/'rows'/f'{k:04d}'), batch))
                    for result in results:
                        counts[result] = counts.get(result, 0)+1
                    print('BATCH', batch[0], len(batch), flush=True)
            if not a.available_only:
                c.require(sum(counts.values()) == a.stop-a.start, 'incomplete coverage')
            print('COVERAGE', a.start, a.start+sum(counts.values()), counts, flush=True)
    finally:
        ds.close()


if __name__ == '__main__':
    main()
