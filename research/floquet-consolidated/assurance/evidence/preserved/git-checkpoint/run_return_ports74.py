"""Build or authenticate module-scoped ports of accepted analytical proofs."""
import argparse, hashlib, json, os, shutil, subprocess, sys, time, uuid
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from checkpoint65 import base, root, signed
from generate_return_ports72 import SPECS, render
from generate_sealed37 import chunk  # generator is separately bound
from generate_center_block22 import canonical, require, sha
from run_center_blocks22 import available_memory, roots
from run_sealed40 import CORE_TARGETS
import campaign as c
import build_analytic7 as planner

OUT = base/'ports72'
COMMIT = '13a039e54e4f9212be51fb728e23bde32a0bc20f'
MATH = '56a005855ea17e0b0958f73ec801ae140b0a1679'

def git(folder, *args):
    return subprocess.check_output(['git', *args], cwd=folder, text=True).strip()

def log(*args): print(time.strftime('%Y-%m-%dT%H:%M:%S'), *args, flush=True)

def node(folder, name):
    raw = (folder/'receipt.json').read_bytes(); d = signed(raw)
    b, r = d['binding'], d['result']
    require(r['status']=='accepted' and r['exit_code']==0 and
            c.digest(folder/(name+'.lean'))==b['source_sha256'] and
            c.digest(folder/'lean.log')==r['log_sha256'], 'invalid dependency '+name)
    artifacts = r.get('artifacts', {name+'.olean':r['olean_sha256']})
    for file, digest in artifacts.items():
        require(Path(file).name==file and c.digest(folder/file)==digest, 'artifact '+file)
    require(artifacts.get(name+'.olean')==r['olean_sha256'], 'olean '+name)
    return (name, sha(raw), r['olean_sha256']), r

def main():
    p=argparse.ArgumentParser();p.add_argument('--verify-only',action='store_true');a=p.parse_args()
    ml=base/'mathlib'; legacy=base/'port-prod36'; sealed=base/'sealed-run41/objects'
    require(git(root,'rev-parse','HEAD')==COMMIT and git(ml,'rev-parse','HEAD')==MATH and
            not git(root,'status','--porcelain','--untracked-files=no') and
            not git(ml,'status','--porcelain','--untracked-files=no'), 'pinned checkout')
    lean, tc=c.toolchain(shutil.which('lean'))
    require(tc['git']=='eb6cafb7290e8bd5f2937522d8d804f58f02bafc','Lean version')
    key=Ed25519PrivateKey.from_private_bytes((base/'private/signing.key').read_bytes())
    planner.TARGETS=CORE_TARGETS+('ShardedSimplicity',)
    names=[n for n,_,_ in planner.plan(root,COMMIT)]
    for n in ('SectionSimplicity','ConcreteLedger28'):
        if n not in names: names.append(n)
    deps=[]; dirs=[]
    for n in names:
        folder=legacy/n if (legacy/n).is_dir() else sealed/n
        item,_=node(folder,n);deps.append(item);dirs.append(folder)
    env={k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
    env.update(json.loads(subprocess.check_output(['lake','env',sys.executable,'-c',
        'import os,json;print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],cwd=ml,env=env,text=True)))
    mathpath=env.get('LEAN_PATH','')
    for origdir, orig, name, previous in SPECS:
        if name=='ReturnLedger72':
            for b in range(48):
                center=f'CenterBlock{b*50:04d}'
                folder=sealed/center
                item,_=node(folder,center);deps.append(item);dirs.append(folder)
        original=base/origdir/orig
        old, old_result=node(original,orig)
        raw=(original/(orig+'.lean')).read_bytes(); source=render(raw,previous)
        require(not c.FORBIDDEN.search(source),'forbidden source '+name)
        expected=old_result['roots']; binding=dict(commit=COMMIT,lean=tc,mathlib=MATH,module=name,
            runner_sha256=c.digest(Path(__file__)),generator_sha256=c.digest(base/'generate_return_ports72.py'),
            port_sha256=c.digest(base/'generate_sealed37.py'),original=list(old),original_source_sha256=sha(raw),
            source_sha256=sha(source.encode()),dependencies_sha256=sha(canonical(deps)),
            limits=dict(memory_mib=2400,timeout_seconds=1200),roots=list(expected))
        dest=OUT/'objects'/name
        if not dest.exists():
            require(not a.verify_only,'missing port '+name)
            while available_memory()<2784*2**20 or shutil.disk_usage(base).free<4*2**30:
                log('WAIT resources',name);time.sleep(90)
            tmp=OUT/'attempts'/(name+'-'+uuid.uuid4().hex);tmp.mkdir(parents=True)
            (tmp/(name+'.lean')).write_bytes(source.encode())
            def rel(p): return os.path.relpath(p,base)
            env['LEAN_PATH']=os.pathsep.join([rel(d) for d in dirs]+[mathpath])
            start=time.monotonic();peak=0;status='error'
            with (tmp/'lean.log').open('wb') as f:
                proc=subprocess.Popen([lean,'-j','1','-M','2400','-R',str(tmp),'-o',str(tmp/(name+'.olean')),str(tmp/(name+'.lean'))],cwd=base,env=env,stdout=f,stderr=subprocess.STDOUT)
                while proc.poll() is None:
                    peak=max(peak,c.rss(proc.pid,proc))
                    if peak>2400*2**20 or available_memory()<384*2**20 or time.monotonic()-start>1200:
                        status='memory_limit' if peak>2400*2**20 else 'memory_pressure' if available_memory()<384*2**20 else 'timeout'
                        proc.kill();break
                    time.sleep(.1)
                code=proc.wait()
            result=dict(status=status,exit_code=code,seconds=round(time.monotonic()-start,3),
                        peak_working_set_bytes=peak,log_sha256=c.digest(tmp/'lean.log'))
            if code==0:
                try:
                    actual=roots((tmp/'lean.log').read_text(encoding='utf-8').replace('\r\n','\n'),len(expected))
                    require(actual==expected,'axiom roots '+name)
                    arts={f.name:c.digest(f) for f in tmp.iterdir() if f.is_file() and f.name not in (name+'.lean','lean.log')}
                    result.update(status='accepted',roots=actual,artifacts=arts,olean_sha256=c.digest(tmp/(name+'.olean')))
                except (ValueError,OSError): result['status']='axiom_rejected'
            (tmp/'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding,result=result),key))+b'\n')
            log('PORT_RESULT',name,result['status'],'exit',code,'seconds',result['seconds'],'peak_MiB',round(peak/2**20))
            require(result['status']=='accepted','port failed; retained '+str(tmp))
            dest.parent.mkdir(parents=True,exist_ok=True);tmp.rename(dest)
        d=signed((dest/'receipt.json').read_bytes())
        prior72=c.digest(base/'run_return_ports72.py');prior73=c.digest(base/'run_return_ports73.py')
        require(prior72=='166bc6d044375dc2e7eca8ede8d7ffffe38acb3d6b5d7f614059a0966da4512d' and prior73=='8fbe0df9f23d2105423e163bc7b7c6e8cce970107403abedd2fee6c19523c643','prior port runner changed')
        old72=dict(binding,runner_sha256=prior72);old73=dict(binding,runner_sha256=prior73)
        require(d['binding'] in (binding,old72,old73) and (dest/(name+'.lean')).read_bytes()==source.encode(),'port binding '+name)
        item,result=node(dest,name);require(result['roots']==expected,'port roots '+name)
        deps.append(item);dirs.append(dest)
        log('VERIFIED_PORT',name)

if __name__=='__main__':
    from split_campaign15 import exclusive
    with exclusive(base/'ports72-lock'): main()
