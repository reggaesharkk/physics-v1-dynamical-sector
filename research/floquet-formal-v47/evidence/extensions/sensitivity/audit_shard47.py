"""Audit one complete 50-step Floquet shard from public source and signed receipts."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

LEAN='eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB='56a005855ea17e0b0958f73ec801ae140b0a1679'
ALLOWED={'propext','Classical.choice','Quot.sound'}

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
    root,e,tools=(p.resolve() for p in (a.research,a.evidence,a.tools))
    sys.path[:0]=[str(tools),str(root),str(root/'evidence/extensions/sensitivity')]
    import generate_sealed37 as gen
    from generate_chunk33 import render as chunk_render
    from shared import statement
    pub=Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root/'policy.json').read_text(encoding='utf-8'))['public_key'],validate=True))
    def signed(raw):
        d=json.loads(raw)
        require(set(d)=={'payload','signature'},'signature shape')
        pub.verify(base64.b64decode(d['signature'],validate=True),canonical(d['payload']))
        return d['payload']
    def gitshow(commit,path):
        return subprocess.check_output(['git','show',commit+':'+path],cwd=root)
    manifest=signed((e/'manifest.json').read_bytes())
    require(manifest['format']=='floquet-real-shard-1' and
            manifest['audit_sha256']==sha(Path(__file__).read_bytes()),'manifest')
    files={f.relative_to(e).as_posix():f for f in e.rglob('*') if f.is_file() and f!=e/'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files)==set(manifest['files']),'files')
    for n,f in files.items(): require(sha(f.read_bytes())==manifest['files'][n],'file '+n)
    origin=manifest['origin_commit']
    require(subprocess.run(['git','merge-base','--is-ancestor',origin,'HEAD'],cwd=root).returncode==0,'origin')
    prefix='research/floquet-formal-v47/evidence/extensions/'
    sealed=signed(gitshow(manifest['sealed_commit'],prefix+'sealed44/manifest.json'))
    oldcore=gitshow(manifest['sealed_commit'],prefix+'sealed44/core.jsonl')
    require(sha(oldcore)==sealed['files']['core.jsonl'],'core')
    core=[]
    for raw in oldcore.splitlines(keepends=True):
        d=signed(raw); b,r=d['binding'],d['result']
        require(r['status']=='accepted' and r['exit_code']==0,'core verdict')
        core.append((b['module'],sha(raw),r['olean_sha256']))
    require(len(core)==94,'core count')
    ledger=signed(gitshow(manifest['ledger_commit'],prefix+'ledger46/manifest.json'))
    centerraw=gitshow(manifest['ledger_commit'],prefix+'ledger46/sealed-centers.jsonl')
    require(sha(centerraw)==ledger['files']['sealed-centers.jsonl'],'centers')
    block=manifest['block']
    require(type(block) is int and 0<=block<48,'block')
    centerline=centerraw.splitlines(keepends=True)[block]
    cd=signed(centerline)
    cn=f'CenterBlock{block*50:04d}'
    require(cd['binding']['module']==cn and cd['result']['status']=='accepted','center')
    center=(cn,sha(centerline),cd['result']['olean_sha256'])
    chunkraw=(e/'chunks.jsonl').read_bytes().splitlines(keepends=True)
    logs=(e/'chunk-logs.jsonl').read_text(encoding='utf-8').splitlines()
    require(len(chunkraw)==len(logs)==25,'chunk count')
    def verdict(r,source,expected,rawlog):
        require(r['status']=='accepted' and r['exit_code']==0 and r['log_sha256']==sha(rawlog) and
                set(r['roots'])==set(expected) and source.count('#print axioms ')==len(expected) and
                all(set(v)<=ALLOWED for v in r['roots'].values()),'kernel verdict')
        text=rawlog.decode().replace('\r\n','\n')
        found={n:sorted(x.strip() for x in v.split(',') if x.strip()) for n,v in re.findall(
            r"^'([^']+)' depends on axioms: \[([^\]]*)\]$",text,re.M)}
        found.update({n:[] for n in re.findall(r"^'([^']+)' does not depend on any axioms$",text,re.M)})
        require(found==r['roots'],'log roots')
    nodes=[]
    records=[]
    sens=root/'evidence/extensions/sensitivity'
    for j,(raw,log) in enumerate(zip(chunkraw,logs,strict=True)):
        first=block*50+j*2
        name=f'Chunk{first:04d}'
        d=signed(raw); b,r=d['binding'],d['result']
        identity=b['identity']
        require(b['module']==name and b['kind']=='chunk' and identity['commit']==origin and
                identity['lean']['git']==LEAN and identity['mathlib']==MATHLIB and
                identity['runner_sha256']==sealed['tools']['run_sealed40.py'] and
                identity['generator_sha256']==sealed['tools']['generate_sealed37.py'] and
                identity['chunk_generator_sha256']==sha((sens/'generate_chunk33.py').read_bytes()) and
                identity['planner_sha256']==sha((sens/'build_analytic7.py').read_bytes()) and
                b['dependencies_sha256']==sha(canonical(core+[center])),'chunk identity')
        rows=[]
        inputs=[]
        for k in (first,first+1):
            folder=root/'evidence/rows'/f'{k:04d}'
            rr=(folder/'receipt.json').read_bytes()
            row=(folder/f'Row{k:04d}.lean').read_bytes()
            rd=signed(rr); rb=rd['binding']
            require(rd['status']=='accepted' and rd['exit_code']==0 and rb['index']==k and
                    rb['toolchain']['git']==LEAN and rb['source_sha256']==sha(row) and
                    rd['log_sha256']==sha((folder/'lean.log').read_bytes()) and
                    rb['statement_sha256']==sha(statement(row.decode().replace('\r\n','\n'),k).encode()),
                    'row '+str(k))
            rows.append(row)
            inputs.append(dict(index=k,receipt_sha256=sha(rr),source_sha256=sha(row),
                statement_sha256=rb['statement_sha256'],input_row_sha256=rb['input_row_sha256']))
        original,expected=chunk_render(first,rows,sens)
        source=gen.chunk(original)
        require(b['source_sha256']==sha(source.encode()) and
                b['inputs']==dict(original_source_sha256=sha(original.encode()),rows=inputs),'chunk source')
        verdict(r,source,expected,base64.b64decode(json.loads(log),validate=True))
        nodes.append((name,sha(raw),r['olean_sha256']))
        for k in (first,first+1):
            rootname=f'FloquetConcreteChunk.C{first:04d}.certificate_{k:04d}'
            records.append(dict(index=k,root=rootname,receipt_sha256=sha(raw),axioms=r['roots'][rootname],
                                verdict='accepted'))
    sd=signed((e/'shard.receipt.json').read_bytes()); sb,sr=sd['binding'],sd['result']
    source=gen.shard(block*50,50)
    require((e/'shard.lean').read_bytes()==source.encode() and sb['source_sha256']==sha(source.encode()) and
            sb['kind']=='shard' and sb['inputs']==dict(block=block) and sb['identity']['commit']==origin and
            sb['dependencies_sha256']==sha(canonical(core+[center]+nodes)),'shard binding')
    verdict(sr,source,[f'FloquetRealShard.B{block*50:04d}.certs'],(e/'shard.log').read_bytes())
    coverage=json.loads((e/'coverage.json').read_text(encoding='utf-8'))
    previous=coverage['previous']
    old=gitshow(previous['commit'],previous['path'])
    require(sha(old)==previous['sha256'],'previous coverage')
    prior=json.loads(old)
    base=prior['previous']
    older=gitshow(base['commit'],base['path'])
    require(sha(older)==base['sha256'],'older coverage')
    oldindices={x['index'] for x in json.loads(older)['records']}|{x['index'] for x in prior['new_records']}
    newindices={x['index'] for x in records}
    require(len(oldindices)==186 and len(newindices)==50 and not oldindices & newindices and
            coverage['new_records']==records and coverage['accepted_count']==236 and
            coverage['remaining_count']==2164 and
            {i for lo,hi in coverage['remaining_inclusive_ranges'] for i in range(lo,hi+1)}
            ==set(range(2400))-oldindices-newindices,'coverage')
    print('VERIFIED block',block,'50 real steps, one complete shard, 236 distinct roots')

if __name__=='__main__':
    main()
