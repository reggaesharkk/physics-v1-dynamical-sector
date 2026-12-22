"""Check a two-row public shard and its private-import boundary."""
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

import generate_sealed37 as gen


def main():
    p = argparse.ArgumentParser()
    for n in ('research','mathlib','objects','centers','key-file','out'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--legacy-core',type=Path)
    p.add_argument('--commit',required=True)
    p.add_argument('--first',type=int,default=176)
    a = p.parse_args()
    root,ml,objects,centers,keyfile,out = (x.resolve() for x in
        (a.research,a.mathlib,a.objects,a.centers,a.key_file,a.out))
    sys.path[:0] = [str(root),str(root/'evidence/extensions/sensitivity')]
    import campaign as c
    import build_analytic7 as planner
    from run_center_blocks22 import available_memory, roots
    from run_sealed40 import CORE_TARGETS
    from generate_center_block22 import canonical, require, sha
    require(not out.is_relative_to(root) and not keyfile.is_relative_to(out) and not out.exists(), 'new output required')
    cmd = [sys.executable,'-B',str(Path(__file__).with_name('run_sealed40.py')),'--research',str(root),
        '--mathlib',str(ml),'--out',str(objects),'--original-centers',str(centers),'--key-file',str(keyfile),
        '--commit',a.commit,'--mode','chunks','--start',str(a.first),'--stop',str(a.first+2),'--verify-only']
    if (objects/'local-public-key.json').exists(): cmd.append('--local-signer')
    if a.legacy_core: cmd += ['--legacy-core',str(a.legacy_core.resolve())]
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
    planner.TARGETS = CORE_TARGETS+('ShardedSimplicity',)
    plan = planner.plan(root,a.commit)
    core = [((a.legacy_core.resolve()/n) if a.legacy_core and (a.legacy_core.resolve()/n).is_dir()
             else objects/'objects'/n) for n,_,_ in plan]
    block = f'{a.first//50*50:04d}'
    center = objects/'objects'/('CenterBlock'+block)
    chunk = objects/'objects'/f'Chunk{a.first:04d}'
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    lean,tc = c.toolchain(shutil.which('lean'))
    env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
    env.update(json.loads(subprocess.check_output(['lake','env',sys.executable,'-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=ml,env=env,text=True,encoding='utf-8')))
    out.mkdir(parents=True)
    ns = f'FloquetRealShard.B{a.first:04d}.certs'
    deps = core+[center,chunk]
    for name,text,expected in [('RealSlice43',gen.shard(a.first,2),[ns]),
                               ('Probe43',f'module\nimport RealSlice43\n#print axioms {ns}\n',[ns])]:
        bound_deps = deps if name == 'RealSlice43' else deps+[out/'RealSlice43']
        dependency_hash = sha(canonical([(f.name,c.digest(f/'receipt.json')) for f in bound_deps]))
        folder = out/name
        folder.mkdir()
        (folder/(name+'.lean')).write_text(text,encoding='utf-8',newline='\n')
        search = [folder]+(deps if name == 'RealSlice43' else [out/'RealSlice43']+core+[center])
        local = dict(env,LEAN_PATH=os.pathsep.join([str(x) for x in search]+[env.get('LEAN_PATH','')]))
        require(available_memory() >= 2784*2**20,'available memory')
        start,peak,status = time.monotonic(),0,'error'
        with (folder/'lean.log').open('wb') as f:
            proc = subprocess.Popen([lean,'-j','1','-M','2400','-R',str(folder),'-o',str(folder/(name+'.olean')),
                str(folder/(name+'.lean'))],cwd=ml,env=local,stdout=f,stderr=subprocess.STDOUT)
            while proc.poll() is None:
                peak = max(peak,c.rss(proc.pid,proc))
                if peak > 2400*2**20 or available_memory() < 384*2**20 or time.monotonic()-start > 900:
                    status = 'memory_limit' if peak > 2400*2**20 else 'memory_pressure' if available_memory() < 384*2**20 else 'timeout'
                    proc.kill()
                    break
                time.sleep(.1)
            code = proc.wait()
        log = (folder/'lean.log').read_text(encoding='utf-8',errors='replace').replace('\r\n','\n')
        result = dict(status='accepted' if code == 0 else status,exit_code=code,seconds=round(time.monotonic()-start,3),
            peak_working_set_bytes=peak,log_sha256=c.digest(folder/'lean.log'))
        if code == 0:
            result['roots'] = roots(log,1)
            require(set(result['roots']) == set(expected),'roots')
            result['olean_sha256'] = c.digest(folder/(name+'.olean'))
        binding = dict(commit=a.commit,lean=tc,mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679',
            runner_sha256=c.digest(Path(__file__)),generator_sha256=c.digest(Path(gen.__file__)),
            source_sha256=sha(text.encode()),dependencies_sha256=dependency_hash,
            first=a.first,limits=dict(seconds=900,memory_mib=2400))
        (folder/'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding,result=result),key))+b'\n')
        print('SLICE_RESULT',name,json.dumps(result,sort_keys=True),flush=True)
        if code:
            print(log[-3500:],flush=True)
            sys.exit(1)


if __name__ == '__main__':
    main()
