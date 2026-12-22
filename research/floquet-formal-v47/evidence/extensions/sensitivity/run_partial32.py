"""Integrate the five signed pilot steps into the concrete stability theorem."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from generate_center_block22 import canonical, require, sha
from run_center_blocks22 import LEAN, MATHLIB, available_memory, digest, roots
from compact_olean import materialize
from split_campaign15 import exclusive

def capture(args, cwd):
    return subprocess.check_output(args, cwd=cwd, text=True, encoding='utf-8').strip()

def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'ledger-build', 'real-build', 'out'):
        p.add_argument('--'+n, type=Path, required=True)
    p.add_argument('--center-build', type=Path, action='append', required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--key-file', type=Path)
    p.add_argument('--local-signer', action='store_true')
    p.add_argument('--verify-only', action='store_true')
    p.add_argument('--timeout', type=int, default=900)
    p.add_argument('--memory-mib', type=int, default=2400)
    a = p.parse_args()
    root, ml, ledger, real, out = (x.resolve() for x in (a.research, a.mathlib, a.ledger_build, a.real_build, a.out))
    centers = [x.resolve() for x in a.center_build]
    require(min(a.timeout, a.memory_mib) > 0 and not a.out.is_symlink() and not out.is_relative_to(root) and
            all(not out.is_relative_to(x) and not x.is_relative_to(out) for x in [ledger, real]+centers), 'options')
    require(capture(['git', 'rev-parse', 'HEAD'], root) == a.commit and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], root) and
            capture(['git', 'rev-parse', 'HEAD'], ml) == MATHLIB and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], ml), 'pinned checkouts')
    sens = root/'evidence/extensions/sensitivity'
    sys.path.insert(0, str(root))
    import campaign as c
    require(digest(Path(__file__)) == digest(sens/'run_partial32.py'), 'runner identity')
    lean, tc = c.toolchain(shutil.which('lean'))
    require(tc['git'] == LEAN, 'Lean revision')
    real_centers = [x for x in centers if (x/'blocks/03/receipt.json').is_file()]
    require(len(real_centers) == 1, 'real center')
    rc = real_centers[0]
    base = [sys.executable, '-B']
    cmd = base+[str(sens/'run_ledger31.py'), '--research', str(root), '--commit', a.commit, '--mathlib', str(ml),
                '--out', str(ledger), '--verify-only']
    for center in centers:
        cmd += ['--center-build', str(center)]
    if (ledger/'local-public-key.json').exists():
        cmd.append('--local-signer')
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    cmd = base+[str(sens/'run_generated_steps30.py'), '--research', str(root), '--commit', a.commit, '--mathlib', str(ml),
                '--center-build', str(rc), '--out', str(real), '--start', '165', '--stop', '170', '--verify-only']
    if (real/'local-public-key.json').exists():
        cmd.append('--local-signer')
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    policy = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    def public(folder, local):
        return Ed25519PublicKey.from_public_bytes(c.un64((folder/'local-public-key.json').read_text().strip())) if local else policy
    def signed(folder, key):
        doc = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
        key.verify(c.un64(doc['signature']), canonical(doc['payload']))
        v = doc['payload']
        require(v['result']['status'] == 'accepted' and v['result']['exit_code'] == 0, 'input verdict')
        return v['result']
    lr = signed(ledger/'ledger', public(ledger, (ledger/'local-public-key.json').exists()))
    rr = signed(real/'batches/0165', public(real, (real/'local-public-key.json').exists()))
    signer, key = policy, None
    if a.local_signer and a.verify_only:
        signer = public(out, True)
    elif not a.verify_only:
        require(a.key_file and not a.key_file.resolve().is_relative_to(root) and not a.key_file.resolve().is_relative_to(out), 'key path')
        if a.local_signer and not a.key_file.exists():
            raw = Ed25519PrivateKey.generate().private_bytes(serialization.Encoding.Raw,
                serialization.PrivateFormat.Raw, serialization.NoEncryption())
            fd = os.open(a.key_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'wb') as f:
                f.write(raw)
        key = Ed25519PrivateKey.from_private_bytes(a.key_file.read_bytes())
        if a.local_signer:
            signer = key.public_key()
        else:
            require(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw) ==
                    policy.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw), 'policy key')
    source = sens/'ConcretePartial32.lean'
    binding = dict(lean=tc, mathlib=MATHLIB, limits=dict(seconds=a.timeout, memory_mib=a.memory_mib),
        runner_sha256=digest(Path(__file__)), source_sha256=digest(source),
        signer_sha256=sha(signer.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)),
        ledger_receipt_sha256=digest(ledger/'ledger/receipt.json'), ledger_olean_sha256=lr['olean_sha256'],
        batch_receipt_sha256=digest(real/'batches/0165/receipt.json'), batch_olean_sha256=rr['olean_sha256'])
    require(not a.verify_only or out.is_dir(), 'missing output')
    out.mkdir(parents=True, exist_ok=True)
    if a.local_signer:
        path = out/'local-public-key.json'
        encoded = c.b64(signer.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw))+'\n'
        if path.exists():
            require(path.read_text(encoding='utf-8') == encoded, 'local signer changed')
        else:
            require(not a.verify_only, 'missing public key')
            with path.open('x', encoding='utf-8', newline='\n') as f:
                f.write(encoded)
    with exclusive(out):
        dest = out/'result'
        if dest.exists():
            doc = json.loads((dest/'receipt.json').read_text(encoding='utf-8'))
            signer.verify(c.un64(doc['signature']), canonical(doc['payload']))
            v = doc['payload']
            require(v['binding'] == binding and v['result']['status'] == 'accepted' and v['result']['exit_code'] == 0 and
                    digest(dest/'lean.log') == v['result']['log_sha256'] and
                    digest(dest/'ConcretePartial32.olean') == v['result']['olean_sha256'] and
                    roots((dest/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), 1) == v['result']['roots'] and
                    set(v['result']['roots']) == {'FloquetConcreteLedger.concrete_if_remaining'}, 'saved partial')
            print('VERIFIED_PARTIAL', flush=True)
            return
        require(not a.verify_only and key is not None, 'missing partial')
        first = centers[0]
        search = [ledger/'centers', ledger/'ledger']+[x for x in (ledger/'support').iterdir() if x.is_dir()]+\
                 [x for x in (real/'support').iterdir() if x.is_dir()]+[first/'base-objects']+\
                 [x for x in (first/'dependencies').iterdir() if x.is_dir()]
        env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
        env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
            'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
            cwd=ml, env=env, text=True, encoding='utf-8')))
        with tempfile.TemporaryDirectory(prefix='objects-', dir=out) as tmp:
            tmp = Path(tmp)
            materialize(real/'batches/0165/RealBind0165.olean.zlib', tmp/'RealBind0165.olean',
                        rr['olean_sha256'], rr['uncompressed_bytes'])
            rk = public(real, (real/'local-public-key.json').exists())
            for k in range(165, 170):
                for name in (f'Row{k:04d}', f'NeutralSplit{k:04d}'):
                    folder = real/'input-builds'/f'{k:04d}'/name
                    r = signed(folder, rk)
                    materialize(folder/(name+'.olean.zlib'), tmp/(name+'.olean'), r['olean_sha256'], r['uncompressed_bytes'])
            env['LEAN_PATH'] = os.pathsep.join([str(tmp)]+[str(x) for x in search]+[env.get('LEAN_PATH', '')])
            attempt = out/('attempt-'+uuid.uuid4().hex)
            attempt.mkdir()
            log = attempt/'lean.log'
            start, peak, status, code = time.monotonic(), 0, 'error', None
            while available_memory() < (a.memory_mib+384)*2**20 and time.monotonic()-start < a.timeout:
                time.sleep(5)
            if available_memory() < (a.memory_mib+384)*2**20:
                status = 'memory_pressure'
                log.write_text('Insufficient available memory.\n', encoding='utf-8')
            else:
                with log.open('wb') as f:
                    proc = subprocess.Popen([lean, '-j', '1', '-M', str(a.memory_mib), '-R', str(sens), '-o',
                        str(attempt/'ConcretePartial32.olean'), str(source)], cwd=ml, env=env, stdout=f, stderr=subprocess.STDOUT)
                    while proc.poll() is None:
                        peak = max(peak, c.rss(proc.pid, proc))
                        if peak > a.memory_mib*2**20 or time.monotonic()-start > a.timeout or available_memory() < 384*2**20:
                            status = ('memory_limit' if peak > a.memory_mib*2**20 else 'timeout'
                                      if time.monotonic()-start > a.timeout else 'memory_pressure')
                            proc.kill()
                            break
                        time.sleep(.1)
                    code = proc.wait()
            verdict = None
            if status == 'error' and code == 0:
                try:
                    verdict = roots(log.read_text(encoding='utf-8').replace('\r\n', '\n'), 1)
                    require(set(verdict) == {'FloquetConcreteLedger.concrete_if_remaining'}, 'root')
                    status = 'accepted'
                except ValueError:
                    status = 'axiom_rejected'
            result = dict(status=status, exit_code=code, seconds=round(time.monotonic()-start, 3),
                peak_working_set_bytes=peak, log_sha256=digest(log), roots=verdict)
            if status == 'accepted':
                result['olean_sha256'] = digest(attempt/'ConcretePartial32.olean')
            payload = dict(origin_commit=a.commit, binding=binding, result=result)
            (attempt/'receipt.json').write_bytes(canonical(c.sign(payload, key))+b'\n')
            require(status == 'accepted', 'partial compilation failed')
            attempt.rename(dest)
            print('ACCEPTED_PARTIAL', result['seconds'], peak, flush=True)

if __name__ == '__main__':
    main()
