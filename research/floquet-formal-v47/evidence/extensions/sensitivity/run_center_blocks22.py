"""Build and verify signed, resumable center blocks from pinned affine shards."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import uuid

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from generate_center_block22 import canonical, render, require, sha

ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}
LEAN = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB = '56a005855ea17e0b0958f73ec801ae140b0a1679'

def digest(path):
    return sha(path.read_bytes())

def capture(args, cwd):
    return subprocess.check_output(args, cwd=cwd, text=True, encoding='utf-8').strip()

def available_memory():
    if os.name == 'nt':
        from ctypes import wintypes
        class MemoryStatus(ctypes.Structure):
            _fields_ = [('length', wintypes.DWORD), ('load', wintypes.DWORD)] + [
                (n, ctypes.c_ulonglong) for n in ('total', 'available', 'page_total', 'page_available',
                                                  'virtual_total', 'virtual_available', 'extended')]
        m = MemoryStatus()
        m.length = ctypes.sizeof(m)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            raise OSError('memory status')
        return m.available
    for line in Path('/proc/meminfo').read_text().splitlines():
        if line.startswith('MemAvailable:'):
            return int(line.split()[1])*1024
    raise OSError('memory status')

def roots(log, count):
    require('sorryAx' not in log and 'error:' not in log, 'kernel error')
    result = {}
    for name, raw in re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", log, re.M):
        require(name not in result, 'duplicate root')
        values = sorted(v.strip() for v in raw.split(',') if v.strip())
        require(set(values) <= ALLOWED, 'unapproved axioms')
        result[name] = values
    for name in re.findall(r"^'([^']+)' does not depend on any axioms$", log, re.M):
        require(name not in result, 'duplicate root')
        result[name] = []
    require(len(result) == count, 'missing root verdict')
    return result

def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'out'):
        p.add_argument('--'+n, type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--base-objects', type=Path, action='append', default=[])
    p.add_argument('--key-file', type=Path)
    p.add_argument('--local-signer', action='store_true',
                   help='Use a separate local key for independent replay receipts')
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=48)
    p.add_argument('--verify-only', action='store_true')
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('--memory-mib', type=int, default=2400)
    a = p.parse_args()
    require(re.fullmatch('[0-9a-f]{40}', a.commit) and 0 <= a.start < a.stop <= 48 and
            min(a.timeout, a.memory_mib) > 0, 'options')
    root, ml, out = a.research.resolve(), a.mathlib.resolve(), a.out.resolve()
    require(not a.out.is_symlink() and not out.is_relative_to(root), 'private output path')
    require(capture(['git', 'rev-parse', 'HEAD'], root) == a.commit and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], root), 'research checkout')
    require(capture(['git', 'rev-parse', 'HEAD'], ml) == MATHLIB and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], ml), 'mathlib checkout')
    sens = root/'evidence/extensions/sensitivity'
    sys.path[:0] = [str(root), str(sens)]
    import campaign as c
    import build_analytic7 as planner
    from compact_olean import pack, unpack
    from split_campaign15 import exclusive
    lean, tc = c.toolchain(shutil.which('lean'))
    require(tc['git'] == LEAN, 'Lean toolchain')
    policy_public = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    public = policy_public
    if a.local_signer:
        require(not a.key_file or not a.key_file.resolve().is_relative_to(root), 'private key location')
        if a.verify_only:
            public = Ed25519PublicKey.from_public_bytes(c.un64((out/'local-public-key.json').read_text().strip()))
        else:
            require(a.key_file and not a.key_file.resolve().is_relative_to(out), 'separate local key file')
            if not a.key_file.exists():
                private = Ed25519PrivateKey.generate().private_bytes(serialization.Encoding.Raw,
                    serialization.PrivateFormat.Raw, serialization.NoEncryption())
                fd = os.open(a.key_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with os.fdopen(fd, 'wb') as f:
                    f.write(private)
            local_key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
            public = local_key.public_key()
            out.mkdir(parents=True, exist_ok=True)
            public_file = out/'local-public-key.json'
            encoded = c.b64(public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw))+'\n'
            if public_file.exists():
                require(public_file.read_text(encoding='utf-8') == encoded, 'local signer changed')
            else:
                with public_file.open('x', encoding='utf-8', newline='\n') as f:
                    f.write(encoded)
    key = None
    if not a.verify_only:
        require(a.key_file is not None, 'signing key required')
        key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
        require(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw) ==
                public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw), 'signing key')
    planner.TARGETS = ('PointCenters',)
    ordered = planner.plan(root, a.commit, False)
    manifest = json.loads((root/'evidence/extensions/neutral-olean-samples/dependencies-existing-local.json')
                          .read_text(encoding='utf-8'))
    require(manifest['lean_git'] == LEAN and manifest['mathlib_git'] == MATHLIB, 'base manifest')
    base = {m['module']:m for m in manifest['modules']}
    require(len(base) == len(manifest['modules']), 'duplicate base module')
    env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
    env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=ml, env=env, text=True, encoding='utf-8')))
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    require(digest(Path(__file__)) == digest(sens/'run_center_blocks22.py') and
            digest(Path(__file__).with_name('generate_center_block22.py')) == digest(sens/'generate_center_block22.py'),
            'pinned runner or generator')
    identity = dict(lean=tc, mathlib=MATHLIB, limits=dict(seconds=a.timeout, memory_mib=a.memory_mib),
        signer='local' if a.local_signer else 'policy',
        signer_public_sha256=sha(public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)),
        support_sha256={name:digest(path) for name,path in {
            'campaign.py':root/'campaign.py', 'build_analytic7.py':sens/'build_analytic7.py',
            'compact_olean.py':sens/'compact_olean.py', 'split_campaign15.py':sens/'split_campaign15.py'}.items()},
        runner_sha256=digest(Path(__file__)),
        generator_sha256=digest(sens/'generate_center_block22.py'), base_manifest_sha256=
        digest(root/'evidence/extensions/neutral-olean-samples/dependencies-existing-local.json'),
        plan_sha256=sha(canonical([(n, digest(src)) for n,src,_ in ordered])))
    out.mkdir(parents=True, exist_ok=True)

    def signed(path):
        doc = json.loads(path.read_text(encoding='utf-8'))
        require(set(doc) == {'payload', 'signature'}, 'receipt shape')
        public.verify(c.un64(doc['signature']), c.canonical(doc['payload']))
        origin = doc['payload']['origin_commit']
        require(re.fullmatch('[0-9a-f]{40}', origin) and subprocess.run(
            ['git', 'merge-base', '--is-ancestor', origin, a.commit], cwd=root).returncode == 0, 'receipt origin')
        return doc['payload']

    def compile_into(folder, name, source, count, search):
        folder.mkdir(parents=True)
        (folder/(name+'.lean')).write_bytes(source)
        local = env.copy()
        local['LEAN_PATH'] = os.pathsep.join([str(x) for x in search]+[env.get('LEAN_PATH', '')])
        start, peak, status = time.monotonic(), 0, 'error'
        reserve = (a.memory_mib+384)*2**20
        while available_memory() < reserve:
            if time.monotonic()-start > a.timeout:
                (folder/'lean.log').write_text('Insufficient available memory before launch.\n', encoding='utf-8')
                return dict(status='memory_pressure', exit_code=None, seconds=round(time.monotonic()-start, 3),
                    peak_working_set_bytes=0, log_sha256=digest(folder/'lean.log'), source_sha256=sha(source))
            time.sleep(5)
        with (folder/'lean.log').open('wb') as log:
            proc = subprocess.Popen([lean, '-j', '1', '-M', str(a.memory_mib), '-R', str(folder), '-o',
                str(folder/(name+'.olean')), str(folder/(name+'.lean'))], cwd=ml, env=local,
                stdout=log, stderr=subprocess.STDOUT)
            while proc.poll() is None:
                peak = max(peak, c.rss(proc.pid, proc))
                if peak > a.memory_mib*2**20 or time.monotonic()-start > a.timeout or available_memory() < 384*2**20:
                    status = ('memory_limit' if peak > a.memory_mib*2**20 else
                              'memory_pressure' if available_memory() < 384*2**20 else 'timeout')
                    proc.kill()
                    break
                time.sleep(.1)
            code = proc.wait()
        log = (folder/'lean.log').read_text(encoding='utf-8', errors='replace')
        if code == 0 and status == 'error':
            status = 'accepted'
        elif re.search(r'out of memory|allocation failed|memory limit', log, re.I):
            status = 'memory_limit'
        result = dict(status=status, exit_code=code, seconds=round(time.monotonic()-start, 3),
            peak_working_set_bytes=peak, log_sha256=digest(folder/'lean.log'), source_sha256=sha(source))
        if status == 'accepted':
            try:
                result['roots'] = roots(log.replace('\r\n', '\n'), count)
                result['olean_sha256'] = digest(folder/(name+'.olean'))
            except (ValueError, OSError):
                result['status'] = 'axiom_rejected'
        return result

    def save(folder, binding, result):
        require(key is not None, 'signing key required')
        payload = dict(origin_commit=a.commit, binding=binding, result=result)
        (folder/'receipt.json').write_bytes(c.canonical(c.sign(payload, key))+b'\n')

    with exclusive(out):
        base_cache = out/'base-objects'
        use_base = bool(a.base_objects) or base_cache.is_dir()
        if use_base:
            if not base_cache.exists():
                require(not a.verify_only, 'missing base cache')
                base_cache.mkdir()
            expected = {name+'.olean' for name,_,_ in ordered if name in base}
            require(not base_cache.is_symlink() and all(p.is_file() and not p.is_symlink() and p.name in expected
                    for p in base_cache.iterdir()), 'unexpected base cache files')
        deps, search, built = out/'dependencies', [base_cache] if use_base else [], []
        deps.mkdir(exist_ok=True)
        for name, source, _ in ordered:
            src = source.read_bytes()
            if name in base and use_base:
                cached = base_cache/(name+'.olean')
                require(sha(src) == base[name]['source_sha256'], 'base source '+name)
                if not cached.exists():
                    matches = [d.resolve()/(name+'.olean') for d in a.base_objects if (d/(name+'.olean')).is_file()]
                    require(not a.verify_only and matches and digest(matches[0]) == base[name]['olean_sha256'],
                            'base input '+name)
                    shutil.copyfile(matches[0], cached)
                require(digest(cached) == base[name]['olean_sha256'], 'base object '+name)
                built.append((name, base[name]['olean_sha256']))
                continue
            folder = deps/name
            binding = dict(identity=identity, module=name, source_sha256=sha(src),
                           prior_objects_sha256=sha(canonical(built)))
            if folder.exists():
                receipt = signed(folder/'receipt.json')
                r = receipt['result']
                require(receipt['binding'] == binding and r['status'] == 'accepted' and r['exit_code'] == 0 and
                    digest(folder/(name+'.lean')) == sha(src) and digest(folder/'lean.log') == r['log_sha256'] and
                    digest(folder/(name+'.olean')) == r['olean_sha256'] and
                    roots((folder/'lean.log').read_text(encoding='utf-8'), src.count(b'#print axioms ')) == r['roots'],
                    'dependency receipt '+name)
            else:
                require(not a.verify_only, 'missing dependency '+name)
                attempt = out/('attempt-'+str(uuid.uuid4()))
                r = compile_into(attempt, name, src, src.count(b'#print axioms '), search)
                save(attempt, binding, r)
                require(r['status'] == 'accepted', 'dependency failed '+name)
                attempt.rename(folder)
                print('ACCEPTED_DEPENDENCY', name, r['seconds'], flush=True)
            search.insert(0, folder)
            built.append((name, r['olean_sha256']))
        for shard in range(a.start, a.stop):
            source_folder = root/'evidence/extensions/affine-campaign/shards'/f'{shard:02d}'
            srcname = f'Affine{shard*50:04d}.lean'
            signed_input = json.loads((source_folder/'receipt.json').read_text(encoding='utf-8'))
            require(set(signed_input) == {'payload', 'signature'}, 'affine receipt shape')
            policy_public.verify(c.un64(signed_input['signature']), c.canonical(signed_input['payload']))
            shard_receipt = signed_input['payload']
            sb = shard_receipt['binding']
            raw = (source_folder/srcname).read_bytes()
            require(shard_receipt['status'] == 'accepted' and shard_receipt['exit_code'] == 0 and
                    sb['shard'] == shard and sb['source_sha256'] == sha(raw) and
                    shard_receipt['log_sha256'] == digest(source_folder/'lean.log') and
                    sb['indices'] == [f'{k:04d}' for k in range(shard*50, shard*50+50)], 'affine shard')
            src = render(shard, raw.decode('utf-8').replace('\r\n', '\n')).encode()
            name = f'CenterBlock{shard*50:04d}'
            binding = dict(identity=identity, shard=shard, input_receipt_sha256=digest(source_folder/'receipt.json'),
                input_source_sha256=sha(raw), input_statements_sha256=sb['statements_sha256'],
                input_intervals_sha256=sb['inputs_sha256'], source_sha256=sha(src),
                dependency_objects_sha256=sha(canonical(built)))
            folder = out/'blocks'/f'{shard:02d}'
            if folder.exists():
                receipt = signed(folder/'receipt.json')
                r = receipt['result']
                require(receipt['binding'] == binding and r['status'] == 'accepted' and r['exit_code'] == 0 and
                    digest(folder/(name+'.lean')) == sha(src) and digest(folder/'lean.log') == r['log_sha256'] and
                    digest(folder/(name+'.olean.zlib')) == r['compressed_sha256'], 'block receipt')
                unpack(folder/(name+'.olean.zlib'), r['olean_sha256'], r['uncompressed_bytes'])
                require(roots((folder/'lean.log').read_text(encoding='utf-8'), src.count(b'#print axioms ')) == r['roots'],
                        'block roots')
                print('VERIFIED_BLOCK', shard, flush=True)
                continue
            require(not a.verify_only, 'missing block '+str(shard))
            attempt = out/('attempt-'+str(uuid.uuid4()))
            r = compile_into(attempt, name, src, src.count(b'#print axioms '), search)
            if r['status'] == 'accepted':
                obj = attempt/(name+'.olean')
                r['olean_sha256'], r['uncompressed_bytes'] = pack(obj, attempt/(name+'.olean.zlib'))
                r['compressed_sha256'] = digest(attempt/(name+'.olean.zlib'))
                obj.unlink()
            save(attempt, binding, r)
            require(r['status'] == 'accepted', 'block failed '+str(shard))
            folder.parent.mkdir(exist_ok=True)
            attempt.rename(folder)
            print('ACCEPTED_BLOCK', shard, r['seconds'], r['peak_working_set_bytes'], flush=True)

if __name__ == '__main__':
    main()
