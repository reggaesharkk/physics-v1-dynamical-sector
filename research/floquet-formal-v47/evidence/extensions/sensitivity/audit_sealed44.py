"""Independently audit the published source-only Floquet evidence package."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ALLOWED = {'propext','Classical.choice','Quot.sound'}
LEAN = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB = '56a005855ea17e0b0958f73ec801ae140b0a1679'
OLD = {'8e27cd5e0684fdad537f995469503b6c5103e7b49c033559a541b9b3cdd53a60',
       '3d0009c9130f1c61d30007a7242f71c390cfb9a2337c2e594e5d572a50ba8d24',
       'd2b34f1aa260219d81f63cb6604e87b53de2463afcbd6bf485d62fc375c17370'}


def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(obj): return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(p): return json.loads(p.read_text(encoding='utf-8'))


def main():
    here = Path(__file__).resolve().parent
    p = argparse.ArgumentParser()
    p.add_argument('--research',type=Path,required=True)
    p.add_argument('--tools',type=Path,default=here)
    p.add_argument('--evidence',type=Path,default=here.parent/'sealed44')
    a = p.parse_args()
    root,tools,e = (x.resolve() for x in (a.research,a.tools,a.evidence))
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(read(root/'policy.json')['public_key'],validate=True))
    def signed(raw):
        d=json.loads(raw)
        require(set(d)=={'payload','signature'},'signed shape')
        pub.verify(base64.b64decode(d['signature'],validate=True),canonical(d['payload']))
        return d['payload']
    manifest=signed((e/'manifest.json').read_bytes())
    require(manifest['format']=='floquet-sealed-evidence-1' and manifest['step_indices']==[176,177]
        and manifest['core_count']==94,'scope')
    files={p.relative_to(e).as_posix():p for p in e.rglob('*') if p.is_file() and p != e/'manifest.json'}
    require(all(not p.is_symlink() for p in e.rglob('*')) and set(files)==set(manifest['files']), 'file set')
    for n,p in files.items(): require(sha(p.read_bytes())==manifest['files'][n],'file '+n)
    for n,h in manifest['tools'].items():
        require(Path(n).name==n and not (tools/n).is_symlink() and sha((tools/n).read_bytes())==h,'tool '+n)
    sys.path[:0]=[str(tools),str(root),str(root/'evidence/extensions/sensitivity')]
    import build_analytic7 as planner
    import generate_sealed37 as gen
    from generate_center_block22 import render as center_render
    from generate_chunk33 import render as chunk_render
    from shared import statement
    from run_sealed40 import CORE_TARGETS
    from run_return_map44 import ROOT, SOURCE_SHA256
    sens=root/'evidence/extensions/sensitivity'
    origin=manifest['origin_commit']
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    require(subprocess.run(['git','merge-base','--is-ancestor',origin,head],cwd=root).returncode==0,'origin')
    planner.TARGETS=CORE_TARGETS+('ShardedSimplicity',)
    plan=planner.plan(root,origin)
    require(len(plan)==94,'core plan')
    lines=(e/'core.jsonl').read_bytes().splitlines(keepends=True)
    require(len(lines)==len(plan),'core coverage')
    nodes=[]
    def verdict(r,source,expected=None,log=None):
        require(r['status']=='accepted' and r['exit_code']==0 and
            len(r['roots'])==source.count('#print axioms ') and
            all(set(v)<=ALLOWED for v in r['roots'].values()) and
            (expected is None or set(r['roots'])==set(expected)),'kernel verdict')
        if log:
            raw=(e/(log+'.log')).read_bytes()
            lb=manifest['log_bindings'][log+'.log']
            require(lb['original_sha256']==r['log_sha256'] and lb['published_sha256']==sha(raw),'log binding '+log)
            text=raw.decode().replace('\r\n','\n')
            require('sorryAx' not in text and 'error:' not in text,'rejected log '+log)
            found={n:sorted(x.strip() for x in v.split(',') if x.strip()) for n,v in re.findall(
                r"^'([^']+)' depends on axioms: \[([^\]]*)\]$",text,re.M)}
            found.update({n:[] for n in re.findall(r"^'([^']+)' does not depend on any axioms$",text,re.M)})
            require(found==r['roots'],'log roots '+log)
    for (name,path,original),raw in zip(plan,lines,strict=True):
        d=signed(raw); b,r=d['binding'],d['result']
        source=gen.core(original,name)
        require(b['module']==name and b['source_sha256']==sha(source.encode()) and b['identity']['commit']==origin and
            b['identity']['lean']['git']==LEAN and b['identity']['mathlib']==MATHLIB,'core source '+name)
        if 'prior_sha256' in b:
            require(b['original_sha256']==sha(path.read_bytes()) and b['identity']['runner_sha256'] in OLD and b['prior_sha256']==sha(canonical(
                [(n,h) for n,_,h in nodes])),'legacy chain '+name)
        else:
            require(b['kind']=='core' and b['inputs']==dict(original_sha256=sha(path.read_bytes())) and
                b['dependencies_sha256']==sha(canonical(nodes)),'sealed chain '+name)
        verdict(r,source)
        nodes.append((name,sha(raw),r['olean_sha256']))
    def obj(label,source,expected,deps,kind=None,inputs=None):
        raw=(e/(label+'.receipt.json')).read_bytes(); d=signed(raw); b,r=d['binding'],d['result']
        require((e/(label+'.lean')).read_bytes()==source.encode() and b['source_sha256']==sha(source.encode()),
            'object source '+label)
        if kind:
            identity=b['identity']
            runner='run_sealed40a.py' if kind=='center' else 'run_sealed40.py'
            generator='generate_sealed37a.py' if kind=='center' else 'generate_sealed37.py'
            require(b['kind']==kind and b['inputs']==inputs and b['dependencies_sha256']==sha(canonical(deps)),
                'object dependencies '+label)
            require(identity['commit']==origin and identity['lean']['git']==LEAN and identity['mathlib']==MATHLIB and
                identity['runner_sha256']==manifest['tools'][runner] and
                identity['generator_sha256']==manifest['tools'][generator], 'object identity '+label)
        else:
            require(b['commit']==origin and b['lean']['git']==LEAN and b['mathlib']==MATHLIB and
                b['generator_sha256']==manifest['tools']['generate_sealed37.py'], 'object identity '+label)
        verdict(r,source,expected,label)
        return b,r,(label,sha(raw),r['olean_sha256'])
    affine=root/'evidence/extensions/affine-campaign/shards/03'
    ar=(affine/'Affine0150.lean').read_bytes()
    ad=signed((affine/'receipt.json').read_bytes())
    require(ad['status']=='accepted' and ad['binding']['source_sha256']==sha(ar),'affine source')
    center_original=center_render(3,ar.decode().replace('\r\n','\n'))
    crraw=(e/'center-original.receipt.json').read_bytes(); cr=signed(crraw)
    require(cr['result']['status']=='accepted' and cr['binding']['shard']==3 and
        cr['binding']['source_sha256']==sha(center_original.encode()) and
        cr['binding']['input_receipt_sha256']==sha((affine/'receipt.json').read_bytes()),'original center')
    b,r,_=obj('center',gen.port(center_original),None,nodes,'center',dict(
        original_source_sha256=sha(center_original.encode()),original_receipt_sha256=sha(crraw)))
    center=('CenterBlock0150',sha((e/'center.receipt.json').read_bytes()),r['olean_sha256'])
    rows=[]; inputs=[]
    for k in (176,177):
        f=root/'evidence/rows'/f'{k:04d}'
        raw=(f/f'Row{k:04d}.lean').read_bytes(); rr=(f/'receipt.json').read_bytes(); d=signed(rr); rb=d['binding']
        require(d['status']=='accepted' and d['exit_code']==0 and rb['index']==k and rb['toolchain']['git']==LEAN and
            rb['source_sha256']==sha(raw) and d['log_sha256']==sha((f/'lean.log').read_bytes()) and
            rb['statement_sha256']==sha(statement(raw.decode().replace('\r\n','\n'),k).encode()),'row '+str(k))
        rows.append(raw); inputs.append(dict(index=k,receipt_sha256=sha(rr),source_sha256=sha(raw),
            statement_sha256=rb['statement_sha256'],input_row_sha256=rb['input_row_sha256']))
    original,expected=chunk_render(176,rows,sens)
    b,r,_=obj('chunk',gen.chunk(original),expected,nodes+[center],'chunk',dict(
        original_source_sha256=sha(original.encode()),rows=inputs))
    coverage=read(e/'coverage44.json')
    prev=coverage['previous']
    raw=subprocess.check_output(['git','show',prev['commit']+':'+prev['path']],cwd=root)
    require(sha(raw)==prev['sha256'],'previous inventory')
    prior=json.loads(raw)
    old_indices={v['index'] for v in prior['records']}
    new=coverage['new_records']
    require(len(old_indices)==prior['accepted_count']==184 and [v['index'] for v in new]==[176,177] and
        not old_indices.intersection(v['index'] for v in new),'coverage overlap')
    for v in new:
        require(v['verdict']=='accepted' and v['root']==f"FloquetConcreteChunk.C0176.certificate_{v['index']:04d}" and
            v['axioms']==r['roots'][v['root']] and v['receipt_sha256']==sha((e/'chunk.receipt.json').read_bytes()),
            'coverage root')
    remaining={i for lo,hi in coverage['remaining_inclusive_ranges'] for i in range(lo,hi+1)}
    require(coverage['accepted_count']==186 and coverage['remaining_count']==len(remaining)==2214 and
        remaining==set(range(2400))-old_indices-{176,177},'coverage completeness')
    chunk=('Chunk0176',sha((e/'chunk.receipt.json').read_bytes()),r['olean_sha256'])
    bridge=(tools/'ReturnMapBridge42.lean').read_text(encoding='utf-8').replace('\r\n','\n')
    require(sha(bridge.encode())==SOURCE_SHA256,'return-map statement')
    b,r,_=obj('return-map',bridge,[ROOT],nodes)
    require(b['dependencies_sha256']==sha(canonical(nodes)) and b['runner_sha256']==sha(
        (tools/'run_return_map44.py').read_bytes()),'return-map dependencies')
    deps=nodes+[center,chunk]
    def slice_hash(items): return sha(canonical([(n,h) for n,h,_ in items]))
    b,r,_=obj('RealSlice43',gen.shard(176,2),['FloquetRealShard.B0176.certs'],deps)
    require(b['dependencies_sha256']==slice_hash(deps),'slice dependencies')
    slice_node=('RealSlice43',sha((e/'RealSlice43.receipt.json').read_bytes()),r['olean_sha256'])
    probe='module\nimport RealSlice43\n#print axioms FloquetRealShard.B0176.certs\n'
    b,r,_=obj('Probe43',probe,['FloquetRealShard.B0176.certs'],deps+[slice_node])
    require(b['dependencies_sha256']==slice_hash(deps+[slice_node]),'probe dependencies')
    for label in manifest['failed_attempts']:
        d=signed((e/(label+'.receipt.json')).read_bytes()); b,r=d['binding'],d['result']
        require(r['status']!='accepted' and r['exit_code']!=0 and sha((e/(label+'.lean')).read_bytes())==
            b['source_sha256'] and manifest['log_bindings'][label+'.log']['original_sha256']==r['log_sha256'],
            'failed attempt '+label)
    ca=signed((e/'centers-audit.receipt.json').read_bytes())
    require(ca['status']=='accepted' and ca['binding']['identity']['commit']==origin,'center audit')
    tests=signed((e/'rejection-tests.receipt.json').read_bytes())
    require(tests['commit']==origin and tests['runner_sha256']==manifest['tools']['run_sealed40.py'] and
        tests['generator_sha256']==manifest['tools']['generate_sealed37.py'] and
        tests['test_sha256']==manifest['tools']['test_sealed_adversarial44.py'] and
        set(tests['results'])=={'baseline','forged_signature','duplicate_index','altered_data','weakened_statement',
                               'missing_object','invalid_shard_ranges','missing_rows'} and all(tests['results'].values()),
        'rejection tests')
    print('VERIFIED',len(nodes),'core modules, steps 176 and 177, return-map derivative, slice and probe,',
          len(manifest['failed_attempts']),'rejected attempts')


if __name__=='__main__': main()
