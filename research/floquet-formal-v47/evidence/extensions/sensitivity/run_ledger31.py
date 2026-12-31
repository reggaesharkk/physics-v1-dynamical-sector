"""Verify center shards and kernel-check the concrete conditional ledger."""
import argparse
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
from generate_center_block22 import canonical, require, sha
from generate_ledger28 import render
from run_center_blocks22 import LEAN, MATHLIB, available_memory, digest, roots
from compact_olean import materialize

NAMES = ('joins', 'checks', 'center_rel', 'last_rel', 'inside', 'lengths', 'initial_identity',
         'initial_offset', 'terminal_end', 'terminal_center', 'terminal_matrix', 'concrete_if_steps')

def capture(args, cwd):
    return subprocess.check_output(args, cwd=cwd, text=True, encoding='utf-8').strip()

def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'out'):
        p.add_argument('--'+n, type=Path, required=True)
    p.add_argument('--center-build', type=Path, action='append', required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--key-file', type=Path)
    p.add_argument('--local-signer', action='store_true')
    p.add_argument('--verify-only', action='store_true')
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('--memory-mib', type=int, default=2400)
    a = p.parse_args()
    root, ml, out = (v.resolve() for v in (a.research, a.mathlib, a.out))
    centers = [v.resolve() for v in a.center_build]
    require(re.fullmatch('[0-9a-f]{40}', a.commit) and min(a.timeout, a.memory_mib) > 0 and
            not a.out.is_symlink() and not out.is_relative_to(root) and
            all(not out.is_relative_to(v) and not v.is_relative_to(out) for v in centers), 'options')
    require(capture(['git', 'rev-parse', 'HEAD'], root) == a.commit and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], root) and
            capture(['git', 'rev-parse', 'HEAD'], ml) == MATHLIB and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], ml), 'pinned checkouts')
    sens = root/'evidence/extensions/sensitivity'
    sys.path.insert(0, str(root))
    import campaign as c
    import build_analytic7 as planner
    require(digest(Path(__file__)) == digest(sens/'run_ledger31.py') and
            digest(Path(__file__).with_name('generate_ledger28.py')) == digest(sens/'generate_ledger28.py') and
            (sens/'ConcreteLedger28.lean').read_text(encoding='utf-8').replace('\r\n', '\n') == render(), 'ledger source')
    lean, tc = c.toolchain(shutil.which('lean'))
    require(tc['git'] == LEAN, 'Lean version')
    policy = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    public, key = policy, None
    if a.local_signer and a.verify_only:
        public = Ed25519PublicKey.from_public_bytes(c.un64((out/'local-public-key.json').read_text().strip()))
    elif not a.verify_only:
        require(a.key_file and not a.key_file.resolve().is_relative_to(root) and
                not a.key_file.resolve().is_relative_to(out), 'separate key required')
        if a.local_signer and not a.key_file.exists():
            raw = Ed25519PrivateKey.generate().private_bytes(serialization.Encoding.Raw,
                serialization.PrivateFormat.Raw, serialization.NoEncryption())
            fd = os.open(a.key_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'wb') as f:
                f.write(raw)
        key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
        if a.local_signer:
            public = key.public_key()
        else:
            require(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw) ==
                    public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw), 'policy key')
    def signed(path, verifier):
        require(path.is_file() and not path.is_symlink(), 'receipt path')
        doc = json.loads(path.read_text(encoding='utf-8'))
        require(set(doc) == {'payload', 'signature'}, 'receipt shape')
        verifier.verify(c.un64(doc['signature']), canonical(doc['payload']))
        v = doc['payload']
        require(re.fullmatch('[0-9a-f]{40}', v['origin_commit']) and subprocess.run(
            ['git', 'merge-base', '--is-ancestor', v['origin_commit'], a.commit], cwd=root).returncode == 0,
            'receipt origin')
        return v
    locations, inputs = {}, []
    for center in centers:
        blocks = sorted(int(p.name) for p in (center/'blocks').iterdir() if re.fullmatch('[0-9]{2}', p.name))
        require(blocks and blocks == list(range(blocks[0], blocks[-1]+1)), 'noncontiguous center shards')
        cmd = [sys.executable, '-B', str(sens/'run_center_blocks22.py'), '--research', str(root), '--commit', a.commit,
               '--mathlib', str(ml), '--out', str(center), '--start', str(blocks[0]), '--stop', str(blocks[-1]+1), '--verify-only']
        local = (center/'local-public-key.json').exists()
        ck = Ed25519PublicKey.from_public_bytes(c.un64((center/'local-public-key.json').read_text().strip())) if local else policy
        if local:
            cmd.append('--local-signer')
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        for k in blocks:
            require(k not in locations and 0 <= k < 48, 'duplicate or invalid center')
            folder = center/'blocks'/f'{k:02d}'
            v = signed(folder/'receipt.json', ck)
            r = v['result']
            require(v['binding']['shard'] == k and r['status'] == 'accepted' and r['exit_code'] == 0 and
                    digest(folder/f'CenterBlock{k*50:04d}.olean.zlib') == r['compressed_sha256'], 'center receipt')
            locations[k] = (folder, r)
    require(set(locations) == set(range(48)), 'incomplete centers')
    for k in range(48):
        folder, r = locations[k]
        inputs.append(dict(shard=k, receipt_sha256=digest(folder/'receipt.json'), olean_sha256=r['olean_sha256']))
    require(not a.verify_only or out.is_dir(), 'missing output')
    out.mkdir(parents=True, exist_ok=True)
    if a.local_signer:
        pubfile = out/'local-public-key.json'
        value = c.b64(public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw))+'\n'
        if pubfile.exists():
            require(pubfile.read_text(encoding='utf-8') == value, 'local key changed')
        else:
            require(not a.verify_only, 'missing local key')
            with pubfile.open('x', encoding='utf-8', newline='\n') as f:
                f.write(value)
    from split_campaign15 import exclusive
    with exclusive(out):
        objects = out/'centers'
        objects.mkdir(exist_ok=True)
        for k, (folder, r) in locations.items():
            materialize(folder/f'CenterBlock{k*50:04d}.olean.zlib', objects/f'CenterBlock{k*50:04d}.olean',
                        r['olean_sha256'], r['uncompressed_bytes'])
        first = centers[0]
        search = [objects, first/'base-objects']+[x for x in (first/'dependencies').iterdir() if x.is_dir()]
        known = {v.stem:v for d in search[1:] for v in d.glob('*.olean')}
        planner.TARGETS = ('ShardedSimplicity',)
        plan = planner.plan(root, a.commit)
        env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
        env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
            'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
            cwd=ml, env=env, text=True, encoding='utf-8')))
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        ident = dict(lean=tc, mathlib=MATHLIB, limits=dict(seconds=a.timeout, memory_mib=a.memory_mib),
            signer='local' if a.local_signer else 'policy', signer_sha256=sha(public.public_bytes(
                serialization.Encoding.Raw, serialization.PublicFormat.Raw)), runner_sha256=digest(Path(__file__)),
            generator_sha256=digest(sens/'generate_ledger28.py'), center_inputs=inputs,
            helpers_sha256={n:digest(sens/n) for n in ('build_analytic7.py', 'compact_olean.py',
                'run_center_blocks22.py', 'generate_center_block22.py', 'split_campaign15.py')},
            plan_sha256=sha(canonical([(n, digest(src)) for n, src, _ in plan])))
        def check_or_build(name, src, dest, expected, prior):
            binding = dict(identity=ident, module=name, source_sha256=digest(src), prior_sha256=sha(canonical(prior)))
            if dest.exists():
                v = signed(dest/'receipt.json', public)
                r = v['result']
                require(v['binding'] == binding and r['status'] == 'accepted' and r['exit_code'] == 0 and
                        digest(dest/'lean.log') == r['log_sha256'] and digest(dest/(name+'.olean')) == r['olean_sha256'] and
                        roots((dest/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected)) == r['roots'] and
                        set(r['roots']) == set(expected), 'saved module '+name)
                return r['olean_sha256']
            require(not a.verify_only and key is not None, 'missing module '+name)
            attempt = out/('attempt-'+uuid.uuid4().hex)
            attempt.mkdir()
            local = env.copy()
            local['LEAN_PATH'] = os.pathsep.join([str(x) for x in search]+[env.get('LEAN_PATH', '')])
            start, peak, status, code = time.monotonic(), 0, 'error', None
            while available_memory() < (a.memory_mib+384)*2**20 and time.monotonic()-start < a.timeout:
                time.sleep(5)
            log = attempt/'lean.log'
            if available_memory() < (a.memory_mib+384)*2**20:
                status = 'memory_pressure'
                log.write_text('Insufficient available memory.\n', encoding='utf-8')
            else:
                with log.open('wb') as f:
                    proc = subprocess.Popen([lean, '-j', '1', '-M', str(a.memory_mib), '-R', str(src.parent), '-o',
                        str(attempt/(name+'.olean')), str(src)], cwd=ml, env=local, stdout=f, stderr=subprocess.STDOUT)
                    while proc.poll() is None:
                        peak = max(peak, c.rss(proc.pid, proc))
                        if peak > a.memory_mib*2**20 or time.monotonic()-start > a.timeout or available_memory() < 384*2**20:
                            status = ('memory_limit' if peak > a.memory_mib*2**20 else
                                      'timeout' if time.monotonic()-start > a.timeout else 'memory_pressure')
                            proc.kill()
                            break
                        time.sleep(.1)
                    code = proc.wait()
            verdict = None
            if status == 'error' and code == 0:
                try:
                    verdict = roots(log.read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected))
                    require(set(verdict) == set(expected), 'root names')
                    status = 'accepted'
                except ValueError:
                    status = 'axiom_rejected'
            r = dict(status=status, exit_code=code, seconds=round(time.monotonic()-start, 3),
                     peak_working_set_bytes=peak, log_sha256=digest(log), roots=verdict)
            if status == 'accepted':
                r['olean_sha256'] = digest(attempt/(name+'.olean'))
            payload = dict(origin_commit=a.commit, binding=binding, result=r)
            (attempt/'receipt.json').write_bytes(canonical(c.sign(payload, key))+b'\n')
            require(status == 'accepted', 'failed module '+name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            attempt.rename(dest)
            print('ACCEPTED_LEDGER_MODULE', name, r['seconds'], peak, flush=True)
            return r['olean_sha256']
        built, chain = [], []
        for name, src, _ in plan:
            if name in known:
                h = digest(known[name])
            else:
                data = src.read_text(encoding='utf-8')
                expected = support_roots(name, re.findall(r'(?m)^#print axioms ([A-Za-z0-9_\.]+)', data))
                dest = out/'support'/name
                h = check_or_build(name, src, dest, expected, built)
                search.insert(0, dest)
            built.append((name, h))
            chain.append(dict(module=name, source_sha256=digest(src), olean_sha256=h))
        chainfile = out/'build-chain.json'
        if chainfile.exists():
            require(json.loads(chainfile.read_text(encoding='utf-8')) == chain, 'changed build chain')
        else:
            require(not a.verify_only, 'missing build chain')
            chainfile.write_bytes(canonical(chain)+b'\n')
        h = check_or_build('ConcreteLedger28', sens/'ConcreteLedger28.lean', out/'ledger',
                           ['FloquetConcreteLedger.'+n for n in NAMES], built)
        print('VERIFIED_CONCRETE_LEDGER', h, flush=True)

def support_roots(module, names):
    ns = 'FloquetBridge' if module == 'NeutralSimplicity' else 'FloquetReturnData'
    return [n if '.' in n else f'{ns}.{n}' for n in names]

if __name__ == '__main__':
    main()
