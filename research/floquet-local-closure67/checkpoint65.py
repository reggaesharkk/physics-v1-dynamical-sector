"""Read-only coverage audit and immutable baseline for the interrupted run."""
import base64, hashlib, json, subprocess, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import wide_history58, generate_wide50 as wide, generate_sealed37 as sealed
base=Path(__file__).resolve().parent
repo=base/'repro-checkout-8bd'
root=repo/'research/floquet-formal-v47'
sens=root/'evidence/extensions/sensitivity'
sys.path[:0]=[str(root),str(sens)]
from generate_center_block22 import canonical,sha
from run_center_blocks22 import roots
from generate_chunk33 import render
import campaign as c
pub=Ed25519PublicKey.from_public_bytes(base64.b64decode(json.loads((root/'policy.json').read_bytes())['public_key']))
def check(ok,msg):
    if not ok: raise ValueError(msg)
def signed(raw):
    d=json.loads(raw)
    check(set(d)=={'signature','payload'},'shape')
    pub.verify(base64.b64decode(d['signature'],validate=True),canonical(d['payload']))
    return d['payload']
def gitshow(commit,path):
    return subprocess.check_output(['git','show',commit+':research/floquet-formal-v47/evidence/extensions/'+path],cwd=repo)
def history():
    return wide_history58.history('69fd99000605606389e882f56819f79e419229ef','wide58c',gitshow,signed,sha,wide.width)[2]
def inspect(p,full=False):
    raw=p.read_bytes()
    d=signed(raw); b=d['binding'];r=d['result'];name=p.parent.name
    check(b['module']==name and r['status']=='accepted' and r['exit_code']==0,name)
    ids=[]
    if b['kind']=='chunk':
        rows=b['inputs'] if isinstance(b['inputs'],list) else b['inputs']['rows']
        ids=[x['index'] for x in rows]
        k=int(name[-4:])
        n=1 if name.startswith('Single') else wide.width(k) if name.startswith('Wide') else 2
        check(ids==list(range(k,k+n)),name)
        if full:
            src=[(root/f'evidence/rows/{i:04d}/Row{i:04d}.lean').read_bytes() for i in ids]
            if name.startswith('Single'):
                import single65
                source,expected=single65.chunk(k,src,sens)
            elif name.startswith('Wide'): source,expected=wide.chunk(k,src,sens)
            else: source,expected=render(k,src,sens)
            check(sha(sealed.chunk(source).encode())==b['source_sha256'] and set(expected)==set(r['roots']),name)
            for x,s in zip(rows,src):
                rr=(root/f"evidence/rows/{x['index']:04d}/receipt.json").read_bytes()
                q=signed(rr)['binding']
                check(sha(rr)==x['receipt_sha256'] and x['source_sha256']==sha(s)==q['source_sha256'] and
                      all(x[t]==q[t] for t in ['index','statement_sha256','input_row_sha256']),name)
    if full:
        log=(p.parent/'lean.log').read_bytes()
        check(sha(log)==r['log_sha256'] and roots(log.decode().replace('\r\n','\n'),len(r['roots']))==r['roots'],name)
        check(c.digest(p.parent/(name+'.lean'))==b['source_sha256'] and b['identity']['lean']['git']==c.TOOL_GIT,name)
        for f,h in r['artifacts'].items():
            check(Path(f).name==f and c.digest(p.parent/f)==h,name)
    return sha(raw),ids
def scan(init=False,full=False):
    file=base/'baseline1488.json'
    historical=history(); seen=set(historical); hashes={}
    for folder in ('wide-run50','sealed-run41','singles65'):
        for p in (base/folder/'objects').glob('*/receipt.json'):
            if not p.parent.name.startswith(('Chunk','Wide','RealShard','Single')):continue
            h,ids=inspect(p,full)
            if init and ids and ids[0]>=1428 and ids[0]<1450: continue
            seen.update(ids);hashes[p.relative_to(base).as_posix()]=h
    if init:
        check(len(seen)==1488,'unexpected baseline')
        with file.open('xb') as f:f.write(canonical(dict(accepted=sorted(seen),missing=sorted(set(range(2400))-seen),receipts=hashes)))
    prior=json.loads(file.read_bytes())
    check(all(hashes.get(k)==v for k,v in prior['receipts'].items()),'prior receipt missing or altered')
    check(set(prior['accepted'])<=seen,'lost coverage')
    print('accepted',len(seen),'remaining',2400-len(seen),'baseline receipts',len(prior['receipts']),'added',sorted(seen-set(prior['accepted']))[:12],flush=True)
    return seen
if __name__=='__main__':scan('--init' in sys.argv,'--full' in sys.argv)
