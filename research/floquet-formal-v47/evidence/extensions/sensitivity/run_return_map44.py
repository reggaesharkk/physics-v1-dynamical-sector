"""Replay the canonical return-map derivative theorem on a verified core."""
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

SOURCE_SHA256 = '95e1ca9afe2f917bbc41e8676a8cdddc0b1dcbcd166ddf768459c9931693f59c'
ROOT = 'FloquetBridge.returnOnSection_hasFDerivAt'


def main():
    p = argparse.ArgumentParser()
    for n in ('research','mathlib','objects','source','key-file','out'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--legacy-core',type=Path)
    p.add_argument('--commit',required=True)
    p.add_argument('--verify-only',action='store_true')
    a = p.parse_args()
    root,ml,objects,source,keyfile,out = (x.resolve() for x in
        (a.research,a.mathlib,a.objects,a.source,a.key_file,a.out))
    sys.path[:0] = [str(root),str(root/'evidence/extensions/sensitivity')]
    import campaign as c
    import build_analytic7 as planner
    import generate_sealed37 as gen
    from run_sealed40 import CORE_TARGETS
    from run_center_blocks22 import available_memory, roots
    from generate_center_block22 import canonical, require, sha
    from split_campaign15 import exclusive
    require(not out.is_relative_to(root) and not out.is_relative_to(objects) and not keyfile.is_relative_to(out), 'paths')
    text = source.read_text(encoding='utf-8').replace('\r\n','\n')
    require(sha(text.encode()) == SOURCE_SHA256 and not c.FORBIDDEN.search(text), 'source statement')
    cmd = [sys.executable,'-B',str(Path(__file__).with_name('run_sealed40.py')),'--research',str(root),
        '--mathlib',str(ml),'--out',str(objects),'--key-file',str(keyfile),'--commit',a.commit,
        '--mode','core','--verify-only']
    if (objects/'local-public-key.json').exists(): cmd.append('--local-signer')
    if a.legacy_core: cmd += ['--legacy-core',str(a.legacy_core.resolve())]
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
    planner.TARGETS = CORE_TARGETS+('ShardedSimplicity',)
    plan = planner.plan(root,a.commit)
    dirs = [((a.legacy_core.resolve()/n) if a.legacy_core and (a.legacy_core.resolve()/n).is_dir()
            else objects/'objects'/n) for n,_,_ in plan]
    deps = [(n,c.digest(d/'receipt.json'),json.loads((d/'receipt.json').read_text())['payload']['result']['olean_sha256'])
            for (n,_,_),d in zip(plan,dirs,strict=True)]
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    lean,tc = c.toolchain(shutil.which('lean'))
    binding = dict(commit=a.commit,lean=tc,mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679',
        runner_sha256=c.digest(Path(__file__)),generator_sha256=c.digest(Path(gen.__file__)),source_sha256=SOURCE_SHA256,
        dependencies_sha256=sha(canonical(deps)),memory_mib=2400,timeout_seconds=900)
    out.mkdir(parents=True,exist_ok=True)
    dest = out/'ReturnMapBridge42'
    def verify(folder):
        doc = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
        key.public_key().verify(c.un64(doc['signature']),canonical(doc['payload']))
        b,r = doc['payload']['binding'],doc['payload']['result']
        require(b == binding and r['status'] == 'accepted' and r['exit_code'] == 0 and
            c.digest(folder/'ReturnMapBridge42.lean') == SOURCE_SHA256 and c.digest(folder/'lean.log') == r['log_sha256'] and
            c.digest(folder/'ReturnMapBridge42.olean') == r['olean_sha256'] and
            roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n','\n'),1) == r['roots'] and
            set(r['roots']) == {ROOT}, 'return-map receipt')
        return r
    with exclusive(out/'locks'):
        if dest.exists():
            print('VERIFIED_RETURN_MAP',json.dumps(verify(dest),sort_keys=True),flush=True)
            return
        require(not a.verify_only and available_memory() >= 2784*2**20, 'missing object or memory')
        tmp = out/('attempt-'+uuid.uuid4().hex)
        tmp.mkdir()
        (tmp/'ReturnMapBridge42.lean').write_bytes(text.encode())
        env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
        env.update(json.loads(subprocess.check_output(['lake','env',sys.executable,'-c',
            'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
            cwd=ml,env=env,text=True,encoding='utf-8')))
        env['LEAN_PATH'] = os.pathsep.join([str(tmp)]+[str(d) for d in dirs]+[env.get('LEAN_PATH','')])
        start,peak,status = time.monotonic(),0,'error'
        with (tmp/'lean.log').open('wb') as f:
            proc = subprocess.Popen([lean,'-j','1','-M','2400','-R',str(tmp),'-o',str(tmp/'ReturnMapBridge42.olean'),
                str(tmp/'ReturnMapBridge42.lean')],cwd=ml,env=env,stdout=f,stderr=subprocess.STDOUT)
            while proc.poll() is None:
                peak = max(peak,c.rss(proc.pid,proc))
                if peak > 2400*2**20 or available_memory() < 384*2**20 or time.monotonic()-start > 900:
                    status = 'memory_limit' if peak > 2400*2**20 else 'memory_pressure' if available_memory() < 384*2**20 else 'timeout'
                    proc.kill()
                    break
                time.sleep(.1)
            code = proc.wait()
        r = dict(status='accepted' if code == 0 else status,exit_code=code,seconds=round(time.monotonic()-start,3),
                 peak_working_set_bytes=peak,log_sha256=c.digest(tmp/'lean.log'))
        if code == 0:
            r.update(roots=roots((tmp/'lean.log').read_text(encoding='utf-8').replace('\r\n','\n'),1),
                     olean_sha256=c.digest(tmp/'ReturnMapBridge42.olean'))
        (tmp/'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding,result=r),key))+b'\n')
        require(code == 0 and set(r['roots']) == {ROOT}, 'return-map kernel failed')
        tmp.rename(dest)
        print('ACCEPTED_RETURN_MAP',json.dumps(verify(dest),sort_keys=True),flush=True)


if __name__ == '__main__':
    main()
