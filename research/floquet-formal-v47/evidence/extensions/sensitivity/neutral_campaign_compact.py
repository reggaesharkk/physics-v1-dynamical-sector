"""Resumable real-step kernel checks with losslessly compressed Lean objects."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid
import zlib

from generate_neutral_row import render
from build_analytic7 import plan
from checked_neutral_campaign import check_rows
from compact_olean import MAX_BYTES, materialize, pack, unpack
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


def main():
    p = argparse.ArgumentParser()
    for name in ('project', 'templates', 'rows', 'out', 'checkpoint', 'mathlib', 'dependencies'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--key-file', type=Path)
    p.add_argument('--materialize-dir', type=Path)
    p.add_argument('--min-free-mib', type=int, default=1024)
    p.add_argument('--action', choices=('run', 'verify', 'materialize'), required=True)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--workers', type=int, default=2)
    p.add_argument('--batch-size', type=int, default=8)
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('--memory-mib', type=int, default=2400)
    a = p.parse_args()
    if a.out.is_symlink() or (a.out/'attempts').is_symlink():
        raise ValueError('symlinked output')
    check_rows(a.rows)
    check_rows(a.out/'rows')
    sys.path.insert(0, str(a.project.resolve()))
    import campaign as c
    c.require(0 <= a.start < a.stop <= 2400 and min(a.workers, a.batch_size, a.timeout, a.memory_mib) > 0,
              'invalid options')
    c.require(a.min_free_mib >= 0 and (a.action != 'materialize' or a.materialize_dir is not None),
              'storage options')
    if a.action == 'materialize':
        c.require(not a.materialize_dir.is_symlink(), 'symlinked materialization directory')
    lean, tc = c.toolchain(shutil.which('lean'))
    ml = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=a.mathlib, text=True).strip()
    c.require(ml == '56a005855ea17e0b0958f73ec801ae140b0a1679', 'mathlib commit')
    c.require(not subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'],
              cwd=a.mathlib, text=True).strip(), 'modified mathlib')
    dep = json.loads(a.dependencies.read_text(encoding='utf-8'))
    c.require(dep['lean_git'] == tc['git'] and dep['mathlib_git'] == ml and dep['modules'],
              'dependency manifest identity')
    expected = plan(a.project.resolve(), dep['source_commit'])
    c.require([(v['module'], v['source_sha256']) for v in dep['modules']] ==
              [(n, c.digest(path)) for n, path, _ in expected], 'dependency source plan')
    search = [Path(p) for p in os.environ.get('LEAN_PATH', '').split(os.pathsep) if p]
    seen = set()
    for module in dep['modules']:
        name = module['module']
        c.require(name.isidentifier() and name not in seen, 'duplicate or invalid module')
        seen.add(name)
        obj = next((p/(name+'.olean') for p in search if (p/(name+'.olean')).is_file()), None)
        c.require(obj is not None and c.digest(obj) == module['olean_sha256'], 'dependency object '+name)
    policy = json.loads((a.project/'policy.json').read_text(encoding='utf-8'))
    pub = Ed25519PublicKey.from_public_bytes(c.un64(policy['public_key']))
    key = None
    if a.action == 'run':
        c.require(a.key_file is not None, 'private signing key required for new checks')
        key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
        c.require(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
                  == c.un64(policy['public_key']), 'wrong signing key')
    names = ('generate_neutral_row.py', 'generate_closure_row.py', 'generate_step_bindings.py',
             'checked_neutral_campaign.py')
    files = {n: c.digest(Path(__file__).parent/n) for n in names}
    files['neutral_campaign_olean.py'] = c.digest(Path(__file__).with_name('neutral_campaign_olean.py'))
    files['neutral_campaign_compact.py'] = c.digest(Path(__file__))
    files['compact_olean.py'] = c.digest(Path(__file__).with_name('compact_olean.py'))
    import build_analytic7
    files['build_analytic7.py'] = c.digest(Path(build_analytic7.__file__))
    for n in ('CanonicalCenter0000.lean', 'CanonicalStep0000.lean', 'CanonicalNeutralStep0000.lean',
              'AutonomousNeutral.lean', 'CertifiedSteps.lean'):
        files[n] = c.digest(a.templates/n)
    statement = 'def certified_step : StepCertificate X center expectedEnd expectedU nominalTime'
    ds = c.Dataset(a.checkpoint)
    a.out.mkdir(parents=True, exist_ok=True)

    def process(k):
        row = a.rows/f'{k:04d}'
        root = c.verify_record(row, ds, k, tc, pub)
        source = render(k, (row/f'Row{k:04d}.lean').read_text(encoding='utf-8'), a.templates)
        c.require(not c.FORBIDDEN.search(source) and source.count(statement) == 1, 'invalid statement')
        binding = dict(domain='floquet-real-step-compact-v1', index=k, toolchain=tc, mathlib=ml,
            checkpoint_sha256=c.CHECKPOINT, input_row_sha256=root['binding']['input_row_sha256'],
            root_receipt_sha256=c.digest(row/'receipt.json'), source_sha256=c.sha(source.encode()),
            statement_sha256=c.sha(statement.encode()), dependencies_sha256=c.digest(a.dependencies),
            files_sha256=files)
        dest = a.out/'rows'/f'{k:04d}'
        name = f'Neutral{k:04d}.lean'
        roots = [f'FloquetV45.Row{k:04d}.pilot_{k}_pass', f'FloquetStepRows.checked_{k:04d}',
                 f'FloquetInflatedRows.checked_{k:04d}']
        roots += [f'FloquetBound.Row{k:04d}.{n}' for n in
                  ('variation', 'flow_variation', 'canonical_center_certificate',
                   'canonical_neutral_flow_step_certificate', 'certified_step')]
        def axioms(log):
            return {n: c.axiom_check(log, n) for n in roots}
        if dest.exists():
            obj = f'Neutral{k:04d}.olean.zlib'
            c.require(not dest.is_symlink() and all(not p.is_symlink() for p in dest.iterdir()) and
                      {p.name for p in dest.iterdir()} == {name, obj, 'lean.log', 'receipt.json'},
                      'invalid receipt layout')
            receipt = json.loads((dest/'receipt.json').read_text(encoding='utf-8'))
            pub.verify(c.un64(receipt['signature']), c.canonical(receipt['payload']))
            v = receipt['payload']
            c.require(v['binding'] == binding and v['status'] == 'accepted' and v['exit_code'] == 0 and
                c.digest(dest/name) == binding['source_sha256'] and c.digest(dest/'lean.log') == v['log_sha256'] and
                v['storage_codec'] == 'zlib-6' and c.digest(dest/obj) == v['compressed_sha256'] and
                v['axioms'] == axioms((dest/'lean.log').read_text(encoding='utf-8')), 'invalid resume receipt')
            if a.action == 'materialize':
                materialize(dest/obj, a.materialize_dir/f'Neutral{k:04d}.olean',
                            v['olean_sha256'], v['uncompressed_bytes'])
            else:
                unpack(dest/obj, v['olean_sha256'], v['uncompressed_bytes'])
            return 'verified'
        c.require(a.action == 'run', f'missing row {k}')
        c.require(shutil.disk_usage(a.out).free >= a.min_free_mib * 2**20, 'insufficient output disk space')
        attempt = a.out/'attempts'/f'{k:04d}'/str(uuid.uuid4())
        attempt.mkdir(parents=True)
        c.atomic(attempt/name, source.encode())
        log = attempt/'lean.log'
        start, peak, status = time.monotonic(), 0, 'error'
        with log.open('wb') as f:
            proc = subprocess.Popen([lean, '-j', '1', '-M', str(a.memory_mib), '-R', str(attempt.resolve()),
                                     '-o', str((attempt/f'Neutral{k:04d}.olean').resolve()),
                                     str((attempt/name).resolve())], stdout=f, stderr=subprocess.STDOUT)
            while proc.poll() is None:
                peak = max(peak, c.rss(proc.pid, proc))
                if peak > a.memory_mib*2**20 or time.monotonic()-start > a.timeout:
                    status = 'memory_limit' if peak > a.memory_mib*2**20 else 'timeout'
                    proc.kill()
                    break
                time.sleep(.1)
            code = proc.wait()
        raw = log.read_text(encoding='utf-8', errors='replace')
        verdict = {}
        obj = attempt/f'Neutral{k:04d}.olean'
        if status == 'error' and code == 0 and 'error:' not in raw and obj.is_file():
            try:
                verdict = axioms(raw)
                status = 'accepted'
            except ValueError:
                status = 'axiom_rejected'
        elif status == 'error' and any(t in raw.lower() for t in ('out of memory', 'allocation failed',
                'memory limit', 'excessive memory consumption', 'memory_exception')):
            status = 'memory_limit'
        object_sha, object_size, compressed_sha = None, None, None
        if status == 'accepted':
            try:
                packed = attempt/(obj.name+'.zlib')
                object_sha, object_size = pack(obj, packed)
                compressed_sha = c.digest(packed)
                obj.unlink()  # This attempt owns the newly built, verified object.
            except (OSError, ValueError, zlib.error):
                status = 'storage_error'
        payload = dict(binding=binding, status=status, exit_code=code, axioms=verdict,
            olean_sha256=object_sha, uncompressed_bytes=object_size, compressed_sha256=compressed_sha,
            storage_codec='zlib-6',
            seconds=round(time.monotonic()-start, 3), peak_working_set_bytes=peak, log_sha256=c.digest(log),
            limits=dict(seconds=a.timeout, memory_mib=a.memory_mib))
        receipt = c.canonical(c.sign(payload, key))+b'\n'
        if status == 'accepted':
            dest.parent.mkdir(parents=True, exist_ok=True)
            c.atomic(attempt/'receipt.json', receipt)
            os.replace(attempt, dest)
        else:
            c.atomic(attempt/'failure.json', receipt)
        print(k, status, code, payload['seconds'], peak, flush=True)
        if status != 'accepted':
            raise RuntimeError(f'row {k} failed, retained in attempts')
        return status

    try:
        with ThreadPoolExecutor(max_workers=a.workers) as pool:
            for first in range(a.start, a.stop, a.batch_size):
                results = list(pool.map(process, range(first, min(first+a.batch_size, a.stop))))
                print('BATCH', first, len(results), flush=True)
    finally:
        ds.close()


if __name__ == '__main__':
    main()
