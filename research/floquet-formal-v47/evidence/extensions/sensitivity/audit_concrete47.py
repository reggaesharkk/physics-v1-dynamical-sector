"""Audit the canonical signed-cap return derivative and its recorded attempts."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

SOURCE='fab796d0b4580aac47b9c389d3e703c7be9f50efe0e40689c86d8702c4dce142'
PREVIOUS='603ecf681bac41285340581a7b90c5bb6ee487b7cca3628a2db279089ec242dd'
ROOTS={'FloquetBridge.returnOnSection_hasFDerivAt_of_cap','FloquetBridge.returnOnSection_certified_cap'}
ALLOWED={'propext','Classical.choice','Quot.sound'}
LEAN='eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB='56a005855ea17e0b0958f73ec801ae140b0a1679'

def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(obj): return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def require(ok,msg):
    if not ok: raise ValueError(msg)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--research',type=Path,required=True)
    p.add_argument('--evidence',type=Path,required=True)
    p.add_argument('--tools',type=Path,default=Path(__file__).resolve().parent)
    a=p.parse_args()
    root,e,tools=(x.resolve() for x in (a.research,a.evidence,a.tools))
    pub=Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root/'policy.json').read_text(encoding='utf-8'))['public_key'],validate=True))
    def signed(raw):
        d=json.loads(raw)
        require(set(d)=={'payload','signature'},'signature shape')
        pub.verify(base64.b64decode(d['signature'],validate=True),canonical(d['payload']))
        return d['payload']
    manifest=signed((e/'manifest.json').read_bytes())
    require(manifest['format']=='floquet-concrete-cap-1' and
            manifest['audit_sha256']==sha(Path(__file__).read_bytes()),'manifest')
    files={f.relative_to(e).as_posix():f for f in e.rglob('*') if f.is_file() and f!=e/'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files)==set(manifest['files']),'files')
    for n,f in files.items(): require(sha(f.read_bytes())==manifest['files'][n],'file '+n)
    for n,h in manifest['tools'].items():
        require(Path(n).name==n and sha((tools/n).read_bytes())==h,'tool '+n)
    prefix='research/floquet-formal-v47/evidence/extensions/sealed44/'
    def gitshow(path):
        return subprocess.check_output(['git','show',manifest['sealed_commit']+':'+prefix+path],cwd=root)
    old_manifest=signed(gitshow('manifest.json'))
    core=gitshow('core.jsonl')
    require(sha(core)==old_manifest['files']['core.jsonl'],'core')
    deps=[]
    for raw in core.splitlines(keepends=True):
        d=signed(raw); b,r=d['binding'],d['result']
        require(r['status']=='accepted' and r['exit_code']==0,'core verdict')
        deps.append((b['module'],sha(raw),r['olean_sha256']))
    require(len(deps)==94,'core count')
    def check(label,sourcehash,expected):
        d=signed((e/(label+'.receipt.json')).read_bytes()); b,r=d['binding'],d['result']
        require(sha((e/(label+'.lean')).read_bytes())==b['source_sha256']==sourcehash and
                b['commit']==manifest['origin_commit'] and b['lean']['git']==LEAN and b['mathlib']==MATHLIB and
                b['dependencies_sha256']==sha(canonical(deps)),'binding '+label)
        logs=manifest['logs'][label+'.log']
        require(logs['original_sha256']==r['log_sha256'] and
                logs['published_sha256']==sha((e/(label+'.log')).read_bytes()),'log '+label)
        if expected:
            require(r['status']=='accepted' and r['exit_code']==0 and set(r['roots'])==expected and
                    all(set(v)<=ALLOWED for v in r['roots'].values()),'verdict '+label)
            text=(e/(label+'.log')).read_text(encoding='utf-8')
            found={n:sorted(x.strip() for x in v.split(',') if x.strip()) for n,v in
                   re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$",text,re.M)}
            found.update({n:[] for n in re.findall(r"^'([^']+)' does not depend on any axioms$",text,re.M)})
            require(found==r['roots'],'log roots '+label)
        else:
            require(r['status']!='accepted' and r['exit_code']!=0,'rejected attempt '+label)
        return b,r
    b,r=check('cap',SOURCE,ROOTS)
    require(b['runner_sha256']==manifest['tools']['run_concrete47.py'] and set(b['roots'])==ROOTS and
            b['limits']==dict(memory_mib=2400,timeout_seconds=300),'cap runner')
    b,r=check('previous',PREVIOUS,{'FloquetBridge.returnOnSection_hasFDerivAt_of_cap'})
    require(b['runner_sha256']==manifest['tools']['run_concrete46.py'],'previous runner')
    for item in manifest['failed_attempts']:
        b,r=check(item['label'],item['source_sha256'],None)
        require(b['runner_sha256']==manifest['tools'][item['runner']] and r['status']==item['status'],
                'failed runner')
    print('VERIFIED canonical cap derivative, its prior lemma and',len(manifest['failed_attempts']),'failed attempts')

if __name__=='__main__':
    main()
