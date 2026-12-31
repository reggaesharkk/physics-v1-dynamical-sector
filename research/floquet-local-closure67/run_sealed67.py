"""Build and verify the separately ported, kernel-checked Floquet modules.

The historical source remains unchanged. All reusable objects are authenticated
against the signing key, source, dependencies, toolchain and fixed resource limits.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import uuid

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

import generate_sealed37 as gen

OLD36 = '8e27cd5e0684fdad537f995469503b6c5103e7b49c033559a541b9b3cdd53a60'
OLD39 = '3d0009c9130f1c61d30007a7242f71c390cfb9a2337c2e594e5d572a50ba8d24'
OLD41 = 'd2b34f1aa260219d81f63cb6604e87b53de2463afcbd6bf485d62fc375c17370'
OLD_SEALED = 'f721ac56f1a0861d57f75e7f955f130cd18d4f88c36f8eff1fc73b907800b642'
OLD_GENERATOR = 'c866635c83f29a99c7af14f1ca62f0a81328590a30a7c6e8bdf858c42ff0f585'
CORE_TARGETS = ('PointCenters','AffineInteger','CanonicalWallFlow','WallVariationExistence',
                'WallTubeExistence','StepBinding','InflatedInteger')


def main():
    p = argparse.ArgumentParser()
    for n in ('research','mathlib','out','key-file'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--commit',required=True)
    p.add_argument('--original-centers',type=Path)
    p.add_argument('--legacy-core',type=Path)
    p.add_argument('--local-signer',action='store_true')
    p.add_argument('--verify-only',action='store_true')
    p.add_argument('--mode',choices=('core','centers','chunks','shards','ledger','final'),required=True)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int)
    a = p.parse_args()
    root,ml,out,keyfile = (x.resolve() for x in (a.research,a.mathlib,a.out,a.key_file))
    require_path = lambda p: not p.is_symlink()
    if not all(require_path(p) for p in (a.out,a.key_file)) or out.is_relative_to(root) or keyfile.is_relative_to(root) or keyfile.is_relative_to(out):
        raise ValueError('unsafe output or key location')
    sys.path[:0] = [str(root),str(root/'evidence/extensions/sensitivity')]
    import campaign as c
    import build_analytic7 as planner
    from generate_center_block22 import canonical, require, sha
    from generate_chunk33 import render as render_chunk
    from run_center_blocks22 import ALLOWED, LEAN, MATHLIB, available_memory, digest, roots
    from shared import statement
    from split_campaign15 import exclusive
    def git(path,*args):
        return subprocess.check_output(['git',*args],cwd=path,text=True,encoding='utf-8').strip()
    require(re.fullmatch('[0-9a-f]{40}',a.commit) and git(root,'rev-parse','HEAD') == a.commit and
        not git(root,'status','--porcelain','--untracked-files=no') and git(ml,'rev-parse','HEAD') == MATHLIB and
        not git(ml,'status','--porcelain','--untracked-files=no'), 'pinned checkout')
    lean,tc = c.toolchain(shutil.which('lean'))
    require(tc['git'] == LEAN, 'Lean')
    policy = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    out.mkdir(parents=True,exist_ok=True)
    if a.local_signer and not keyfile.exists() and not a.verify_only:
        keyfile.parent.mkdir(parents=True,exist_ok=True)
        raw = Ed25519PrivateKey.generate().private_bytes(serialization.Encoding.Raw,serialization.PrivateFormat.Raw,
                                                        serialization.NoEncryption())
        fd = os.open(keyfile,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f:
            f.write(raw)
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    pub = key.public_key()
    rawpub = pub.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
    require(a.local_signer or rawpub == policy.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw), 'signing key')
    pubfile = out/'local-public-key.json'
    if a.local_signer:
        encoded = c.b64(rawpub)+'\n'
        if pubfile.exists():
            require(pubfile.read_text(encoding='utf-8') == encoded, 'public key changed')
        else:
            require(not a.verify_only and not any((out/'objects').glob('*/receipt.json')), 'missing public key')
            with pubfile.open('x',encoding='utf-8',newline='\n') as f:
                f.write(encoded)
    s = root/'evidence/extensions/sensitivity'
    identity = dict(commit=a.commit,lean=tc,mathlib=MATHLIB,runner_sha256=digest(Path(__file__)),
        generator_sha256=digest(Path(gen.__file__)), chunk_generator_sha256=digest(s/'generate_chunk33.py'),
        planner_sha256=digest(s/'build_analytic7.py'), signer_sha256=sha(rawpub), memory_mib=2400,timeout_seconds=900)
    prior40 = digest(Path(__file__).with_name('run_sealed40.py'))
    require(prior40 == '08080711c35cb7fd15248cc4deafe274a11058757b1c6d4df60008f90e98f6cd', 'runner 40 changed')
    prior_identity = dict(identity, runner_sha256=prior40)
    old_identity = None
    if a.legacy_core:
        require(digest(Path(__file__).with_name('run_sealed40a.py')) == OLD_SEALED and
            digest(Path(__file__).with_name('generate_sealed37a.py')) == OLD_GENERATOR, 'previous sealed tools')
        old_identity = dict(identity,runner_sha256=OLD_SEALED,generator_sha256=OLD_GENERATOR)
    env = {k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
    env.update(json.loads(subprocess.check_output(['lake','env',sys.executable,'-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=ml,env=env,text=True,encoding='utf-8')))
    objects = out/'objects'
    objects.mkdir(exist_ok=True)
    attempts = out/'attempts'
    attempts.mkdir(exist_ok=True)
    nodes = {}

    def signed(path, verifier=pub):
        require(path.is_file() and not path.is_symlink(), 'receipt path')
        doc = json.loads(path.read_text(encoding='utf-8'))
        require(set(doc) == {'payload','signature'}, 'receipt shape')
        verifier.verify(c.un64(doc['signature']),canonical(doc['payload']))
        return doc['payload']

    def verify_object(folder,name,source,expected,binding,verifier=pub):
        require(not folder.is_symlink() and folder.is_dir(), 'object directory')
        v = signed(folder/'receipt.json',verifier)
        r = v['result']
        artifacts = {x.name for x in folder.iterdir() if x.is_file()} - {name+'.lean','lean.log','receipt.json'}
        allowed = [binding]
        if binding.get('identity') == identity:
            allowed.append(dict(binding, identity=prior_identity))
        if old_identity and binding.get('kind') in ('core','center'):
            allowed.append(dict(binding,identity=old_identity))
        require(v['binding'] in allowed and r['status'] == 'accepted' and r['exit_code'] == 0 and
            digest(folder/(name+'.lean')) == sha(source.encode()) and digest(folder/'lean.log') == r['log_sha256'] and
            digest(folder/(name+'.olean')) == r['olean_sha256'] and
            artifacts == set(r['artifacts']) and all(Path(f).name == f and not (folder/f).is_symlink() and
            digest(folder/f) == h for f,h in r['artifacts'].items()), 'object binding '+name)
        log = (folder/'lean.log').read_text(encoding='utf-8').replace('\r\n','\n')
        require(roots(log,source.count('#print axioms ')) == r['roots'] and
            (expected is None or set(r['roots']) == set(expected)), 'root verdict '+name)
        return (folder,digest(folder/'receipt.json'),r['olean_sha256'])

    def build(name,source,expected,deps,kind,inputs,may_build):
        require(re.fullmatch('[A-Za-z][A-Za-z0-9_]*',name), 'module name')
        # Published objects are immutable and are verified without a writer lock.
        if (objects/name).exists():
            return build_locked(name,source,expected,deps,kind,inputs,may_build)
        with exclusive(out/'locks'/name):
            return build_locked(name,source,expected,deps,kind,inputs,may_build)

    def build_locked(name,source,expected,deps,kind,inputs,may_build):
        require(re.fullmatch('[A-Za-z][A-Za-z0-9_]*',name) and not c.FORBIDDEN.search(source), 'source '+name)
        dep_hash = sha(canonical([(n,nodes[n][1],nodes[n][2]) for n in deps]))
        binding = dict(identity=identity,kind=kind,module=name,source_sha256=sha(source.encode()),
                       dependencies_sha256=dep_hash,inputs=inputs)
        folder = objects/name
        if folder.exists():
            nodes[name] = verify_object(folder,name,source,expected,binding)
            return
        require(may_build and not a.verify_only, 'missing object '+name)
        tmp = attempts/(name+'-'+uuid.uuid4().hex)
        tmp.mkdir()
        (tmp/(name+'.lean')).write_bytes(source.encode())
        local = env.copy()
        local['LEAN_PATH'] = os.pathsep.join([str(tmp)]+[str(nodes[n][0]) for n in deps]+[env.get('LEAN_PATH','')])
        start,peak,status,code = time.monotonic(),0,'error',None
        log = tmp/'lean.log'
        if available_memory() < 2256*2**20:
            log.write_text('Insufficient available memory before launch.\n',encoding='utf-8')
            status = 'memory_pressure'
        else:
            with log.open('wb') as f:
                proc = subprocess.Popen([lean,'-j','1','-M','2400','-R',str(tmp),'-o',str(tmp/(name+'.olean')),
                    str(tmp/(name+'.lean'))],cwd=ml,env=local,stdout=f,stderr=subprocess.STDOUT)
                while proc.poll() is None:
                    peak = max(peak,c.rss(proc.pid,proc))
                    if peak > 2400*2**20 or available_memory() < 384*2**20 or time.monotonic()-start > 900:
                        status = 'memory_limit' if peak > 2400*2**20 else 'memory_pressure' if available_memory() < 384*2**20 else 'timeout'
                        proc.kill()
                        break
                    time.sleep(.1)
                code = proc.wait()
        r = dict(status=status,exit_code=code,seconds=round(time.monotonic()-start,3),peak_working_set_bytes=peak,
                 log_sha256=digest(log))
        if code == 0 and status == 'error':
            try:
                text = log.read_text(encoding='utf-8').replace('\r\n','\n')
                verdict = roots(text,source.count('#print axioms '))
                require(expected is None or set(verdict) == set(expected), 'expected roots')
                artifacts = {x.name:digest(x) for x in sorted(tmp.iterdir())
                             if x.is_file() and x.name not in (name+'.lean','lean.log')}
                r.update(status='accepted',roots=verdict,artifacts=artifacts,olean_sha256=digest(tmp/(name+'.olean')))
            except (ValueError,OSError):
                r['status'] = 'axiom_rejected'
        elif status == 'error' and 'out of memory' in log.read_text(encoding='utf-8',errors='replace').lower():
            r['status'] = 'memory_limit'
        (tmp/'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding,result=r),key))+b'\n')
        require(r['status'] == 'accepted', 'build failed '+name+' '+r['status'])
        tmp.rename(folder)
        nodes[name] = verify_object(folder,name,source,expected,binding)
        print('ACCEPTED_SEALED',name,r['seconds'],peak,flush=True)

    planner.TARGETS = CORE_TARGETS
    oldplan = planner.plan(root,a.commit)
    planner.TARGETS = CORE_TARGETS+('ShardedSimplicity',)
    plan = planner.plan(root,a.commit)
    require(plan[:len(oldplan)] == oldplan, 'core prefix')
    oldplan_hash = sha(canonical([(n,digest(path)) for n,path,_ in oldplan]))
    core_names, legacy_prior = [], []
    for name,path,source in plan:
        data = gen.core(source,name)
        legacy = a.legacy_core.resolve()/name if a.legacy_core else None
        if legacy and len(core_names) < len(oldplan):
            v = signed(legacy/'receipt.json',policy)
            ident = v['binding']['identity']
            fields = {'commit','lean','mathlib','runner_sha256','plan_sha256','memory_mib','timeout_seconds'}
            if ident.get('runner_sha256') == OLD39:
                fields.add('legacy_transform_sha256')
            if ident.get('runner_sha256') == OLD41:
                fields.add('legacy_transform_sha256')
            previous = OLD39 if ident.get('runner_sha256') == OLD41 else OLD36
            require(set(ident) == fields and ident['runner_sha256'] in (OLD36,OLD39,OLD41) and
                (ident.get('legacy_transform_sha256',OLD36) == previous) and ident['memory_mib'] == 2400 and
                ident['timeout_seconds'] == 900 and ident['plan_sha256'] == oldplan_hash and
                ident['lean'] == tc and ident['mathlib'] == MATHLIB and subprocess.run(
                ['git','merge-base','--is-ancestor',ident['commit'],a.commit],cwd=root).returncode == 0, 'legacy identity')
            oldbinding = dict(identity=ident,module=name,original_sha256=digest(path),source_sha256=sha(data.encode()),
                              prior_sha256=sha(canonical(legacy_prior)))
            node = verify_object(legacy,name,data,None,oldbinding,policy)
            legacy_prior.append((name,node[2]))
            nodes[name] = node
        else:
            build(name,data,None,core_names,'core',dict(original_sha256=digest(path)),a.mode == 'core')
        core_names.append(name)
    if a.mode == 'core':
        print('VERIFIED_SEALED_CORE',len(core_names),flush=True)
        return

    require(a.original_centers is not None, 'original centers required')
    center = a.original_centers.resolve()
    cp = policy
    if (center/'local-public-key.json').exists():
        cp = Ed25519PublicKey.from_public_bytes(c.un64((center/'local-public-key.json').read_text().strip()))
        require(cp.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw) == rawpub, 'center key')
    original_inputs = []
    for b in range(48):
        folder = center/'blocks'/f'{b:02d}'
        name = f'CenterBlock{b*50:04d}'
        original_inputs.append([b]+[digest(folder/f) for f in
            ('receipt.json',name+'.lean','lean.log',name+'.olean.zlib')])
    audit_binding = dict(identity=identity,center_public_key_sha256=sha(cp.public_bytes(
        serialization.Encoding.Raw,serialization.PublicFormat.Raw)),inputs_sha256=sha(canonical(original_inputs)),
        verifier_sha256=digest(s/'run_center_blocks22.py'))
    audit = out/'original-centers-audit.json'
    if not audit.exists():
        require(not a.verify_only, 'missing original center audit')
        with exclusive(out/'locks'/'original-centers-audit'):
            if not audit.exists():
                cmd = [sys.executable,'-B',str(s/'run_center_blocks22.py'),'--research',str(root),'--commit',a.commit,
                    '--mathlib',str(ml),'--out',str(center),'--start','0','--stop','48','--verify-only']
                if (center/'local-public-key.json').exists(): cmd.append('--local-signer')
                subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
                c.atomic(audit,canonical(c.sign(dict(binding=audit_binding,status='accepted'),key))+b'\n')
    valid_audits = [dict(binding=audit_binding,status='accepted'),
                    dict(binding=dict(audit_binding,identity=prior_identity),status='accepted')]
    if old_identity:
        valid_audits.append(dict(binding=dict(audit_binding,identity=old_identity),status='accepted'))
    require(signed(audit) in valid_audits, 'original center audit')

    def center_node(b,may_build=False):
        name = f'CenterBlock{b*50:04d}'
        if name in nodes:
            return name
        f = center/'blocks'/f'{b:02d}'
        v = signed(f/'receipt.json',cp)
        source = (f/(name+'.lean')).read_text(encoding='utf-8')
        require(v['binding']['shard'] == b and v['binding']['source_sha256'] == sha(source.encode()) and
            v['result']['status'] == 'accepted', 'original center')
        build(name,gen.port(source),None,core_names,'center',dict(original_source_sha256=sha(source.encode()),
              original_receipt_sha256=digest(f/'receipt.json')),may_build)
        return name

    def chunk_node(first,may_build=False):
        name = f'Chunk{first:04d}'
        if name in nodes:
            return name
        cn = center_node(first//50)
        rows,inputs = [],[]
        for k in range(first,first+2):
            f = root/'evidence/rows'/f'{k:04d}'
            v = signed(f/'receipt.json',policy)
            b,raw = v['binding'],(f/f'Row{k:04d}.lean').read_bytes()
            require(v['status'] == 'accepted' and v['exit_code'] == 0 and b['index'] == k and
                b['toolchain']['git'] == LEAN and b['checkpoint_sha256'] == c.CHECKPOINT and
                b['source_sha256'] == sha(raw) and v['log_sha256'] == digest(f/'lean.log') and
                b['statement_sha256'] == sha(statement(raw.decode().replace('\r\n','\n'),k).encode()) and
                v['axioms'] == c.axiom_check((f/'lean.log').read_text(encoding='utf-8'),
                    f'FloquetV45.Row{k:04d}.pilot_{k}_pass') and not c.FORBIDDEN.search(raw.decode()), 'integer row')
            rows.append(raw)
            inputs.append(dict(index=k,receipt_sha256=digest(f/'receipt.json'),source_sha256=sha(raw),
                statement_sha256=b['statement_sha256'],input_row_sha256=b['input_row_sha256']))
        original,expected = render_chunk(first,rows,s)
        build(name,gen.chunk(original),expected,core_names+[cn],'chunk',
              dict(original_source_sha256=sha(original.encode()),rows=inputs),may_build)
        return name

    def shard_node(b,may_build=False):
        name = f'RealShard{b*50:04d}'
        if name in nodes:
            return name
        cn = center_node(b)
        chunks = [chunk_node(k) for k in range(b*50,b*50+50,2)]
        source = gen.shard(b*50,50)
        build(name,source,[f'FloquetRealShard.B{b*50:04d}.certs'],core_names+[cn]+chunks,'shard',dict(block=b),may_build)
        return name

    def ledger_node(may_build=False):
        name = 'ConcreteLedger28'
        if name in nodes:
            return name
        centers = [center_node(b) for b in range(48)]
        path = s/(name+'.lean')
        build(name,gen.port(path.read_text(encoding='utf-8')),None,core_names+centers,'ledger',
              dict(original_source_sha256=digest(path)),may_build)
        return name

    if a.mode == 'centers':
        stop = 48 if a.stop is None else a.stop
        require(0 <= a.start < stop <= 48, 'center range')
        for b in range(a.start,stop): center_node(b,True)
    elif a.mode == 'chunks':
        stop = 2400 if a.stop is None else a.stop
        require(0 <= a.start < stop <= 2400 and a.start%2 == stop%2 == 0, 'chunk range')
        for k in range(a.start,stop,2): chunk_node(k,True)
    elif a.mode == 'shards':
        stop = 48 if a.stop is None else a.stop
        require(0 <= a.start < stop <= 48, 'shard range')
        for b in range(a.start,stop): shard_node(b,True)
    elif a.mode == 'ledger':
        ledger_node(True)
    elif a.mode == 'final':
        ledger = ledger_node()
        shards = [shard_node(b) for b in range(48)]
        centers = [center_node(b) for b in range(48)]
        build('VerifiedFloquet37',gen.final(),['FloquetConcreteLedger.verified_floquet_stability'],
              core_names+centers+[ledger]+shards,'final',dict(blocks=48,steps=2400),True)
    print('VERIFIED_SEALED',a.mode,'objects',len(nodes),flush=True)


if __name__ == '__main__':
    main()
