"""Rebuild the concrete two-step ODE pilot from pinned research sources."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

LEAN_GIT = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB_GIT = '56a005855ea17e0b0958f73ec801ae140b0a1679'
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}
AXIOM = re.compile(r"'([^']+)' depends on axioms: \[([^\]]*)\]")
FORBIDDEN = re.compile(r'\b(?:sorry|sorryAx|admit|axiom|unsafe|native_decide)\b')
TARGETS = ('PrefixPilot',)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture(cmd, cwd):
    return subprocess.check_output(cmd, cwd=cwd, text=True, encoding='utf-8').strip()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, default=Path(__file__).resolve().parents[3])
    p.add_argument('--project', type=Path, required=True)
    p.add_argument('--commit', required=True, help='Full published Git commit containing the evidence')
    p.add_argument('--report', type=Path)
    p.add_argument('--plan-only', action='store_true')
    p.add_argument('--memory-mib', type=int, default=2400)
    p.add_argument('--timeout', type=int, default=1800)
    a = p.parse_args()
    require(a.memory_mib > 0 and a.timeout > 0 and
            (a.plan_only or (a.report is not None and not a.report.exists())), 'options/report exists')
    root, project = a.research.resolve(), a.project.resolve()
    require(re.fullmatch(r'[0-9a-f]{40}', a.commit), 'full commit required')
    git_root = Path(capture(['git', 'rev-parse', '--show-toplevel'], root)).resolve()
    relative_root = root.relative_to(git_root).as_posix()
    tree = subprocess.check_output(['git', 'ls-tree', '-r', '-z', a.commit, '--', relative_root], cwd=git_root)
    blobs = {}
    for entry in tree.split(b'\0'):
        if entry:
            meta, path = entry.split(b'\t', 1)
            mode, kind, oid = meta.decode().split()
            if mode == '100644' and kind == 'blob':
                blobs[path.decode('utf-8')] = oid

    def committed(path):
        raw = path.read_bytes()
        oid = hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        require(blobs.get(path.resolve().relative_to(git_root).as_posix()) == oid,
                'file differs from pinned commit: '+path.name)

    manifest_path = root/'evidence'/'extensions'/'sensitivity'/'prefix-verdict10.json'
    committed(manifest_path)
    committed(Path(__file__).resolve())
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    require(manifest['lean_git'] == LEAN_GIT and manifest['mathlib_git'] == MATHLIB_GIT, 'manifest toolchain')
    for module in manifest['modules']:
        log = manifest_path.parent/'kernel-logs-prefix10'/(module['module']+'.log')
        committed(log)
        require(sha(log) == module['log_sha256'], 'archived log '+module['module'])
        output = log.read_text(encoding='utf-8')
        require('sorryAx' not in output and 'error:' not in output and module['kernel_exit'] == 0,
                'archived verdict '+module['module'])
        require([dict(root=n, axioms=[v.strip() for v in a.split(',') if v.strip()])
                 for n, a in AXIOM.findall(output)] == module['axioms'], 'archived axioms '+module['module'])
    previous = []
    for name in ('verdicts-campaign6.json', 'verdicts-campaign7.json', 'verdicts-campaign8.json'):
        old_path = manifest_path.with_name(name)
        committed(old_path)
        previous += json.loads(old_path.read_text(encoding='utf-8'))['modules']
    expected = {m['module']: m for m in previous + manifest['modules']}
    lake, lean = shutil.which('lake'), shutil.which('lean')
    require(lake and lean, 'lake/lean missing')
    require(capture([lean, '--githash'], project) == LEAN_GIT, 'Lean commit')
    require('version 4.35.0,' in capture([lean, '--version'], project), 'Lean version')
    mathlib = project/'.lake'/'packages'/'mathlib'
    if not mathlib.is_dir():
        mathlib = project
    require(capture(['git', 'rev-parse', 'HEAD'], mathlib) == MATHLIB_GIT, 'mathlib commit')
    exe = Path(capture([lean, '--print-prefix'], project))/'bin'/('lean.exe' if os.name == 'nt' else 'lean')
    lake_env = json.loads(capture([lake, 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'], project))
    sys.path.insert(0, str(root))
    import campaign
    ext = root/'evidence'/'extensions'
    sample_verifier = ext/'sensitivity'/'verify_samples8.py'
    committed(sample_verifier)
    committed(root/'policy.json')
    committed(ext/'neutral-olean-samples'/'dependencies-existing-local.json')
    for tag in ('0000', '0001', '0002'):
        for path in (ext/'neutral-olean-samples'/'rows'/tag).iterdir():
            committed(path)
        for path in (root/'evidence'/'rows'/tag).iterdir():
            committed(path)
    subprocess.run([sys.executable, '-X', 'utf8', str(sample_verifier), '--research', str(root)], check=True)
    shard = ext/'affine-campaign'/'shards'/'00'
    input_sources = dict(PeriodicFloquet=ext/'sensitivity'/'PeriodicFloquet.lean',
                         Neutral0000=ext/'neutral-olean-samples'/'rows'/'0000'/'Neutral0000.lean',
                         Neutral0001=ext/'neutral-olean-samples'/'rows'/'0001'/'Neutral0001.lean',
                         Affine0000=shard/'Affine0000.lean')
    require(set(manifest['inputs']) == set(input_sources) and
            all(manifest['inputs'][n]['source_sha256'] == sha(path) and
                re.fullmatch('[0-9a-f]{64}', manifest['inputs'][n]['olean_sha256'])
                for n, path in input_sources.items()), 'input source bindings')
    for name in ('Affine0000.lean', 'inputs.json', 'lean.log', 'receipt.json'):
        committed(shard/name)
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    policy = json.loads((root/'policy.json').read_text(encoding='utf-8'))
    pub = Ed25519PublicKey.from_public_bytes(campaign.un64(policy['public_key']))
    signed = json.loads((shard/'receipt.json').read_text(encoding='utf-8'))
    pub.verify(campaign.un64(signed['signature']), campaign.canonical(signed['payload']))
    payload, binding = signed['payload'], signed['payload']['binding']
    require(payload['status'] == 'accepted' and payload['exit_code'] == 0 and binding['shard'] == 0 and
            binding['indices'] == [f'{k:04d}' for k in range(50)] and
            binding['source_sha256'] == sha(shard/'Affine0000.lean') and
            binding['inputs_sha256'] == campaign.sha(campaign.canonical(
                json.loads((shard/'inputs.json').read_text(encoding='utf-8')))) and
            payload['log_sha256'] == sha(shard/'lean.log'), 'affine shard binding')
    folders = [root, ext/'local-flow', ext/'variation', ext/'steps', ext/'steps'/'pilot',
               ext/'sensitivity', ext/'inflated', ext/'affine', root/'evidence'/'rows'/'0000',
               ext/'tube-campaign'/'shards'/'00', ext/'inflated-campaign'/'shards'/'00', shard,
               ext/'neutral-olean-samples'/'rows'/'0000', ext/'neutral-olean-samples'/'rows'/'0001']
    modules = {}
    for folder in folders:
        for path in folder.glob('*.lean'):
            modules[path.stem] = path
    ordered, seen, active = [], set(), set()

    def visit(name):
        if name in seen or name.startswith(('Mathlib.', 'Lean.', 'Init.', 'Std.')) or name == 'Std':
            return
        require(name in modules and name not in active, 'missing/cyclic module '+name)
        active.add(name)
        path = modules[name]
        committed(path)
        if name in expected:
            require(sha(path) == expected[name]['source_sha256'], 'source manifest '+name)
        text = path.read_text(encoding='utf-8')
        require(not FORBIDDEN.search(text), 'forbidden source '+name)
        for line in re.findall(r'^import\s+([^\r\n]+)', text, re.M):
            for dep in line.split():
                visit(dep)
        active.remove(name)
        seen.add(name)
        ordered.append((name, path, text))

    for target in TARGETS:
        visit(target)

    if a.plan_only:
        print('VERIFIED_SOURCE_PLAN', len(ordered), flush=True)
        return
    results = []
    with tempfile.TemporaryDirectory(prefix='floquet-sensitivity-') as temp:
        temp = Path(temp)
        env = os.environ.copy()
        env.update(lake_env)
        env['LEAN_PATH'] = str(temp)+os.pathsep+env.get('LEAN_PATH', '')
        for name, path, source in ordered:
            log = temp/(name+'.log')
            command = [str(exe), '-j', '1', '-M', str(a.memory_mib), '-R', str(path.parent),
                       '-o', str(temp/(name+'.olean')), str(path)]
            start, peak = time.monotonic(), 0
            with log.open('wb') as out:
                proc = subprocess.Popen(command, cwd=project, env=env, stdout=out, stderr=subprocess.STDOUT)
                while proc.poll() is None:
                    peak = max(peak, campaign.rss(proc.pid, proc))
                    if peak > a.memory_mib*1024*1024 or time.monotonic()-start > a.timeout:
                        proc.kill()
                        proc.wait()
                        raise RuntimeError('resource limit '+name)
                    time.sleep(.1)
                code = proc.wait()
            output = log.read_text(encoding='utf-8', errors='replace')
            verdicts = AXIOM.findall(output)
            require(code == 0 and 'sorryAx' not in output and 'error:' not in output and
                    len(verdicts) == source.count('#print axioms ') and
                    all({v.strip() for v in a.split(',') if v.strip()} <= ALLOWED for _, a in verdicts),
                    'kernel/axioms '+name+'\n'+output[-3000:])
            if name in expected:
                require([dict(root=n, axioms=[v.strip() for v in x.split(',') if v.strip()])
                         for n, x in verdicts] == expected[name]['axioms'],
                        'changed theorem verdict '+name)
            results.append(dict(module=name, source_sha256=sha(path), kernel_exit=code,
                seconds=round(time.monotonic()-start, 3), peak_working_set_bytes=peak,
                axiom_verdicts=[dict(root=n, axioms=[v.strip() for v in x.split(',') if v.strip()])
                                for n, x in verdicts]))
            print('ACCEPTED', name, flush=True)
    report = dict(research_commit=a.commit, manifest_sha256=sha(manifest_path), lean_git=LEAN_GIT, mathlib_git=MATHLIB_GIT,
                  limits=dict(memory_mib=a.memory_mib, timeout_seconds=a.timeout), modules=results)
    a.report.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
