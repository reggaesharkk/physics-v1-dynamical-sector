"""Kernel-check joint signed-cap continuity against the sealed Floquet core."""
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

sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

def main():
    p = argparse.ArgumentParser()
    for n in ('research','mathlib','objects','key-file','source','out','prior','prior-older'):
        p.add_argument('--'+n, type=Path, required=True)
    p.add_argument('--legacy-core', type=Path)
    p.add_argument('--commit', required=True)
    p.add_argument('--verify-only', action='store_true')
    a = p.parse_args()
    root, ml, objects, keyfile, source, out = (x.resolve() for x in
        (a.research,a.mathlib,a.objects,a.key_file,a.source,a.out))
    sys.path[:0] = [str(root),str(root/'evidence/extensions/sensitivity')]
    import campaign as c
    import build_analytic7 as planner
    from generate_center_block22 import canonical, require, sha
    from run_center_blocks22 import available_memory, roots
    from run_sealed40 import CORE_TARGETS
    require(not out.is_relative_to(root) and not keyfile.is_relative_to(out), 'paths')
    raw = source.read_bytes()
    require(not c.FORBIDDEN.search(raw.decode()), 'forbidden source')
    prior_dir = a.prior.resolve() / 'ReturnFloquet54'
    older_dir = a.prior_older.resolve() / 'SignedReturnJoint53b'
    cmd = [sys.executable, '-B', str(Path(__file__).with_name('run_return54.py')),
        '--research', str(root), '--mathlib', str(ml), '--objects', str(objects),
        '--key-file', str(keyfile), '--source', str(Path(__file__).with_name('ReturnFloquet54.lean')),
        '--prior', str(a.prior_older.resolve()), '--out', str(a.prior.resolve()),
        '--commit', a.commit, '--verify-only']
    if a.legacy_core: cmd += ['--legacy-core', str(a.legacy_core.resolve())]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    planner.TARGETS = CORE_TARGETS+('ShardedSimplicity',)
    plan = planner.plan(root,a.commit)
    dirs = [((a.legacy_core.resolve()/n) if a.legacy_core and (a.legacy_core.resolve()/n).is_dir()
             else objects/'objects'/n) for n,_,_ in plan]
    deps = [(n,c.digest(d/'receipt.json'),json.loads((d/'receipt.json').read_text())['payload']['result']['olean_sha256'])
            for (n,_,_),d in zip(plan,dirs,strict=True)]
    for name, folder in (('SignedReturnJoint53b', older_dir), ('ReturnFloquet54', prior_dir)):
        raw_receipt = (folder / 'receipt.json').read_bytes()
        result = json.loads(raw_receipt)['payload']['result']
        deps.append((name, sha(raw_receipt), result['olean_sha256']))
        dirs.append(folder)
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    lean, tc = c.toolchain(shutil.which('lean'))
    binding = dict(commit=a.commit,lean=tc,mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679',
        runner_sha256=c.digest(Path(__file__)),source_sha256=sha(raw),dependencies_sha256=sha(canonical(deps)),
        prior_runner_sha256=c.digest(Path(__file__).with_name('run_return54.py')),
        older_runner_sha256=c.digest(Path(__file__).with_name('run_return53b.py')),
        limits=dict(memory_mib=2000,timeout_seconds=300),roots=[
            'FloquetReturnData.center_crossing_residual_half',
            'FloquetReturnData.section_fixed_point_interior',
            'FloquetReturnData.returnOnSection_fixed_derivative',
            'FloquetReturnData.section_floquet_return_simple'])
    out.mkdir(parents=True,exist_ok=True)
    dest = out/'ReturnInterior55'
    def verify(folder):
        d=json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
        key.public_key().verify(c.un64(d['signature']),canonical(d['payload']))
        b,r=d['payload']['binding'],d['payload']['result']
        require(b==binding and r['status']=='accepted' and r['exit_code']==0 and
            c.digest(folder/'ReturnInterior55.lean')==sha(raw) and c.digest(folder/'lean.log')==r['log_sha256'] and
            c.digest(folder/'ReturnInterior55.olean')==r['olean_sha256'] and
            roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n','\n'),4)==r['roots'] and
            set(r['roots'])==set(binding['roots']), 'receipt')
        return r
    if dest.exists():
        print('VERIFIED_CONCRETE',json.dumps(verify(dest),sort_keys=True),flush=True)
        return
    require(not a.verify_only and available_memory() >= 2500*2**20, 'missing object or memory')
    tmp=out/('attempt-'+uuid.uuid4().hex)
    tmp.mkdir()
    (tmp/'ReturnInterior55.lean').write_bytes(raw)
    env={k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
    env.update(json.loads(subprocess.check_output(['lake','env',sys.executable,'-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=ml,env=env,text=True,encoding='utf-8')))
    env['LEAN_PATH']=os.pathsep.join([str(tmp)]+[str(d) for d in dirs]+[env.get('LEAN_PATH','')])
    start,peak,status=time.monotonic(),0,'error'
    with (tmp/'lean.log').open('wb') as log:
        proc=subprocess.Popen([lean,'-j','1','-M','2000','-R',str(tmp),'-o',
            str(tmp/'ReturnInterior55.olean'),str(tmp/'ReturnInterior55.lean')],
            cwd=ml,env=env,stdout=log,stderr=subprocess.STDOUT)
        while proc.poll() is None:
            peak=max(peak,c.rss(proc.pid,proc))
            if peak>2000*2**20 or available_memory()<1024*2**20 or time.monotonic()-start>300:
                status='memory_limit' if peak>2000*2**20 else 'memory_pressure' if available_memory()<1024*2**20 else 'timeout'
                proc.kill()
                break
            time.sleep(.1)
        code=proc.wait()
    r=dict(status=status,exit_code=code,seconds=round(time.monotonic()-start,3),
           peak_working_set_bytes=peak,log_sha256=c.digest(tmp/'lean.log'))
    if code==0:
        try:
            r['roots']=roots((tmp/'lean.log').read_text(encoding='utf-8').replace('\r\n','\n'),4)
            require(set(r['roots'])==set(binding['roots']),'root')
            r.update(status='accepted',olean_sha256=c.digest(tmp/'ReturnInterior55.olean'))
        except (ValueError,OSError):
            r['status']='axiom_rejected'
    (tmp/'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding,result=r),key))+b'\n')
    print('CONCRETE_RESULT',json.dumps(r,sort_keys=True),flush=True)
    if r['status']!='accepted':
        print((tmp/'lean.log').read_text(encoding='utf-8',errors='replace')[-5000:],flush=True)
        sys.exit(1)
    tmp.rename(dest)
    verify(dest)

if __name__=='__main__':
    main()
