"""Exercise resume rejection on disposable copies of a verified two-row object."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(obj): return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def require(ok,msg):
    if not ok: raise ValueError(msg)


def main():
    p=argparse.ArgumentParser()
    for n in ('research','mathlib','objects','centers','key-file','report'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--legacy-core',type=Path)
    p.add_argument('--commit',required=True)
    a=p.parse_args()
    root,ml,objects,centers,keyfile,report=(x.resolve() for x in
        (a.research,a.mathlib,a.objects,a.centers,a.key_file,a.report))
    require(not report.exists() and not report.is_relative_to(root) and not keyfile.is_relative_to(root),'output')
    key=Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    sys.path[:0]=[str(Path(__file__).resolve().parent),str(root),str(root/'evidence/extensions/sensitivity')]
    import generate_sealed37 as gen
    from generate_chunk33 import render
    from campaign import sign
    runner=Path(__file__).with_name('run_sealed40.py')
    def check(out):
        cmd=[sys.executable,'-B',str(runner),'--research',str(root),'--mathlib',str(ml),'--out',str(out),
             '--original-centers',str(centers),'--key-file',str(keyfile),'--commit',a.commit,
             '--mode','chunks','--start','176','--stop','178','--verify-only']
        if (out/'local-public-key.json').exists(): cmd.append('--local-signer')
        if a.legacy_core: cmd+=['--legacy-core',str(a.legacy_core.resolve())]
        return subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode
    require(check(objects)==0,'baseline verification')
    results={'baseline':True}
    for case in ('forged_signature','duplicate_index','altered_data','weakened_statement','missing_object'):
        with tempfile.TemporaryDirectory(prefix='floquet-rejection-') as temp:
            dest=Path(temp)/'copy'
            dest.mkdir()
            shutil.copytree(objects/'objects',dest/'objects')
            for n in ('local-public-key.json','original-centers-audit.json'):
                if (objects/n).exists(): shutil.copyfile(objects/n,dest/n)
            folder=dest/'objects/Chunk0176'
            receipt=folder/'receipt.json'
            doc=json.loads(receipt.read_text(encoding='utf-8'))
            if case=='forged_signature':
                sig=bytearray(base64.b64decode(doc['signature'])); sig[0]^=1
                doc['signature']=base64.b64encode(sig).decode()
            elif case=='duplicate_index':
                doc['payload']['binding']['inputs']['rows'][1]['index']=176
                doc=sign(doc['payload'],key)
            elif case=='altered_data':
                doc['payload']['binding']['inputs']['rows'][0]['source_sha256']='0'*64
                doc=sign(doc['payload'],key)
            elif case=='weakened_statement':
                f=folder/'Chunk0176.lean'; text=f.read_text(encoding='utf-8')
                changed=text.replace('def certificate_0176 : StepCertificate','def certificate_0176 : True',1)
                require(changed!=text,'statement boundary')
                f.write_text(changed,encoding='utf-8',newline='\n')
                doc['payload']['binding']['source_sha256']=sha(changed.encode())
                doc=sign(doc['payload'],key)
            elif case=='missing_object':
                folder.rename(dest/'quarantined-chunk')
            if case!='missing_object': receipt.write_bytes(canonical(doc)+b'\n')
            results[case]=check(dest)!=0
            require(results[case],'accepted '+case)
    for first,count in ((177,2),(176,0),(2398,4),(49,2)):
        try: gen.shard(first,count)
        except ValueError: continue
        raise ValueError('invalid shard accepted')
    results['invalid_shard_ranges']=True
    try: render(176,[],root/'evidence/extensions/sensitivity')
    except ValueError: results['missing_rows']=True
    else: raise ValueError('missing rows accepted')
    payload=dict(commit=a.commit,runner_sha256=sha(runner.read_bytes()),generator_sha256=sha(Path(gen.__file__).read_bytes()),
        test_sha256=sha(Path(__file__).read_bytes()),results=results)
    report.parent.mkdir(parents=True,exist_ok=True)
    with report.open('xb') as f: f.write(canonical(sign(payload,key))+b'\n')
    print('REJECTION_TESTS',json.dumps(results,sort_keys=True),flush=True)


if __name__=='__main__': main()
