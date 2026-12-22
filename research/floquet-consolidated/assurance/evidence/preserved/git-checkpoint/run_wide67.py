"""Build wider real-step shards against the authenticated V47 core.

The V47 narrow objects remain unchanged. Wide groups are deterministic and
each receipt binds the exact generated source, original rows and dependencies.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import generate_wide50 as wide
import generate_sealed37 as sealed
import mixed67

sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'objects', 'out', 'key-file', 'original-centers'):
        p.add_argument('--' + n, type=Path, required=True)
    p.add_argument('--legacy-core', type=Path)
    p.add_argument('--commit', required=True)
    p.add_argument('--mode', choices=('chunks', 'shards', 'final'), required=True)
    p.add_argument('--start', type=int, default=5)
    p.add_argument('--stop', type=int, default=48)
    p.add_argument('--verify-only', action='store_true')
    a = p.parse_args()
    root, ml, objects, out, keyfile, centers = (getattr(a, n.replace('-', '_')).resolve() for n in
        ('research', 'mathlib', 'objects', 'out', 'key-file', 'original-centers'))
    legacy = a.legacy_core.resolve() if a.legacy_core else None
    sys.path[:0] = [str(root), str(root / 'evidence/extensions/sensitivity')]
    import campaign as c
    import build_analytic7 as planner
    from generate_center_block22 import canonical, require, sha
    from run_center_blocks22 import available_memory, roots
    from run_sealed40 import CORE_TARGETS
    from shared import statement
    from split_campaign15 import exclusive

    require(not out.is_relative_to(root) and not keyfile.is_relative_to(out) and
            not keyfile.is_relative_to(root), 'paths')
    common = [sys.executable, '-B', str(Path(__file__).with_name('run_sealed40.py')),
        '--research', str(root), '--mathlib', str(ml), '--out', str(objects), '--key-file', str(keyfile),
        '--commit', a.commit, '--original-centers', str(centers), '--verify-only']
    if legacy:
        common += ['--legacy-core', str(legacy)]
    if (objects / 'local-public-key.json').exists():
        common.append('--local-signer')
    def old_verify(mode, start=None, stop=None):
        cmd = common + ['--mode', mode]
        if start is not None:
            cmd += ['--start', str(start), '--stop', str(stop)]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)

    require(subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip() == a.commit and
        not subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=root, text=True).strip(),
        'checkout')
    old_verify('core')
    lean, tc = c.toolchain(shutil.which('lean'))
    require(tc['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc', 'lean')
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    policy = key.public_key()
    planner.TARGETS = CORE_TARGETS + ('ShardedSimplicity',)
    plan = planner.plan(root, a.commit)
    def node(folder, name):
        raw = (folder / 'receipt.json').read_bytes()
        doc = json.loads(raw)
        policy.verify(c.un64(doc['signature']), canonical(doc['payload']))
        r = doc['payload']['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0, 'dependency verdict')
        return (name, sha(raw), r['olean_sha256'])
    dirs = [(legacy / n) if legacy and (legacy / n).is_dir() else (objects / 'objects' / n) for n, _, _ in plan]
    core = [node(d, n) for (n, _, _), d in zip(plan, dirs, strict=True)]
    core_dirs = dirs
    out.mkdir(parents=True, exist_ok=True)
    (out / 'objects').mkdir(exist_ok=True)
    (out / 'attempts').mkdir(exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith('LEAN_')}
    env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=ml, env=env, text=True, encoding='utf-8')))
    sens = root / 'evidence/extensions/sensitivity'
    identity = dict(commit=a.commit, lean=tc, mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679',
        runner_sha256=c.digest(Path(__file__)), generator_sha256=c.digest(Path(wide.__file__)),
        sealed_generator_sha256=c.digest(Path(sealed.__file__)),
        chunk_generator_sha256=c.digest(sens / 'generate_chunk33.py'),
        planner_sha256=c.digest(sens / 'build_analytic7.py'), memory_mib=2400, timeout_seconds=1200)
    def build(name, source, expected, deps, depdirs, kind, inputs):
        require(not c.FORBIDDEN.search(source), 'forbidden source')
        binding = dict(identity=identity, kind=kind, module=name, source_sha256=sha(source.encode()),
            dependencies_sha256=sha(canonical(deps)), inputs=inputs, roots=expected)
        folder = out / 'objects' / name
        def verify(d):
            doc = json.loads((d / 'receipt.json').read_bytes())
            policy.verify(c.un64(doc['signature']), canonical(doc['payload']))
            b, r = doc['payload']['binding'], doc['payload']['result']
            previous = Path(__file__).with_name('run_wide50.py')
            require(c.digest(previous) == 'b16a0c7f42e070fe2f490f2ce35f8d31fd0967b1461651778984a012dacbef2f',
                    'previous runner changed')
            old_binding = dict(binding, identity=dict(identity, runner_sha256=c.digest(previous)))
            prior_runner = Path(__file__).with_name('run_wide51.py')
            prior_hash = c.digest(prior_runner)
            require(prior_hash == 'b9e82f87675f9972c1817797937c8cd6e49d9c62236e4ea7303440ef5082691e',
                    'prior runner changed')
            prior_binding = dict(binding, identity=dict(identity, runner_sha256=prior_hash))
            prior66 = c.digest(Path(__file__).with_name('run_wide66.py'))
            require(prior66 == 'f667798506bdab556abfbdb79b42410fcac5b28d6cd59b728c30e321358ea1a2', 'runner 66 changed')
            binding66 = dict(binding, identity=dict(identity, runner_sha256=prior66))
            require(b in (binding, old_binding, prior_binding, binding66) and r['status'] == 'accepted' and r['exit_code'] == 0 and
                not d.is_symlink() and not any(q.is_symlink() for q in d.iterdir()) and
                {q.name for q in d.iterdir()} == set(r['artifacts']) | {name + '.lean', 'lean.log', 'receipt.json'} and
                c.digest(d / (name + '.lean')) == sha(source.encode()) and
                c.digest(d / 'lean.log') == r['log_sha256'] and
                set(r['roots']) == set(expected) and
                roots((d / 'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected)) == r['roots'] and
                all(Path(f).name == f and c.digest(d / f) == h for f, h in r['artifacts'].items()) and
                c.digest(d / (name + '.olean')) == r['olean_sha256'], 'object ' + name)
            return (name, c.digest(d / 'receipt.json'), r['olean_sha256']), d
        with exclusive(out / 'locks' / name):
            if folder.exists():
                return verify(folder)
            require(not a.verify_only, 'missing ' + name)
            tmp = out / 'attempts' / (name + '-' + uuid.uuid4().hex)
            tmp.mkdir()
            (tmp / (name + '.lean')).write_bytes(source.encode())
            local = dict(env, LEAN_PATH=os.pathsep.join([str(tmp)] + [str(d) for d in depdirs] + [env.get('LEAN_PATH', '')]))
            start, peak, status, code = time.monotonic(), 0, 'error', -1
            with (tmp / 'lean.log').open('wb') as log:
                if available_memory() < 2560 * 2**20:
                    status = 'memory_pressure'
                    log.write(b'Insufficient available memory before launch.\n')
                else:
                    proc = subprocess.Popen([lean, '-j', '1', '-M', '2400', '-R', str(tmp), '-o',
                        str(tmp / (name + '.olean')), str(tmp / (name + '.lean'))], cwd=ml, env=local,
                        stdout=log, stderr=subprocess.STDOUT)
                    while proc.poll() is None:
                        peak = max(peak, c.rss(proc.pid, proc))
                        if peak > 2400 * 2**20 or available_memory() < 384 * 2**20 or time.monotonic() - start > 1200:
                            status = ('memory_limit' if peak > 2400 * 2**20 else
                                      'memory_pressure' if available_memory() < 384 * 2**20 else 'timeout')
                            proc.kill()
                            break
                        time.sleep(.1)
                    code = proc.wait()
            r = dict(status=status, exit_code=code, seconds=round(time.monotonic() - start, 3),
                peak_working_set_bytes=peak, log_sha256=c.digest(tmp / 'lean.log'))
            if code == 0:
                try:
                    r['roots'] = roots((tmp / 'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected))
                    require(set(r['roots']) == set(expected), 'roots')
                    r['artifacts'] = {q.name: c.digest(q) for q in tmp.iterdir()
                        if q.is_file() and q.name not in (name + '.lean', 'lean.log')}
                    r.update(status='accepted', olean_sha256=c.digest(tmp / (name + '.olean')))
                except (ValueError, OSError):
                    r['status'] = 'axiom_rejected'
            (tmp / 'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding, result=r), key)) + b'\n')
            print('WIDE_RESULT', name, r['status'], r['seconds'], peak, flush=True)
            require(r['status'] == 'accepted', 'build failed ' + str(tmp))
            tmp.rename(folder)
            return verify(folder)

    done = {}
    def center(block):
        name = f'CenterBlock{block*50:04d}'
        if name not in done:
            old_verify('centers', block, block + 1)
            folder = objects / 'objects' / name
            done[name] = node(folder, name), folder
        return done[name]
    def chunk(first):
        name = f'WideChunk{first:04d}'
        if name in done:
            return done[name]
        cn, cd = center(first // 50)
        rows, inputs = [], []
        for k in range(first, first + wide.width(first)):
            folder = root / 'evidence/rows' / f'{k:04d}'
            raw = (folder / f'Row{k:04d}.lean').read_bytes()
            receipt = (folder / 'receipt.json').read_bytes()
            doc = json.loads(receipt)
            pub = __import__('cryptography.hazmat.primitives.asymmetric.ed25519', fromlist=['Ed25519PublicKey'])
            import base64
            pk = pub.Ed25519PublicKey.from_public_bytes(base64.b64decode(json.loads((root / 'policy.json').read_text())['public_key']))
            pk.verify(c.un64(doc['signature']), canonical(doc['payload']))
            b = doc['payload']['binding']; r = doc['payload']
            require(r['status'] == 'accepted' and r['exit_code'] == 0 and b['index'] == k and
                b['toolchain']['git'] == tc['git'] and b['checkpoint_sha256'] == c.CHECKPOINT and
                b['source_sha256'] == sha(raw) and not c.FORBIDDEN.search(raw.decode()) and
                r['log_sha256'] == c.digest(folder / 'lean.log') and
                r['axioms'] == c.axiom_check((folder / 'lean.log').read_text(encoding='utf-8'),
                                             f'FloquetV45.Row{k:04d}.pilot_{k}_pass') and
                b['statement_sha256'] == sha(statement(raw.decode().replace('\r\n', '\n'), k).encode()), 'row')
            rows.append(raw)
            inputs.append(dict(index=k, receipt_sha256=sha(receipt), source_sha256=sha(raw),
                statement_sha256=b['statement_sha256'], input_row_sha256=b['input_row_sha256']))
        source, expected = wide.chunk(first, rows, sens)
        done[name] = build(name, sealed.chunk(source), expected, core + [cn], core_dirs + [cd], 'chunk', inputs)
        return done[name]

    def singles(first):
        common_single = ['--research', str(root), '--mathlib', str(ml), '--objects', str(objects),
            '--key-file', str(keyfile), '--original-centers', str(centers), '--commit', a.commit,
            '--mode', 'chunks', '--verify-only']
        if legacy:
            common_single += ['--legacy-core', str(legacy)]
        for script, dest, start, stop in [('run_single65.py', out.parent/'singles65', first, first+3),
                                          ('run_single67.py', out.parent/'singles67', first+3, first+4)]:
            subprocess.run([sys.executable, '-B', str(Path(__file__).with_name(script)), *common_single,
                '--out', str(dest), '--start', str(start), '--stop', str(stop)], check=True, stdout=subprocess.DEVNULL)
        result = []
        for k in range(first, first+4):
            folder = out.parent/('singles67' if k == first+3 else 'singles65')/'objects'/f'Single{k:04d}'
            result.append((node(folder, f'Single{k:04d}'), folder))
        return result

    def shard(block):
        name = f'WideShard{block*50:04d}'
        if name in done:
            return done[name]
        cn, cd = center(block)
        groups = []
        special = {31: 1596, 47: 2396}.get(block)
        for k in wide.starts(block):
            groups.extend(singles(k) if k == special else [chunk(k)])
        inputs = dict(block=block)
        if special is not None:
            inputs['mixed_generator_sha256'] = c.digest(Path(mixed67.__file__))
        done[name] = build(name, mixed67.shard(block), [f'FloquetWideShard.B{block*50:04d}.certs'],
            core + [cn] + [n for n, _ in groups], core_dirs + [cd] + [d for _, d in groups], 'shard', inputs)
        return done[name]

    if a.mode == 'chunks':
        require(250 <= a.start < a.stop <= 2400, 'range')
        groups = [k for b in range(5, 48) for k in wide.starts(b)]
        require(a.start in groups and (a.stop == 2400 or a.stop in groups), 'group boundary')
        for k in groups:
            if a.start <= k < a.stop:
                chunk(k)
    elif a.mode == 'shards':
        require(5 <= a.start < a.stop <= 48, 'range')
        for b in range(a.start, a.stop):
            shard(b)
    else:
        old_verify('ledger')
        old_verify('shards', 0, 5)
        ledger = node(objects / 'objects/ConcreteLedger28', 'ConcreteLedger28')
        ld = objects / 'objects/ConcreteLedger28'
        narrow = [(node(objects / 'objects' / f'RealShard{b*50:04d}', f'RealShard{b*50:04d}'),
                   objects / 'objects' / f'RealShard{b*50:04d}') for b in range(5)]
        ws = [shard(b) for b in range(5, 48)]
        build('VerifiedWide50', wide.final(), ['FloquetConcreteLedger.verified_floquet_stability'],
              core + [ledger] + [n for n, _ in narrow + ws],
              core_dirs + [ld] + [d for _, d in narrow + ws], 'final', dict(blocks=48, steps=2400))

if __name__ == '__main__':
    main()
