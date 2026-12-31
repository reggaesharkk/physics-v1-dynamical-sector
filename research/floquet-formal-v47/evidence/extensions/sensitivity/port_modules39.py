"""Resume the module-system port while preserving earlier signed modules.

The original sources are read from a pinned clean checkout. Every transformed
module is checked by Lean and signed before it can be resumed. The port is
separate from, and never modifies, the historical source or certificates.
"""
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


def port(source):
    lines = source.splitlines()
    imports = [i for i, line in enumerate(lines) if re.match(r'^import\s+', line)]
    for i in imports:
        lines[i] = 'public '+lines[i]
    position = imports[-1]+1 if imports else 0
    lines[position:position] = ['', '@[expose] public section', '']
    return 'module\n'+'\n'.join(lines)+'\nend\n'


def promote_private_definitions(source, name):
    # Private names cannot occur in public declaration types. Give each such
    # definition a module-specific public name, preserving its exact body.
    pattern = r'(?m)^private ((?:noncomputable )?def) ([A-Za-z_][A-Za-z_0-9\']*)'
    names = [(m.group(1), m.group(2)) for m in re.finditer(pattern, source)]
    for kind, old in names:
        new = 'ported'+name+'_'+old
        source = re.sub(r"(?<![\w'])"+re.escape(old)+r"(?![\w'])", new, source)
        source = source.replace('private '+kind+' '+new, kind+' '+new)
    return source


def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'out', 'key-file'):
        p.add_argument('--'+n, type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--limit', type=int, default=90)
    p.add_argument('--promote', action='append', default=[])
    a = p.parse_args()
    root, ml, out, keyfile = (x.resolve() for x in (a.research, a.mathlib, a.out, a.key_file))
    sens = root/'evidence/extensions/sensitivity'
    sys.path[:0] = [str(root), str(sens)]
    import campaign as c
    import build_analytic7 as planner
    from generate_center_block22 import canonical, require, sha
    from run_center_blocks22 import LEAN, MATHLIB, available_memory, roots
    def git(path, *args):
        return subprocess.check_output(['git', *args], cwd=path, text=True, encoding='utf-8').strip()
    require(git(root, 'rev-parse', 'HEAD') == a.commit and not git(root, 'status', '--porcelain', '--untracked-files=no') and
            git(ml, 'rev-parse', 'HEAD') == MATHLIB and not git(ml, 'status', '--porcelain', '--untracked-files=no') and
            not out.is_relative_to(root) and not keyfile.is_relative_to(root) and not keyfile.is_relative_to(out), 'pinned inputs')
    lean, tc = c.toolchain(shutil.which('lean'))
    require(tc['git'] == LEAN, 'Lean')
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    pub = key.public_key()
    policy = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    require(pub.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw) ==
            policy.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw), 'policy key')
    planner.TARGETS = ('PointCenters', 'AffineInteger', 'CanonicalWallFlow', 'WallVariationExistence',
                       'WallTubeExistence', 'StepBinding', 'InflatedInteger')
    plan = planner.plan(root, a.commit)
    require(0 < a.limit <= len(plan), 'limit')
    legacy_runner = Path(__file__).with_name('port_modules36.py')
    require(c.digest(legacy_runner) == '8e27cd5e0684fdad537f995469503b6c5103e7b49c033559a541b9b3cdd53a60', 'legacy runner')
    require(set(a.promote) <= {n for n,_,_ in plan}, 'unknown promotion')
    identity = dict(commit=a.commit, lean=tc, mathlib=MATHLIB, runner_sha256=c.digest(Path(__file__)),
                    legacy_transform_sha256=c.digest(legacy_runner),
                    plan_sha256=sha(canonical([(n, c.digest(path)) for n,path,_ in plan])),
                    memory_mib=2400, timeout_seconds=900)
    out.mkdir(parents=True, exist_ok=True)
    env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
    env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=ml, env=env, text=True, encoding='utf-8')))
    prior = []
    for name, path, source in plan[:a.limit]:
        transformed = port(source)
        if name in a.promote:
            transformed = promote_private_definitions(transformed, name)
        data = transformed.encode()
        binding = dict(identity=identity, module=name, original_sha256=c.digest(path), source_sha256=sha(data),
                       prior_sha256=sha(canonical(prior)))
        folder = out/name
        if folder.exists():
            doc = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
            pub.verify(c.un64(doc['signature']), canonical(doc['payload']))
            r = doc['payload']['result']
            old_identity = {k:v for k,v in identity.items() if k != 'legacy_transform_sha256'}
            old_identity['runner_sha256'] = c.digest(legacy_runner)
            old_binding = dict(binding, identity=old_identity)
            require(doc['payload']['binding'] in (binding, old_binding) and r['status'] == 'accepted' and r['exit_code'] == 0 and
                    c.digest(folder/(name+'.lean')) == sha(data) and c.digest(folder/(name+'.olean')) == r['olean_sha256'] and
                    all(c.digest(folder/f) == h for f,h in r['artifacts'].items()) and
                    c.digest(folder/'lean.log') == r['log_sha256'] and
                    roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n','\n'),
                          source.count('#print axioms ')) == r['roots'], 'invalid resume '+name)
            print('VERIFIED_PORT', name, flush=True)
        else:
            attempt = out/('attempt-'+uuid.uuid4().hex)
            attempt.mkdir()
            (attempt/(name+'.lean')).write_bytes(data)
            local = env.copy()
            local['LEAN_PATH'] = os.pathsep.join([str(out/n) for n,_ in prior]+[str(attempt), env.get('LEAN_PATH','')])
            start, peak, status = time.monotonic(), 0, 'error'
            with (attempt/'lean.log').open('wb') as log:
                require(available_memory() >= 2784*2**20, 'available memory')
                proc = subprocess.Popen([lean, '-j', '1', '-M', '2400', '-R', str(attempt), '-o',
                    str(attempt/(name+'.olean')), str(attempt/(name+'.lean'))], cwd=ml, env=local,
                    stdout=log, stderr=subprocess.STDOUT)
                while proc.poll() is None:
                    peak = max(peak, c.rss(proc.pid, proc))
                    if peak > 2400*2**20 or available_memory() < 384*2**20 or time.monotonic()-start > 900:
                        status = ('memory_limit' if peak > 2400*2**20 else
                                  'memory_pressure' if available_memory() < 384*2**20 else 'timeout')
                        proc.kill()
                        break
                    time.sleep(.1)
                code = proc.wait()
            text = (attempt/'lean.log').read_text(encoding='utf-8', errors='replace').replace('\r\n','\n')
            r = dict(status='accepted' if code == 0 else status, exit_code=code,
                     seconds=round(time.monotonic()-start, 3), peak_working_set_bytes=peak,
                     log_sha256=c.digest(attempt/'lean.log'))
            if code == 0:
                artifacts = {p.name:c.digest(p) for p in sorted(attempt.iterdir())
                             if p.is_file() and p.name not in (name+'.lean', 'lean.log')}
                r.update(roots=roots(text, source.count('#print axioms ')), olean_sha256=c.digest(attempt/(name+'.olean')),
                         artifacts=artifacts)
            (attempt/'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding, result=r), key))+b'\n')
            require(code == 0, 'port failed '+name+' '+text[-2000:])
            attempt.rename(folder)
            print('ACCEPTED_PORT', name, r['seconds'], peak, flush=True)
        prior.append((name, r['olean_sha256']))
    print('PORT_PREFIX', len(prior), 'of', len(plan), flush=True)


if __name__ == '__main__':
    main()
