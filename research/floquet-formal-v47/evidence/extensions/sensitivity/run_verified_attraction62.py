"""Seal the unconditional attracting-return theorem after full certificate verification."""
import argparse
import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
import generate_verified_attraction62 as generator
import generate_wide50 as wide


def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'sealed', 'wide', 'centers', 'key-file', 'out', 'return-53',
              'return-54', 'return-55', 'ledger', 'attraction', 'prior-final'):
        p.add_argument('--' + n, type=Path, required=True)
    p.add_argument('--legacy-core', type=Path)
    p.add_argument('--commit', required=True)
    p.add_argument('--verify-only', action='store_true')
    a = p.parse_args()
    root, ml, out, keyfile = (x.resolve() for x in (a.research, a.mathlib, a.out, a.key_file))
    here = Path(__file__).resolve().parent
    sys.path[:0] = [str(root), str(root / 'evidence/extensions/sensitivity')]
    import campaign as c
    import build_analytic7 as planner
    from generate_center_block22 import canonical, require, sha
    from run_center_blocks22 import available_memory, roots
    from run_sealed40 import CORE_TARGETS
    from split_campaign15 import exclusive
    require(not out.is_relative_to(root) and not keyfile.is_relative_to(root) and
            not keyfile.is_relative_to(out), 'private paths')
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    policy = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text())['public_key'], validate=True))
    legacy = ['--legacy-core', a.legacy_core.resolve()] if a.legacy_core else []
    common = ['--research', root, '--mathlib', ml, '--commit', a.commit, '--key-file', keyfile]
    def run(script, args):
        subprocess.run([sys.executable, '-B', str(here / script), *map(str, args)],
                       check=True, stdout=subprocess.DEVNULL)
    run('run_verified_return57.py', common + legacy + ['--sealed', a.sealed, '--wide', a.wide,
        '--centers', a.centers, '--out', a.prior_final, '--return-53', a.return_53,
        '--return-54', a.return_54, '--return-55', a.return_55, '--ledger', a.ledger, '--verify-only'])
    run('run_attraction61.py', common + legacy + ['--objects', a.sealed, '--centers', a.centers,
        '--out', a.attraction, '--prior-53', a.return_53, '--prior-54', a.return_54,
        '--prior', a.return_55, '--ledger', a.ledger, '--verify-only'])
    lean, tc = c.toolchain(shutil.which('lean'))
    require(tc['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc', 'Lean')

    # The two independent runners above verify source, statement, dependency and
    # artifact bindings. Bind their exact immutable receipts into this final node.
    dirs, deps, names = [], [], set()
    def add(folder, name, pub=None):
        folder = folder.resolve(); raw = (folder / 'receipt.json').read_bytes()
        d = json.loads(raw); require(set(d) == {'payload', 'signature'}, 'receipt shape')
        (pub or key.public_key()).verify(c.un64(d['signature']), canonical(d['payload']))
        b, r = d['payload']['binding'], d['payload']['result']
        require(name not in names and r['status'] == 'accepted' and r['exit_code'] == 0 and
            c.digest(folder / (name + '.lean')) == b['source_sha256'] and
            c.digest(folder / 'lean.log') == r['log_sha256'], 'dependency ' + name)
        names.add(name); dirs.append(folder); deps.append((name, sha(raw), r['olean_sha256']))

    planner.TARGETS = CORE_TARGETS + ('ShardedSimplicity',)
    for name, _, _ in planner.plan(root, a.commit):
        old = a.legacy_core.resolve() / name if a.legacy_core else None
        add(old if old and old.is_dir() else a.sealed / 'objects' / name, name,
            policy if old and old.is_dir() else None)
    for k in range(48):
        name = f'CenterBlock{k*50:04d}'; add(a.sealed / 'objects' / name, name)
    add(a.sealed / 'objects/ConcreteLedger28', 'ConcreteLedger28')
    for folder, name in ((a.return_53, 'SignedReturnJoint53b'), (a.return_54, 'ReturnFloquet54'),
                         (a.return_55, 'ReturnInterior55'), (a.ledger, 'ReturnLedger56')):
        add(folder / name, name)
    for k in range(0, 250, 2):
        name = f'Chunk{k:04d}'; add(a.sealed / 'objects' / name, name)
    for k in range(5):
        name = f'RealShard{k*50:04d}'; add(a.sealed / 'objects' / name, name)
    for b in range(5, 48):
        for k in wide.starts(b):
            name = f'WideChunk{k:04d}'; add(a.wide / 'objects' / name, name)
        name = f'WideShard{b*50:04d}'; add(a.wide / 'objects' / name, name)
    for g in range(12):
        name = f'CertGroup{g*200:04d}'; add(a.prior_final / 'groups' / name, name)
    add(a.prior_final / 'VerifiedReturn57', 'VerifiedReturn57')
    for name in ('SectionAttraction60', 'AttractionLedger61', 'AttractionShards62'):
        add(a.attraction / name, name)

    source = generator.final(); require(not c.FORBIDDEN.search(source), 'forbidden source')
    binding = dict(commit=a.commit, lean=tc, mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679',
        runner_sha256=c.digest(Path(__file__)), generator_sha256=c.digest(Path(generator.__file__)),
        prior_runner_sha256=c.digest(here / 'run_verified_return57.py'),
        prior_generator_sha256=c.digest(here / 'generate_verified_return57.py'),
        attraction_runner_sha256=c.digest(here / 'run_attraction61.py'),
        source_sha256=sha(source.encode()), dependencies_sha256=sha(canonical(deps)),
        roots=['FloquetConcreteLedger.verified_floquet_attraction'], memory_mib=2400, timeout_seconds=1200)
    out.mkdir(parents=True, exist_ok=True); dest = out / 'VerifiedAttraction62'
    def verify():
        d = json.loads((dest / 'receipt.json').read_bytes())
        key.public_key().verify(c.un64(d['signature']), canonical(d['payload']))
        b, r = d['payload']['binding'], d['payload']['result']
        require(b == binding and r['status'] == 'accepted' and r['exit_code'] == 0 and
            c.digest(dest / 'VerifiedAttraction62.lean') == binding['source_sha256'] and
            c.digest(dest / 'lean.log') == r['log_sha256'] and
            c.digest(dest / 'VerifiedAttraction62.olean') == r['olean_sha256'] and
            roots((dest / 'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), 1) == r['roots'] and
            set(r['roots']) == set(binding['roots']), 'final receipt')
        print('VERIFIED_ATTRACTION', json.dumps(r, sort_keys=True), flush=True)
    with exclusive(out / 'locks/VerifiedAttraction62'):
        if dest.exists(): verify(); return
        require(not a.verify_only and available_memory() >= 2784*2**20, 'missing final or memory')
        tmp = out / ('attempt-' + uuid.uuid4().hex); tmp.mkdir()
        (tmp / 'VerifiedAttraction62.lean').write_bytes(source.encode())
        env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
        env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
            'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
            cwd=ml, env=env, text=True, encoding='utf-8')))
        def relative(d):
            try: return os.path.relpath(d, out.parent)
            except ValueError: return str(d)
        env['LEAN_PATH'] = os.pathsep.join([relative(d) for d in dirs] + [env.get('LEAN_PATH', '')])
        require(os.name != 'nt' or len(env['LEAN_PATH']) < 32760, 'search path')
        start, peak, status = time.monotonic(), 0, 'error'
        with (tmp / 'lean.log').open('wb') as log:
            proc = subprocess.Popen([lean, '-j', '1', '-M', '2400', '-R', str(tmp), '-o',
                str(tmp / 'VerifiedAttraction62.olean'), str(tmp / 'VerifiedAttraction62.lean')],
                cwd=out.parent, env=env, stdout=log, stderr=subprocess.STDOUT)
            while proc.poll() is None:
                peak = max(peak, c.rss(proc.pid, proc))
                if peak > 2400*2**20 or available_memory() < 384*2**20 or time.monotonic()-start > 1200:
                    status = 'memory_limit' if peak > 2400*2**20 else 'memory_pressure' if available_memory() < 384*2**20 else 'timeout'
                    proc.kill(); break
                time.sleep(.1)
            code = proc.wait()
        r = dict(status=status, exit_code=code, seconds=round(time.monotonic()-start, 3),
                 peak_working_set_bytes=peak, log_sha256=c.digest(tmp / 'lean.log'))
        if code == 0 and status == 'error':
            try:
                verdict = roots((tmp / 'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), 1)
                require(set(verdict) == set(binding['roots']), 'root')
                r.update(status='accepted', roots=verdict, olean_sha256=c.digest(tmp / 'VerifiedAttraction62.olean'))
            except (ValueError, OSError): r['status'] = 'axiom_rejected'
        (tmp / 'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding, result=r), key)) + b'\n')
        require(r['status'] == 'accepted', 'final failed; signed attempt retained')
        tmp.rename(dest); verify()


if __name__ == '__main__': main()
