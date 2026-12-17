"""Verify and seal the section-attraction and ODE correspondence lemmas."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
import base64


def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'objects', 'key-file', 'out', 'prior', 'prior-54',
              'prior-53', 'ledger', 'centers'):
        p.add_argument('--' + n, type=Path, required=True)
    p.add_argument('--legacy-core', type=Path)
    p.add_argument('--commit', required=True)
    p.add_argument('--verify-only', action='store_true')
    a = p.parse_args()
    root, ml, so, out, keyfile = (x.resolve() for x in
        (a.research, a.mathlib, a.objects, a.out, a.key_file))
    here = Path(__file__).resolve().parent
    sys.path[:0] = [str(root), str(root / 'evidence/extensions/sensitivity')]
    import campaign as c
    import build_analytic7 as planner
    from generate_center_block22 import canonical, require, sha
    from run_center_blocks22 import available_memory, roots
    from run_sealed40 import CORE_TARGETS

    require(not out.is_relative_to(root) and not keyfile.is_relative_to(root) and
            not keyfile.is_relative_to(out), 'private paths')
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    policy = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text())['public_key'], validate=True))
    legacy = ['--legacy-core', a.legacy_core.resolve()] if a.legacy_core else []
    cmd = [sys.executable, '-B', str(here / 'run_ledger57.py'), '--research', root, '--mathlib', ml,
        '--objects', so, '--key-file', keyfile, '--source', here / 'ReturnLedger56.lean',
        '--out', a.ledger.resolve(), '--prior', a.prior.resolve(), '--prior-54', a.prior_54.resolve(),
        '--prior-53', a.prior_53.resolve(), '--centers', a.centers.resolve(), '--commit', a.commit,
        '--verify-only', *legacy]
    subprocess.run(list(map(str, cmd)), check=True, stdout=subprocess.DEVNULL)
    lean, tc = c.toolchain(shutil.which('lean'))
    require(tc['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc', 'Lean')
    planner.TARGETS = CORE_TARGETS + ('ShardedSimplicity',)
    plan = planner.plan(root, a.commit)
    dirs, deps = [], []

    def add(folder, name, verifier):
        raw = (folder / 'receipt.json').read_bytes()
        d = json.loads(raw); require(set(d) == {'payload', 'signature'}, 'receipt shape')
        verifier.verify(c.un64(d['signature']), canonical(d['payload']))
        b, r = d['payload']['binding'], d['payload']['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0 and
            c.digest(folder / (name + '.lean')) == b['source_sha256'] and
            c.digest(folder / 'lean.log') == r['log_sha256'] and
            c.digest(folder / (name + '.olean')) == r['olean_sha256'], 'dependency ' + name)
        dirs.append(folder); deps.append((name, sha(raw), r['olean_sha256']))

    for name, _, _ in plan:
        old = a.legacy_core.resolve() / name if a.legacy_core else None
        add(old if old and old.is_dir() else so / 'objects' / name, name,
            policy if old and old.is_dir() else key.public_key())
    add(so / 'objects/ConcreteLedger28', 'ConcreteLedger28', key.public_key())
    for folder, name in ((a.prior_53, 'SignedReturnJoint53b'), (a.prior_54, 'ReturnFloquet54'),
                         (a.prior, 'ReturnInterior55'), (a.ledger, 'ReturnLedger56')):
        add(folder.resolve() / name, name, key.public_key())
    for k in range(48):
        name = f'CenterBlock{k*50:04d}'; add(so / 'objects' / name, name, key.public_key())

    out.mkdir(parents=True, exist_ok=True)
    env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
    env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=ml, env=env, text=True, encoding='utf-8')))

    for name, expected in (('SectionAttraction60', ['FloquetReturnData.section_return_attracts']),
                            ('AttractionLedger61', ['FloquetReturnData.validated_section_attracts']),
                            ('AttractionShards62', ['FloquetReturnData.sharded_section_attracts',
                                                    'FloquetConcreteLedger.concrete_attraction_if_steps'])):
        source = (here / (name + '.lean')).read_bytes()
        require(not c.FORBIDDEN.search(source.decode()), 'forbidden source')
        binding = dict(commit=a.commit, lean=tc, mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679',
            runner_sha256=c.digest(Path(__file__)), prior_runner_sha256=c.digest(here / 'run_ledger57.py'),
            module=name, source_sha256=sha(source), dependencies_sha256=sha(canonical(deps)),
            roots=expected, memory_mib=2400, timeout_seconds=600)
        dest = out / name

        def verify(folder):
            d = json.loads((folder / 'receipt.json').read_bytes())
            key.public_key().verify(c.un64(d['signature']), canonical(d['payload']))
            b, r = d['payload']['binding'], d['payload']['result']
            require(b == binding and r['status'] == 'accepted' and r['exit_code'] == 0 and
                c.digest(folder / (name + '.lean')) == sha(source) and
                c.digest(folder / 'lean.log') == r['log_sha256'] and
                c.digest(folder / (name + '.olean')) == r['olean_sha256'] and
                roots((folder / 'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected)) == r['roots'] and
                set(r['roots']) == set(expected), 'sealed object ' + name)
            return raw_receipt(folder), r['olean_sha256']

        def raw_receipt(folder):
            return c.digest(folder / 'receipt.json')

        if not dest.exists():
            require(not a.verify_only and available_memory() >= 2784*2**20, 'missing object or memory')
            tmp = out / ('attempt-' + uuid.uuid4().hex); tmp.mkdir()
            (tmp / (name + '.lean')).write_bytes(source)
            local = env.copy()
            local['LEAN_PATH'] = os.pathsep.join([str(tmp)] + [os.path.relpath(d, ml) for d in dirs] +
                                                [env.get('LEAN_PATH', '')])
            require(os.name != 'nt' or len(local['LEAN_PATH']) < 32760, 'search path')
            start, peak, status = time.monotonic(), 0, 'error'
            with (tmp / 'lean.log').open('wb') as log:
                proc = subprocess.Popen([lean, '-j', '1', '-M', '2400', '-R', str(tmp), '-o',
                    str(tmp / (name + '.olean')), str(tmp / (name + '.lean'))], cwd=ml, env=local,
                    stdout=log, stderr=subprocess.STDOUT)
                while proc.poll() is None:
                    peak = max(peak, c.rss(proc.pid, proc))
                    if peak > 2400*2**20 or available_memory() < 384*2**20 or time.monotonic()-start > 600:
                        status = 'memory_limit' if peak > 2400*2**20 else 'memory_pressure' if available_memory() < 384*2**20 else 'timeout'
                        proc.kill(); break
                    time.sleep(.1)
                code = proc.wait()
            r = dict(status=status, exit_code=code, seconds=round(time.monotonic()-start, 3),
                     peak_working_set_bytes=peak, log_sha256=c.digest(tmp / 'lean.log'))
            if code == 0 and status == 'error':
                try:
                    verdict = roots((tmp / 'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected))
                    require(set(verdict) == set(expected), 'root')
                    r.update(status='accepted', roots=verdict, olean_sha256=c.digest(tmp / (name + '.olean')))
                except (ValueError, OSError): r['status'] = 'axiom_rejected'
            (tmp / 'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding, result=r), key)) + b'\n')
            require(r['status'] == 'accepted', 'build failed ' + name + ' ' + r['status'])
            tmp.rename(dest)
        receipt, olean = verify(dest)
        dirs.append(dest); deps.append((name, receipt, olean))
        print('VERIFIED_ATTRACTION', name, receipt, flush=True)


if __name__ == '__main__': main()
