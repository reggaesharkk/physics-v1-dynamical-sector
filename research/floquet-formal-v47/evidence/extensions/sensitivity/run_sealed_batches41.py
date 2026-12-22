"""Run bounded, resumable Floquet proof batches against a pinned checkout.

The per-object runner authenticates every reused source, dependency and verdict.
Batch receipts are diagnostic and are never accepted as substitutes for objects.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
import uuid

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def main():
    p = argparse.ArgumentParser()
    for name in ('research','mathlib','out','key-file'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--commit',required=True)
    p.add_argument('--workers',type=int,default=1)
    p.add_argument('--legacy-core',type=Path)
    p.add_argument('--original-centers',type=Path)
    p.add_argument('--phase',choices=('all','core','centers','chunks','ledger','shards','final','verify'),default='all')
    a = p.parse_args()
    root,ml,out,keypath = (v.resolve() for v in (a.research,a.mathlib,a.out,a.key_file))
    def require(ok,msg):
        if not ok: raise ValueError(msg)
    require(1 <= a.workers <= 4 and not a.out.is_symlink() and not a.key_file.is_symlink() and
        not out.is_relative_to(root) and not keypath.is_relative_to(root) and not keypath.is_relative_to(out), 'paths or workers')
    require(a.phase == 'core' or a.original_centers is not None, 'original centers required')
    sys.path[:0] = [str(root),str(root/'evidence/extensions/sensitivity')]
    import campaign as c
    from generate_center_block22 import canonical, sha
    from run_center_blocks22 import available_memory
    lean,tc = c.toolchain(shutil.which('lean'))
    require(subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip() == a.commit and
        not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=root,text=True).strip(), 'checkout')
    require(a.phase == 'verify' or available_memory() >= 2784*2**20, 'available memory')
    if not keypath.exists():
        require(a.phase != 'verify' and not out.exists(), 'original signing key required')
        keypath.parent.mkdir(parents=True,exist_ok=True)
        raw = Ed25519PrivateKey.generate().private_bytes(serialization.Encoding.Raw,serialization.PrivateFormat.Raw,
                                                         serialization.NoEncryption())
        fd = os.open(keypath,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f: f.write(raw)
    key = Ed25519PrivateKey.from_private_bytes(keypath.read_bytes())
    pub = key.public_key()
    rawpub = pub.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
    blocks = [[i,i+6] for i in range(0,48,6)]
    script = Path(__file__).resolve()
    runner = script.with_name('run_sealed40.py')
    gen = script.with_name('generate_sealed37.py')
    plan = dict(commit=a.commit,lean=tc,mathlib='56a005855ea17e0b0958f73ec801ae140b0a1679',
        supervisor_sha256=c.digest(script),runner_sha256=c.digest(runner),generator_sha256=c.digest(gen),
        signer_sha256=sha(rawpub),memory_mib=2400,timeout_seconds=900,workers=a.workers,blocks=blocks,
        legacy_core=bool(a.legacy_core))
    out.mkdir(parents=True,exist_ok=True)
    planfile = out/'batch-plan.json'
    if planfile.exists():
        doc = json.loads(planfile.read_text(encoding='utf-8'))
        pub.verify(c.un64(doc['signature']),canonical(doc['payload']))
        require(doc['payload'] == plan, 'batch plan changed')
    else:
        require(a.phase != 'verify' and not any((out/'objects').glob('*/receipt.json')), 'missing batch plan')
        with planfile.open('xb') as f: f.write(canonical(c.sign(plan,key))+b'\n')
    logs = out/'batch-logs'
    logs.mkdir(exist_ok=True)
    common = [sys.executable,'-B',str(runner),'--research',str(root),'--mathlib',str(ml),'--out',str(out),
              '--key-file',str(keypath),'--commit',a.commit,'--local-signer']
    if a.legacy_core: common += ['--legacy-core',str(a.legacy_core.resolve())]
    if a.original_centers: common += ['--original-centers',str(a.original_centers.resolve())]

    def run(phase,start=None,stop=None,verify=False):
        tag = phase if start is None else f'{phase}-{start:04d}-{stop:04d}'
        ident = tag+'-'+uuid.uuid4().hex
        cmd = common+['--mode',phase]
        if start is not None: cmd += ['--start',str(start),'--stop',str(stop)]
        if verify: cmd += ['--verify-only']
        log = logs/(ident+'.log')
        start_time = time.monotonic()
        print('RUN_BATCH',tag,flush=True)
        with log.open('xb') as f:
            proc = subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,start_new_session=os.name != 'nt')
            try:
                while True:
                    try:
                        code = proc.wait(timeout=60)
                        break
                    except subprocess.TimeoutExpired:
                        objdir = out/'objects'
                        count = sum(1 for q in objdir.iterdir() if q.is_dir()) if objdir.exists() else 0
                        print('BATCH_PROGRESS',tag,'objects',count,flush=True)
            except BaseException:
                if proc.poll() is None:
                    if os.name != 'nt': os.killpg(proc.pid,signal.SIGTERM)
                    else: proc.terminate()
                    proc.wait()
                raise
        result = dict(plan_sha256=sha(canonical(plan)),phase=phase,start=start,stop=stop,verify_only=verify,
            exit_code=code,status='accepted' if code == 0 else 'failed',
            seconds=round(time.monotonic()-start_time,3),log_sha256=c.digest(log))
        with (logs/(ident+'.json')).open('xb') as f: f.write(canonical(c.sign(result,key))+b'\n')
        print('BATCH_RESULT',tag,result['status'],result['seconds'],flush=True)
        return code

    def parallel(phase):
        require(available_memory() >= (2784*a.workers+384)*2**20, 'insufficient memory for requested workers')
        ranges = [(lo*50,hi*50) if phase == 'chunks' else (lo,hi) for lo,hi in blocks]
        with ThreadPoolExecutor(max_workers=a.workers) as pool:
            codes = list(pool.map(lambda x: run(phase,*x),ranges))
        require(not any(codes), 'failed '+phase+' batches')

    phases = ('core','centers','chunks','ledger','shards','final') if a.phase == 'all' else (a.phase,)
    for phase in phases:
        if phase in ('chunks','shards'):
            parallel(phase)
        else:
            require(run('final' if phase == 'verify' else phase,verify=phase == 'verify') == 0, 'failed '+phase)


if __name__ == '__main__':
    main()
