"""Bind signed real-flow steps to affine frames in resumable five-row batches."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from generate_center_block22 import canonical, require, sha
from generate_real_batch27 import render
from run_center_blocks22 import ALLOWED, LEAN, MATHLIB, available_memory, digest, roots

def capture(args, cwd):
    return subprocess.check_output(args, cwd=cwd, text=True, encoding='utf-8').strip()

def main():
    p = argparse.ArgumentParser()
    for name in ('research', 'mathlib', 'center-build', 'out'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--real-roots', type=Path, action='append', required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--key-file', type=Path)
    p.add_argument('--local-signer', action='store_true')
    p.add_argument('--rebuild-inputs', action='store_true',
                   help='Recheck signed source-only real inputs with the local Lean toolchain')
    p.add_argument('--verify-only', action='store_true')
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('--memory-mib', type=int, default=2400)
    a = p.parse_args()
    require(0 <= a.start < a.stop <= 2400 and a.start % 5 == a.stop % 5 == 0 and
            min(a.timeout, a.memory_mib) > 0, 'options')
    root, ml, center, out = (x.resolve() for x in (a.research, a.mathlib, a.center_build, a.out))
    require(not a.out.is_symlink() and not out.is_relative_to(root) and
            not out.is_relative_to(center) and not center.is_relative_to(out), 'output path')
    require(capture(['git', 'rev-parse', 'HEAD'], root) == a.commit and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], root) and
            capture(['git', 'rev-parse', 'HEAD'], ml) == MATHLIB and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], ml), 'pinned checkouts')
    sens = root/'evidence/extensions/sensitivity'
    sys.path[:0] = [str(root), str(sens)]
    import campaign as c
    import build_analytic7 as planner
    from compact_olean import materialize, pack, unpack
    from generate_neutral_row import render as legacy_render
    from split_source14 import render as split_render, roots as step_roots
    from split_campaign15 import exclusive
    from shared import statement

    require(digest(Path(__file__)) == digest(sens/'run_real_batches27.py') and
            digest(Path(__file__).with_name('generate_real_batch27.py')) == digest(sens/'generate_real_batch27.py'),
            'pinned runner')
    lean, tc = c.toolchain(shutil.which('lean'))
    require(tc['git'] == LEAN, 'Lean toolchain')
    policy = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    public, key = policy, None
    if a.local_signer:
        if a.verify_only:
            public = Ed25519PublicKey.from_public_bytes(c.un64((out/'local-public-key.json').read_text().strip()))
        else:
            require(a.key_file and not a.key_file.resolve().is_relative_to(root) and
                    not a.key_file.resolve().is_relative_to(out), 'local key path')
            if not a.key_file.exists():
                raw = Ed25519PrivateKey.generate().private_bytes(serialization.Encoding.Raw,
                    serialization.PrivateFormat.Raw, serialization.NoEncryption())
                fd = os.open(a.key_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with os.fdopen(fd, 'wb') as f:
                    f.write(raw)
            key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
            public = key.public_key()
            out.mkdir(parents=True, exist_ok=True)
            pubfile = out/'local-public-key.json'
            encoded = c.b64(public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw))+'\n'
            if pubfile.exists():
                require(pubfile.read_text(encoding='utf-8') == encoded, 'local key changed')
            else:
                with pubfile.open('x', encoding='utf-8', newline='\n') as f:
                    f.write(encoded)
    if not a.verify_only and key is None:
        require(a.key_file is not None and not a.key_file.resolve().is_relative_to(root), 'signing key path')
        key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
        require(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw) ==
                public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw), 'signing key')

    # Authenticate all center objects and their dependency chain before importing them.
    cmd = [sys.executable, '-B', str(sens/'run_center_blocks22.py'), '--research', str(root), '--commit', a.commit,
           '--mathlib', str(ml), '--out', str(center), '--start', str(a.start//50),
           '--stop', str((a.stop-1)//50+1), '--verify-only']
    if (center/'local-public-key.json').exists():
        cmd.append('--local-signer')
    subprocess.run(cmd, check=True)
    base = center/'base-objects'
    dep = center/'dependencies'
    search = ([base] if base.is_dir() else [])+[x for x in dep.iterdir() if x.is_dir()]
    center_objects = {p.stem:p for d in search for p in d.glob('*.olean')}
    require(center_objects, 'center dependencies')
    planner.TARGETS = ('CanonicalWallFlow', 'WallVariationExistence', 'WallTubeExistence',
                       'StepBinding', 'InflatedInteger')
    ordered = planner.plan(root, a.commit)
    env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
    env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=ml, env=env, text=True, encoding='utf-8')))
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    identity = dict(lean=tc, mathlib=MATHLIB, limits=dict(seconds=a.timeout, memory_mib=a.memory_mib),
        rebuild_inputs=a.rebuild_inputs, signer='local' if a.local_signer else 'policy', signer_public_sha256=sha(public.public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw)),
        runner_sha256=digest(Path(__file__)), generator_sha256=digest(sens/'generate_real_batch27.py'),
        planner_sha256=digest(sens/'build_analytic7.py'),
        helpers_sha256={n:digest(path) for n,path in {
            **{n:sens/n for n in ('run_center_blocks22.py', 'generate_center_block22.py', 'split_campaign15.py',
                'split_source14.py', 'generate_neutral_row.py', 'generate_closure_row.py',
                'generate_step_bindings.py', 'compact_olean.py')},
            'campaign.py':root/'campaign.py', 'shared.py':root/'shared.py'}.items()},
        support_plan_sha256=sha(canonical([(n, digest(src)) for n,src,_ in ordered])))

    def read_signed(path, verifier):
        require(path.is_file() and not path.is_symlink(), 'receipt path')
        doc = json.loads(path.read_text(encoding='utf-8'))
        require(set(doc) == {'payload', 'signature'}, 'receipt shape')
        verifier.verify(c.un64(doc['signature']), c.canonical(doc['payload']))
        return doc['payload']

    def saved(folder, binding, result):
        require(key is not None, 'signing key')
        payload = dict(origin_commit=a.commit, binding=binding, result=result)
        (folder/'receipt.json').write_bytes(c.canonical(c.sign(payload, key))+b'\n')

    def old(folder, binding):
        v = read_signed(folder/'receipt.json', public)
        origin = v['origin_commit']
        require(re.fullmatch('[0-9a-f]{40}', origin) and subprocess.run(
                ['git', 'merge-base', '--is-ancestor', origin, a.commit], cwd=root).returncode == 0 and
                v['binding'] == binding and v['result']['status'] == 'accepted' and
                v['result']['exit_code'] == 0, 'changed or rejected receipt')
        return v['result']

    def compile_source(folder, name, source, expected, paths):
        folder.mkdir(parents=True)
        (folder/(name+'.lean')).write_bytes(source)
        local = env.copy()
        local['LEAN_PATH'] = os.pathsep.join([str(folder)]+[str(d) for d in paths]+[env.get('LEAN_PATH', '')])
        start, peak, status = time.monotonic(), 0, 'error'
        while available_memory() < (a.memory_mib+384)*2**20 and time.monotonic()-start < a.timeout:
            time.sleep(5)
        log = folder/'lean.log'
        if available_memory() < (a.memory_mib+384)*2**20:
            log.write_text('Insufficient available memory before launch.\n', encoding='utf-8')
            code, status = None, 'memory_pressure'
        else:
            with log.open('wb') as f:
                proc = subprocess.Popen([lean, '-j', '1', '-M', str(a.memory_mib), '-R', str(folder), '-o',
                    str(folder/(name+'.olean')), str(folder/(name+'.lean'))], cwd=ml, env=local,
                    stdout=f, stderr=subprocess.STDOUT)
                while proc.poll() is None:
                    peak = max(peak, c.rss(proc.pid, proc))
                    if peak > a.memory_mib*2**20 or time.monotonic()-start > a.timeout or available_memory() < 384*2**20:
                        status = ('memory_limit' if peak > a.memory_mib*2**20 else
                                  'memory_pressure' if available_memory() < 384*2**20 else 'timeout')
                        proc.kill()
                        break
                    time.sleep(.1)
                code = proc.wait()
        rawlog = log.read_text(encoding='utf-8', errors='replace').replace('\r\n', '\n')
        if code == 0 and status == 'error':
            status = 'accepted'
        elif status == 'error' and any(s in rawlog.lower() for s in ('out of memory', 'memory limit', 'allocation failed')):
            status = 'memory_limit'
        result = dict(status=status, exit_code=code, seconds=round(time.monotonic()-start, 3),
                      peak_working_set_bytes=peak, source_sha256=sha(source), log_sha256=digest(log))
        if status == 'accepted':
            try:
                verdict = roots(rawlog, len(expected))
                resolved = []
                for name0 in expected:
                    matches = [n for n in verdict if n == name0 or n.endswith('.'+name0)]
                    require(len(matches) == 1, 'root name '+name0)
                    resolved.append(matches[0])
                require(len(set(resolved)) == len(verdict), 'duplicate root names')
                result.update(roots=verdict, olean_sha256=digest(folder/(name+'.olean')))
            except (ValueError, OSError):
                result['status'] = 'axiom_rejected'
        return result

    def input_row(k, tmp=None):
        row = root/'evidence/rows'/f'{k:04d}'
        rv = read_signed(row/'receipt.json', policy)
        raw = (row/f'Row{k:04d}.lean').read_bytes()
        require(rv['status'] == 'accepted' and rv['exit_code'] == 0 and rv['binding']['index'] == k and
                rv['binding']['source_sha256'] == sha(raw) and rv['log_sha256'] == digest(row/'lean.log') and
                rv['binding']['statement_sha256'] == sha(statement(raw.decode('utf-8').replace('\r\n', '\n'), k).encode()),
                'root input '+str(k))
        found = [d/f'{k:04d}' for d in a.real_roots if (d/f'{k:04d}'/'receipt.json').is_file()]
        require(len(found) == 1, 'missing or duplicate real row '+str(k))
        folder = found[0]
        v = read_signed(folder/'receipt.json', policy)
        b = v['binding']
        require(v['status'] == 'accepted' and b['index'] == k and b['toolchain']['git'] == LEAN and
                b['mathlib'] == MATHLIB and b['root_receipt_sha256'] == digest(row/'receipt.json') and
                b['input_row_sha256'] == rv['binding']['input_row_sha256'] and
                b['checkpoint_sha256'] == c.CHECKPOINT, 'real input '+str(k))
        for n,h in b['files_sha256'].items():
            require('/' not in n and '\\' not in n and digest(sens/n) == h, 'real generator '+n)
        row_text = raw.decode('utf-8').replace('\r\n', '\n')
        require(not c.FORBIDDEN.search(row_text), 'forbidden row')
        if k < 73:
            name = f'Neutral{k:04d}'
            source = legacy_render(k, row_text, sens)
            require(b['source_sha256'] == sha(source.encode()) and digest(folder/(name+'.lean')) == sha(source.encode()) and
                    v['log_sha256'] == digest(folder/'lean.log') and
                    v['axioms'] == {n:c.axiom_check((folder/'lean.log').read_text(encoding='utf-8'), n)
                                    for n in step_roots(k)}, 'legacy source')
            objects = [(name, v)]
        else:
            name = f'NeutralSplit{k:04d}'
            source, original = split_render(k, row_text, sens)
            require(b['row_source_sha256'] == sha(raw) and b['source_sha256'] == sha(source.encode()) and
                    b['original_source_sha256'] == sha(original.encode()) and
                    digest(folder/(name+'.lean')) == sha(source.encode()), 'split source')
            objects = [(f'Row{k:04d}', v['modules'][f'Row{k:04d}']), (name, v['modules'][name])]
            for n,m in objects:
                require(m['status'] == 'accepted' and m['exit_code'] == 0 and
                        m['log_sha256'] == digest(folder/(n+'.log')) and
                        m['axioms'] == {x:c.axiom_check((folder/(n+'.log')).read_text(encoding='utf-8'), x)
                            for x in (step_roots(k)[:1] if n.startswith('Row') else step_roots(k))}, 'split verdict')
        if a.rebuild_inputs:
            local_objects = {}
            with tempfile.TemporaryDirectory(prefix='input-', dir=out) as scratch:
                scratch = Path(scratch)
                for n,m in objects:
                    data = raw if n.startswith('Row') else source.encode()
                    expected = step_roots(k)[:1] if n.startswith('Row') else step_roots(k)
                    binding = dict(identity=identity, index=k, module=n, original_receipt_sha256=
                        digest(folder/'receipt.json'), source_sha256=sha(data),
                        support_objects_sha256=sha(canonical(built)), prior_inputs_sha256=sha(canonical(local_objects)))
                    dest = out/'input-builds'/f'{k:04d}'/n
                    if dest.exists():
                        result = old(dest, binding)
                        require(digest(dest/(n+'.lean')) == sha(data) and digest(dest/'lean.log') == result['log_sha256'] and
                            digest(dest/(n+'.olean.zlib')) == result['compressed_sha256'] and
                            roots((dest/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected)) ==
                            result['roots'] and set(result['roots']) == set(expected), 'rebuilt input receipt')
                    else:
                        require(not a.verify_only, 'missing rebuilt input '+n)
                        attempt = out/('attempt-'+uuid.uuid4().hex)
                        result = compile_source(attempt, n, data, expected, [scratch]+support+search)
                        if result['status'] == 'accepted':
                            obj = attempt/(n+'.olean')
                            result['olean_sha256'], result['uncompressed_bytes'] = pack(obj, attempt/(n+'.olean.zlib'))
                            result['compressed_sha256'] = digest(attempt/(n+'.olean.zlib'))
                            obj.unlink()
                        saved(attempt, binding, result)
                        require(result['status'] == 'accepted', 'input rebuild failed '+n)
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        attempt.rename(dest)
                    unpack(dest/(n+'.olean.zlib'), result['olean_sha256'], result['uncompressed_bytes'])
                    if tmp is not None:
                        materialize(dest/(n+'.olean.zlib'), tmp/(n+'.olean'), result['olean_sha256'], result['uncompressed_bytes'])
                    materialize(dest/(n+'.olean.zlib'), scratch/(n+'.olean'), result['olean_sha256'], result['uncompressed_bytes'])
                    local_objects[n] = result['olean_sha256']
            return dict(index=k, receipt_sha256=digest(folder/'receipt.json'), source_sha256=sha(source.encode()),
                        objects=local_objects)
        if tmp is not None:
            for n,m in objects:
                target = tmp/(n+'.olean')
                if (folder/(n+'.olean.zlib')).is_file():
                    compressed = folder/(n+'.olean.zlib')
                    require(digest(compressed) == m['compressed_sha256'], 'compressed object')
                    materialize(compressed, target, m['olean_sha256'], m['uncompressed_bytes'])
                else:
                    obj = folder/(n+'.olean')
                    require(digest(obj) == m['olean_sha256'], 'legacy object')
                    shutil.copyfile(obj, target)
        return dict(index=k, receipt_sha256=digest(folder/'receipt.json'), source_sha256=sha(source.encode()),
                    objects={n:m['olean_sha256'] for n,m in objects})

    out.mkdir(parents=True, exist_ok=True)
    with exclusive(out):
        support, built = [], []
        (out/'support').mkdir(exist_ok=True)
        for name, src, _ in ordered:
            if name in center_objects:
                built.append((name, digest(center_objects[name])))
                continue
            data = src.read_bytes()
            binding = dict(identity=identity, module=name, source_sha256=sha(data),
                           prior_objects_sha256=sha(canonical(built)))
            folder = out/'support'/name
            if folder.exists():
                result = old(folder, binding)
                require(digest(folder/(name+'.lean')) == sha(data) and digest(folder/'lean.log') == result['log_sha256'] and
                        digest(folder/(name+'.olean')) == result['olean_sha256'] and
                        roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'),
                              data.count(b'#print axioms ')) == result['roots'], 'support object')
            else:
                require(not a.verify_only, 'missing support '+name)
                attempt = out/('attempt-'+uuid.uuid4().hex)
                result = compile_source(attempt, name, data, (), support+search) if b'#print axioms ' not in data else None
                if result is None:
                    # Support files may print existing roots. Parse and bind the exact output count.
                    import re
                    expected = re.findall(rb'(?m)^#print axioms ([A-Za-z0-9_\.]+)', data)
                    result = compile_source(attempt, name, data, [x.decode() for x in expected], support+search)
                saved(attempt, binding, result)
                require(result['status'] == 'accepted', 'support failed '+name)
                attempt.rename(folder)
                print('ACCEPTED_SUPPORT', name, result['seconds'], flush=True)
            support.insert(0, folder)
            built.append((name, result['olean_sha256']))
        (out/'batches').mkdir(exist_ok=True)
        for first in range(a.start, a.stop, 5):
            shard = first//50
            center_folder = center/'blocks'/f'{shard:02d}'
            cv = read_signed(center_folder/'receipt.json',
                Ed25519PublicKey.from_public_bytes(c.un64((center/'local-public-key.json').read_text().strip()))
                if (center/'local-public-key.json').exists() else policy)
            cr = cv['result']
            data = render(first).encode()
            inputs = [input_row(k) for k in range(first, first+5)]
            binding = dict(identity=identity, first=first, source_sha256=sha(data),
                center_receipt_sha256=digest(center_folder/'receipt.json'), center_olean_sha256=cr['olean_sha256'],
                inputs=inputs, support_objects_sha256=sha(canonical(built)))
            folder, name = out/'batches'/f'{first:04d}', f'RealBind{first:04d}'
            expected = [f'FloquetConcreteBatch.B{first:04d}.certificate_{k:04d}' for k in range(first, first+5)]
            if folder.exists():
                result = old(folder, binding)
                require(digest(folder/(name+'.lean')) == sha(data) and digest(folder/'lean.log') == result['log_sha256'] and
                        digest(folder/(name+'.olean.zlib')) == result['compressed_sha256'] and
                        roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), 5) == result['roots'] and
                        set(result['roots']) == set(expected), 'batch object')
                unpack(folder/(name+'.olean.zlib'), result['olean_sha256'], result['uncompressed_bytes'])
                print('VERIFIED_REAL_BATCH', first, flush=True)
                continue
            require(not a.verify_only, 'missing real batch '+str(first))
            with tempfile.TemporaryDirectory(prefix='objects-', dir=out) as tmp:
                tmp = Path(tmp)
                center_name = f'CenterBlock{shard*50:04d}'
                materialize(center_folder/(center_name+'.olean.zlib'), tmp/(center_name+'.olean'),
                            cr['olean_sha256'], cr['uncompressed_bytes'])
                for k in range(first, first+5):
                    input_row(k, tmp)
                attempt = out/('attempt-'+uuid.uuid4().hex)
                result = compile_source(attempt, name, data, expected, [tmp]+support+search)
            if result['status'] == 'accepted':
                obj = attempt/(name+'.olean')
                result['olean_sha256'], result['uncompressed_bytes'] = pack(obj, attempt/(name+'.olean.zlib'))
                result['compressed_sha256'] = digest(attempt/(name+'.olean.zlib'))
                obj.unlink()
            saved(attempt, binding, result)
            require(result['status'] == 'accepted', 'real batch failed '+str(first))
            attempt.rename(folder)
            print('ACCEPTED_REAL_BATCH', first, result['seconds'], result['peak_working_set_bytes'], flush=True)

if __name__ == '__main__':
    main()
