"""One-time scheduled launch of analytical ports and final proof verification."""
import argparse, os, re, subprocess, sys, time
from datetime import datetime
from pathlib import Path
BASE=Path(__file__).resolve().parent

def log(*args):
    with (BASE/'closure73b-launch.log').open('a',encoding='utf-8') as f:
        print(datetime.now().isoformat(timespec='seconds'),*args,file=f,flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--task',required=True);p.add_argument('--git-dir',required=True);a=p.parse_args()
    if not re.fullmatch(r'Codex-Floquet-Guardian-[0-9a-f]{12}',a.task):raise SystemExit('Invalid task')
    os.chdir(BASE);env=os.environ.copy();env['PATH']=os.pathsep.join([str(Path.home()/'.elan/toolchains/leanprover--lean4---v4.35.0/bin'),str(Path.home()/'.elan/bin'),a.git_dir,str(Path(sys.executable).parent),env.get('PATH','')]); python=str(Path(sys.executable).with_name('python.exe'))
    def run(script,args=()):
        with (BASE/'closure73b-worker.log').open('ab',buffering=0) as f:
            return subprocess.run([python,'-B','-u',script,*args],env=env,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW).returncode
    log('ARMED')
    try:
        for retry in range(6):
            before=set((BASE/'ports72/attempts').glob('*'))
            log('BUILD analytical ports',retry)
            code=run('run_return_ports73.py')
            if code==0:break
            from checkpoint65 import signed
            failures=[]
            for d in set((BASE/'ports72/attempts').glob('*'))-before:
                receipt=d/'receipt.json'
                if receipt.is_file():failures.append(signed(receipt.read_bytes())['result']['status'])
            if not failures or any(s!='memory_pressure' for s in failures) or retry==5:raise RuntimeError('Port build failed '+str(failures))
            log('RETRY memory pressure');time.sleep(180)
        log('START final verification')
        code=run('watch73.py')
        if code:raise RuntimeError('Final watcher failed '+str(code))
        log('COMPLETE')
    except Exception as e:
        log('FAILED',type(e).__name__,str(e));raise
    finally:
        result=subprocess.run(['schtasks.exe','/Delete','/TN',a.task,'/F'],capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
        log('TASK cleanup',result.returncode)

if __name__=='__main__':main()
