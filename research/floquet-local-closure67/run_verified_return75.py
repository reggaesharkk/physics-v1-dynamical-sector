"""Verify all exact signed steps and kernel-check the unconditional Floquet theorem.

Partial audits authenticate existing objects without replaying integer arithmetic.
The final Lean process runs only after complete, unique coverage is established.
"""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import uuid

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
import generate_wide50 as wide
import generate_sealed37 as sealed
import generate_verified_return57 as final_source
import mixed67

def authenticate_receipt(raw, pub):
    import json
    d = json.loads(raw)
    if set(d) != {'payload', 'signature'}: raise ValueError('receipt shape')
    payload = json.dumps(d['payload'], sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
    pub.verify(base64.b64decode(d['signature'], validate=True), payload)
    return d['payload']

def check_coverage(groups, width, lo, hi):
    if any(type(k) is not int for k in groups) or len(groups) != len(set(groups)):
        raise ValueError('duplicate or invalid group')
    if [i for k in groups for i in range(k, k + width(k))] != list(range(lo, hi)):
        raise ValueError('group coverage')

def check_binding(actual, expected):
    if actual != expected: raise ValueError('binding mismatch')

def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'mathlib', 'sealed', 'wide', 'centers', 'key-file', 'out',
              'return-53', 'return-54', 'return-55', 'ledger'):
        p.add_argument('--' + n, type=Path, required=True)
    p.add_argument('--legacy-core', type=Path)
    p.add_argument('--commit', required=True)
    p.add_argument('--audit-partial', action='store_true')
    p.add_argument('--verify-only', action='store_true')
    p.add_argument('--final-memory-mib', type=int, choices=(2048, 2400), default=2048)
    p.add_argument('--group', type=int, action='append', default=[], help='Build or verify one available four-block group')
    a = p.parse_args()
    root, ml, so, wo, out = (x.resolve() for x in (a.research, a.mathlib, a.sealed, a.wide, a.out))
    here = Path(__file__).resolve().parent
    sys.path[:0] = [str(root), str(root / 'evidence/extensions/sensitivity')]
    import campaign as c
    import build_analytic7 as planner
    from generate_center_block22 import canonical, require, sha
    from run_center_blocks22 import available_memory, roots
    from run_sealed40 import CORE_TARGETS
    from shared import statement

    keyfile = a.key_file.resolve()
    require(not out.is_relative_to(root) and not keyfile.is_relative_to(root) and
            not keyfile.is_relative_to(out), 'unsafe paths')
    key = Ed25519PrivateKey.from_private_bytes(keyfile.read_bytes())
    policy = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text())['public_key'], validate=True))
    lean, tc = c.toolchain(shutil.which('lean'))
    mathlib_commit = '56a005855ea17e0b0958f73ec801ae140b0a1679'
    def git(folder, *args):
        return subprocess.check_output(['git', *args], cwd=folder, text=True).strip()
    require(git(root, 'rev-parse', 'HEAD') == a.commit and
            git(ml, 'rev-parse', 'HEAD') == mathlib_commit and
            not git(root, 'status', '--porcelain', '--untracked-files=no') and
            not git(ml, 'status', '--porcelain', '--untracked-files=no'), 'pinned checkout')

    def run(script, args):
        subprocess.run([sys.executable, '-B', str(here / script), *map(str, args)],
                       check=True, stdout=subprocess.DEVNULL)
    common = ['--research', root, '--mathlib', ml, '--commit', a.commit, '--key-file', keyfile]
    legacy = ['--legacy-core', a.legacy_core.resolve()] if a.legacy_core else []
    run('run_ledger57.py', common + legacy + ['--objects', so, '--source', here / 'ReturnLedger56.lean',
        '--out', a.ledger.resolve(), '--prior', a.return_55.resolve(), '--prior-54', a.return_54.resolve(),
        '--prior-53', a.return_53.resolve(), '--centers', a.centers.resolve(), '--verify-only'])
    run('run_return_ports74.py', ['--verify-only'])
    local = ['--local-signer'] if (so / 'local-public-key.json').exists() else []
    selected = a.group if a.audit_partial else list(range(12))
    require(a.audit_partial or not a.group, 'group selection requires partial mode')
    require(len(selected) == len(set(selected)) and all(0 <= g < 12 for g in selected), 'group selection')
    narrow_blocks = sorted({b for g in selected for b in range(4*g, 4*g+4) if b < 5})
    for b in narrow_blocks:
        run('run_sealed67.py', common + legacy + local + ['--out', so, '--mode', 'shards',
            '--original-centers', a.centers.resolve(), '--start', b, '--stop', b+1, '--verify-only'])

    signed = authenticate_receipt

    # Collect only artifacts authenticated by the accepted receipt.
    files, dependencies = {}, []
    def node(folder, name, pub=None, expected_binding=None, expected_roots=None):
        pub = pub or key.public_key()
        require(folder.is_dir() and not folder.is_symlink(), 'object directory ' + name)
        raw = (folder / 'receipt.json').read_bytes()
        d = signed(raw, pub); b, r = d['binding'], d['result']
        require(r['status'] == 'accepted' and r['exit_code'] == 0 and
                b.get('module', name) == name and not any(x.is_symlink() for x in folder.iterdir()),
                'verdict ' + name)
        if expected_binding is not None: check_binding(b, expected_binding)
        source = folder / (name + '.lean')
        require(c.digest(source) == b['source_sha256'] and not c.FORBIDDEN.search(source.read_text(encoding='utf-8')) and
                c.digest(folder / 'lean.log') == r['log_sha256'], 'source or log ' + name)
        require(roots((folder / 'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(r['roots'])) == r['roots'],
                'printed roots ' + name)
        if expected_roots is not None: require(set(r['roots']) == set(expected_roots), 'roots ' + name)
        artifacts = r.get('artifacts', {name + '.olean': r['olean_sha256']})
        require({x.name for x in folder.iterdir()} == set(artifacts) | {name + '.lean', 'lean.log', 'receipt.json'} and
                artifacts.get(name + '.olean') == r['olean_sha256'], 'artifact set ' + name)
        for filename, digest in artifacts.items():
            require(filename in {name + s for s in ('.olean', '.olean.private', '.olean.server', '.ir', '.ir.sig')} and
                    c.digest(folder / filename) == digest and filename not in files, 'artifact ' + filename)
            files[filename] = (folder / filename, digest)
        return (name, sha(raw), r['olean_sha256'])

    planner.TARGETS = CORE_TARGETS + ('ShardedSimplicity',)
    plan = planner.plan(root, a.commit)
    core = []
    for name, _, _ in plan:
        old = a.legacy_core.resolve() / name if a.legacy_core else None
        folder = old if old and old.is_dir() else so / 'objects' / name
        core.append(node(folder, name, policy if old and old.is_dir() else None))
    require(len(core) == 94, 'core count')
    centers = [node(so / 'objects' / f'CenterBlock{b*50:04d}', f'CenterBlock{b*50:04d}') for b in range(48)]
    ledger = node(so / 'objects/ConcreteLedger28', 'ConcreteLedger28')
    for name in ('SignedReturnJoint72', 'ReturnFloquet72', 'ReturnInterior72', 'ReturnLedger72'):
        dependencies.append(node(here / 'ports72' / 'objects' / name, name))
    narrow = {b: node(so / 'objects' / f'RealShard{b*50:04d}', f'RealShard{b*50:04d}',
              expected_roots=[f'FloquetRealShard.B{b*50:04d}.certs']) for b in narrow_blocks}
    narrow_chunks = {k: node(so / 'objects' / f'Chunk{k:04d}', f'Chunk{k:04d}')
                     for b in narrow_blocks for k in range(b*50, b*50+50, 2)}

    groups = [k for b in range(5, 48) for k in wide.starts(b)]
    check_coverage(groups, wide.width, 250, 2400)
    split_groups = (1596, 2396)
    expected_names = {f'WideChunk{k:04d}' for k in groups if k not in split_groups} | {f'WideShard{b*50:04d}' for b in range(5, 48)}
    found_names = {f.name for f in (wo / 'objects').iterdir() if f.name.startswith(('WideChunk', 'WideShard'))}
    require(found_names <= expected_names, 'unexpected wide object')
    def filehash(name): return c.digest(here / name)
    identity = dict(commit=a.commit, lean=tc, mathlib=mathlib_commit,
        generator_sha256=filehash('generate_wide50.py'), sealed_generator_sha256=filehash('generate_sealed37.py'),
        chunk_generator_sha256=c.digest(root / 'evidence/extensions/sensitivity/generate_chunk33.py'),
        planner_sha256=c.digest(root / 'evidence/extensions/sensitivity/build_analytic7.py'),
        memory_mib=2400, timeout_seconds=1200)
    allowed_runners = [filehash(f'run_wide{v}.py') for v in (50, 51, 66, 67)]
    def wide_binding(name, kind, source, deps, inputs, expected):
        folder = wo / 'objects' / name
        d = signed((folder / 'receipt.json').read_bytes(), key.public_key())
        runner = d['binding']['identity']['runner_sha256']
        require(runner in allowed_runners, 'wide runner')
        return dict(identity=dict(identity, runner_sha256=runner), kind=kind, module=name,
            source_sha256=sha(source.encode()), dependencies_sha256=sha(canonical(deps)), inputs=inputs, roots=expected)

    chunks, shards, indices = {}, {}, []
    for block in range(5, 48):
        block_chunks = []
        for first in wide.starts(block):
            if first in split_groups:
                common_single = ['--research', root, '--mathlib', ml, '--objects', so, '--key-file', keyfile,
                    '--original-centers', a.centers.resolve(), '--commit', a.commit, '--mode', 'chunks', '--verify-only']
                for script, dest, start, stop in [('run_single65.py', wo.parent/'singles65', first, first+3),
                                                  ('run_single67.py', wo.parent/'singles67', first+3, first+4)]:
                    run(script, common_single + legacy + ['--out', dest, '--start', start, '--stop', stop])
                for k in range(first, first+4):
                    folder = wo.parent/('singles67' if k == first+3 else 'singles65')/'objects'/f'Single{k:04d}'
                    item = node(folder, f'Single{k:04d}')
                    chunks[k] = item; block_chunks.append(item); indices.append(k)
                continue
            name = f'WideChunk{first:04d}'
            if name not in found_names: continue
            rows, inputs = [], []
            for k in range(first, first + wide.width(first)):
                folder = root / 'evidence/rows' / f'{k:04d}'
                raw, receipt = (folder / f'Row{k:04d}.lean').read_bytes(), (folder / 'receipt.json').read_bytes()
                d = signed(receipt, policy); b = d['binding']
                require(d['status'] == 'accepted' and d['exit_code'] == 0 and b['index'] == k and
                    b['toolchain']['git'] == tc['git'] and b['checkpoint_sha256'] == c.CHECKPOINT and
                    b['source_sha256'] == sha(raw) and d['log_sha256'] == c.digest(folder / 'lean.log') and
                    b['statement_sha256'] == sha(statement(raw.decode().replace('\r\n', '\n'), k).encode()) and
                    d['axioms'] == c.axiom_check((folder / 'lean.log').read_text(encoding='utf-8'),
                                                f'FloquetV45.Row{k:04d}.pilot_{k}_pass'), 'row ' + str(k))
                rows.append(raw)
                inputs.append(dict(index=k, receipt_sha256=sha(receipt), source_sha256=sha(raw),
                    statement_sha256=b['statement_sha256'], input_row_sha256=b['input_row_sha256']))
            source, expected = wide.chunk(first, rows, root / 'evidence/extensions/sensitivity')
            binding = wide_binding(name, 'chunk', sealed.chunk(source), core + [centers[block]], inputs, expected)
            item = node(wo / 'objects' / name, name, expected_binding=binding, expected_roots=expected)
            chunks[first] = item; block_chunks.append(item)
            indices.extend(range(first, first + wide.width(first)))
        name = f'WideShard{block*50:04d}'
        if name in found_names:
            special = block in (31, 47)
            require(len(block_chunks) == len(wide.starts(block)) + (3 if special else 0), 'incomplete shard dependencies')
            expected = [f'FloquetWideShard.B{block*50:04d}.certs']
            inputs = dict(block=block)
            if special: inputs['mixed_generator_sha256'] = filehash('mixed67.py')
            binding = wide_binding(name, 'shard', mixed67.shard(block), core + [centers[block]] + block_chunks,
                                   inputs, expected)
            shards[block] = node(wo / 'objects' / name, name, expected_binding=binding, expected_roots=expected)
    require(len(indices) == len(set(indices)), 'duplicate steps')
    print('AUDITED_WIDE_STEPS', len(indices), 'of 2150', 'wide_shards', len(shards), flush=True)
    if not a.audit_partial:
        require(indices == list(range(250, 2400)) and len(shards) == 43 and found_names == expected_names,
                'incomplete step coverage')
    def compile_node(name, source, expected, deps, dest, scope, search_names=None):
        require(not c.FORBIDDEN.search(source), 'forbidden source ' + name)
        raw = source.encode()
        mem = a.final_memory_mib if name == 'VerifiedReturn57' else 2400
        binding = dict(commit=a.commit, lean=tc, mathlib=mathlib_commit, module=name, scope=scope,
            source_sha256=sha(raw), runner_sha256=c.digest(Path(__file__)),
            generator_sha256=filehash('generate_verified_return57.py'), ledger_runner_sha256=filehash('run_ledger57.py'),
            dependencies_sha256=sha(canonical(deps)), limits=dict(memory_mib=mem, timeout_seconds=1200), roots=expected)
        if dest.exists():
            require(filehash('run_verified_return57.py') == '91396728f8f9274dfd5de62ad75cb43ee9b8562d582dfeff0c43f12f72bebf29',
                    'previous return runner changed')
            old = dict(binding, runner_sha256=filehash('run_verified_return57.py'))
            prior = filehash('run_verified_return67.py')
            require(prior == '93295d034dbaa0888cfb2422af82c290ac1ef291fb8aed7ddfab81ec3626fd83', 'previous return runner changed')
            old67 = dict(binding, runner_sha256=prior, limits=dict(memory_mib=2400, timeout_seconds=1200))
            old57 = dict(old, limits=dict(memory_mib=2400, timeout_seconds=1200))
            actual = signed((dest/'receipt.json').read_bytes(), key.public_key())['binding']
            require(actual in (binding, old57, old67), 'existing return binding ' + name)
            return node(dest, name, expected_binding=actual, expected_roots=expected)
        require(not a.verify_only and available_memory() >= (mem + 384) * 2**20, 'missing object or insufficient memory ' + name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.parent / ('attempt-' + name + '-' + uuid.uuid4().hex); tmp.mkdir()
        (tmp / (name + '.lean')).write_bytes(raw)
        # Relative search paths keep Windows environment variables bounded.
        base = out.parent
        dirs = sorted({f.parent for f, _ in files.values() if search_names is None or f.parent.name in search_names}, key=str)
        def relative(folder):
            try: return os.path.relpath(folder, base)
            except ValueError: return str(folder)
        env = {k: v for k, v in os.environ.items() if not k.startswith('LEAN_')}
        env.update(json.loads(subprocess.check_output(['lake', 'env', sys.executable, '-c',
            'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
            cwd=ml, env=env, text=True)))
        math_path = env.get('LEAN_PATH', '')
        env['LEAN_PATH'] = os.pathsep.join([relative(d) for d in dirs] + [math_path])
        if os.name == 'nt' and len(env['LEAN_PATH']) >= 30000:
            # Keep the Windows environment bounded using verified hard links.
            flat = out / 'imports67'
            require(not flat.is_symlink(), 'unsafe import directory')
            flat.mkdir(parents=True, exist_ok=True)
            for filename, (artifact, digest) in files.items():
                require(Path(filename).name == filename, 'unsafe import name')
                target = flat / filename
                if not target.exists(): os.link(artifact, target)
                require(not target.is_symlink() and c.digest(target) == digest, 'import binding ' + filename)
            env['LEAN_PATH'] = os.pathsep.join([relative(flat), math_path])
        require(os.name != 'nt' or len(env['LEAN_PATH']) < 32760, 'Lean search path exceeds Windows limit')
        start, peak, status = time.monotonic(), 0, 'error'
        with (tmp / 'lean.log').open('wb') as log:
            proc = subprocess.Popen([lean, '-j', '1', '-M', str(mem), '-R', str(tmp), '-o',
                str(tmp / (name + '.olean')), str(tmp / (name + '.lean'))],
                cwd=base, env=env, stdout=log, stderr=subprocess.STDOUT)
            while proc.poll() is None:
                peak = max(peak, c.rss(proc.pid, proc))
                if peak > mem * 2**20 or available_memory() < 384 * 2**20 or time.monotonic() - start > 1200:
                    status = ('memory_limit' if peak > mem * 2**20 else
                              'memory_pressure' if available_memory() < 384 * 2**20 else 'timeout')
                    proc.kill(); break
                time.sleep(.1)
            code = proc.wait()
        result = dict(status=status, exit_code=code, seconds=round(time.monotonic()-start, 3),
                      peak_working_set_bytes=peak, log_sha256=c.digest(tmp / 'lean.log'))
        if code == 0:
            try:
                result['roots'] = roots((tmp / 'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected))
                require(set(result['roots']) == set(expected), 'roots ' + name)
                result['artifacts'] = {f.name: c.digest(f) for f in tmp.iterdir()
                    if f.is_file() and f.name not in (name + '.lean', 'lean.log')}
                result.update(status='accepted', olean_sha256=c.digest(tmp / (name + '.olean')))
            except (ValueError, OSError): result['status'] = 'axiom_rejected'
        (tmp / 'receipt.json').write_bytes(canonical(c.sign(dict(binding=binding, result=result), key)) + b'\n')
        print('KERNEL_RESULT', name, json.dumps(result, sort_keys=True), flush=True)
        require(result['status'] == 'accepted', 'build failed; retained ' + str(tmp))
        tmp.rename(dest)
        return node(dest, name, expected_binding=binding, expected_roots=expected)

    out.mkdir(parents=True, exist_ok=True)
    block_shards = dict(narrow)
    block_shards.update(shards)
    groups = []
    for g in selected:
        blocks = list(range(4*g, 4*g+4))
        require(all(b in block_shards for b in blocks), 'missing group shard ' + str(g))
        name = f'CertGroup{g*200:04d}'
        expected = [f'FloquetCertGroup.G{g*200:04d}.certs']
        allowed = {n for n, _, _ in core + centers + [ledger] + [block_shards[b] for b in blocks]}
        allowed.update(f'Chunk{k:04d}' for b in blocks if b < 5 for k in range(b*50, b*50+50, 2))
        allowed.update(f'WideChunk{k:04d}' for b in blocks if b >= 5 for k in wide.starts(b))
        allowed.update(f'Single{k:04d}' for b in blocks for first in split_groups if first//50 == b
                       for k in range(first, first+4))
        groups.append(compile_node(name, final_source.group(g), expected, [ledger] + [block_shards[b] for b in blocks],
            out / 'groups' / name, dict(group=g, blocks=blocks), allowed))
    if a.audit_partial: return
    # Use Lean's module boundary to avoid loading transitive private IR.
    # The generated theorem statement and proof remain unchanged.
    source = final_source.final().replace('import ReturnLedger56\n', 'import ReturnLedger72\n', 1)
    require(source.startswith('import ReturnLedger72\n') and
            source.count('\nnamespace FloquetConcreteLedger\n') == 1, 'final module shape')
    require(source.count(')*nominalTime') == 1, 'nominal time occurrence')
    source = source.replace(')*nominalTime', ')*FloquetBridge.nominalTime', 1)
    source = 'module\npublic ' + source.replace('\nnamespace FloquetConcreteLedger\n',
                '\npublic section\nset_option autoImplicit false\nnamespace FloquetConcreteLedger\n', 1) + 'end\n'
    deps = core + centers + [ledger] + dependencies + list(narrow.values()) + list(shards.values()) + \
        list(narrow_chunks.values()) + list(chunks.values()) + groups
    compile_node('VerifiedReturn57', source, ['FloquetConcreteLedger.verified_floquet_return'], deps,
                 out / 'VerifiedReturn57', dict(blocks=48, steps=2400, groups=12))
    print('VERIFIED_FINAL', flush=True)

if __name__ == '__main__': main()
