"""Rebuild the section-domain and sharded Floquet proofs from a pinned commit."""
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

LEAN = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB = '56a005855ea17e0b0958f73ec801ae140b0a1679'
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}
FORBIDDEN = re.compile(r'\b(?:sorry|sorryAx|admit|axiom|unsafe|native_decide)\b')
TARGETS = ('ArchiveSectionStart', 'ShardedFloquet', 'SectionAttraction')
AXIOM = re.compile(r"^'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)$", re.M)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture(args, cwd):
    return subprocess.check_output(args, cwd=cwd, text=True, encoding='utf-8').strip()


def axioms(text):
    return [dict(root=n, axioms=[v.strip() for v in a.split(',') if v.strip()])
            for n, a in AXIOM.findall(text)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, default=Path(__file__).resolve().parents[3])
    p.add_argument('--project', type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--report', type=Path)
    p.add_argument('--plan-only', action='store_true')
    p.add_argument('--memory-mib', type=int, default=2400)
    p.add_argument('--timeout', type=int, default=1800)
    a = p.parse_args()
    require(re.fullmatch('[0-9a-f]{40}', a.commit) and min(a.memory_mib, a.timeout) > 0 and
            (a.plan_only or (a.report is not None and not a.report.exists())), 'options')
    root, project = a.research.resolve(), a.project.resolve()
    git = Path(capture(['git', 'rev-parse', '--show-toplevel'], root)).resolve()
    tree = subprocess.check_output(['git', 'ls-tree', '-r', '-z', a.commit, '--', root.relative_to(git).as_posix()], cwd=git)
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
        require(blobs.get(path.resolve().relative_to(git).as_posix()) == oid, 'changed file '+path.name)

    committed(Path(__file__).resolve())
    ext = root/'evidence/extensions'
    sens = ext/'sensitivity'
    expected = {}
    for name in ('verdicts-campaign6.json', 'verdicts-campaign7.json', 'verdicts-campaign8.json', 'domain-verdict11.json'):
        path = sens/name
        committed(path)
        report = json.loads(path.read_text(encoding='utf-8'))
        require(report['lean_git'] == LEAN and report['mathlib_git'] == MATHLIB, 'manifest toolchain')
        for m in report['modules']:
            require(m['module'] not in expected or expected[m['module']] == m, 'conflicting manifest')
            expected[m['module']] = m
    for m in json.loads((sens/'domain-verdict11.json').read_text(encoding='utf-8'))['modules']:
        path = sens/'kernel-logs-domain11'/(m['module']+'.log')
        committed(path)
        require(sha(path) == m['log_sha256'] and axioms(path.read_text(encoding='utf-8')) == m['axioms']
                and m['kernel_exit'] == 0, 'archived verdict '+m['module'])

    folders = [root, ext/'local-flow', ext/'variation', ext/'steps', ext/'steps/pilot', sens,
               ext/'inflated', ext/'affine', root/'evidence/rows/0000',
               ext/'tube-campaign/shards/00', ext/'inflated-campaign/shards/00', ext/'affine-campaign/shards/00']
    modules = {p.stem: p for folder in folders for p in folder.glob('*.lean')}
    ordered, done, active = [], set(), set()

    def visit(name):
        if name in done or name == 'Std' or name.startswith(('Mathlib.', 'Lean.', 'Init.', 'Std.')):
            return
        require(name in modules and name not in active, 'missing or cyclic module '+name)
        active.add(name)
        path = modules[name]
        committed(path)
        text = path.read_text(encoding='utf-8')
        require(not FORBIDDEN.search(text), 'forbidden source '+name)
        if name in expected:
            require(sha(path) == expected[name]['source_sha256'], 'source hash '+name)
        for line in re.findall(r'^import\s+([^\r\n]+)', text, re.M):
            for dep in line.split():
                visit(dep)
        active.remove(name)
        done.add(name)
        ordered.append((name, path, text))

    for target in TARGETS:
        visit(target)
    if a.plan_only:
        print('VERIFIED_SOURCE_PLAN', len(ordered), flush=True)
        return
    lean, lake = shutil.which('lean'), shutil.which('lake')
    require(lean and lake and capture([lean, '--githash'], project) == LEAN and
            'version 4.35.0,' in capture([lean, '--version'], project), 'Lean toolchain')
    mathlib = project/'.lake/packages/mathlib'
    if not mathlib.is_dir():
        mathlib = project
    require(capture(['git', 'rev-parse', 'HEAD'], mathlib) == MATHLIB and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], mathlib), 'mathlib checkout')
    sys.path.insert(0, str(root))
    import campaign
    env = os.environ.copy()
    env.update(json.loads(capture([lake, 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'], project)))
    results = []
    with tempfile.TemporaryDirectory(prefix='floquet-domain-') as folder:
        temp = Path(folder)
        env['LEAN_PATH'] = str(temp)+os.pathsep+env.get('LEAN_PATH', '')
        for name, path, source in ordered:
            log = temp/(name+'.log')
            start, peak = time.monotonic(), 0
            with log.open('wb') as out:
                proc = subprocess.Popen([lean, '-j', '1', '-M', str(a.memory_mib), '-R', str(path.parent),
                    '-o', str(temp/(name+'.olean')), str(path)], cwd=project, env=env, stdout=out, stderr=subprocess.STDOUT)
                while proc.poll() is None:
                    peak = max(peak, campaign.rss(proc.pid, proc))
                    if peak > a.memory_mib*2**20 or time.monotonic()-start > a.timeout:
                        proc.kill()
                        proc.wait()
                        raise RuntimeError('resource limit '+name)
                    time.sleep(.1)
                code = proc.wait()
            text = log.read_text(encoding='utf-8', errors='replace')
            roots = axioms(text)
            require(code == 0 and 'sorryAx' not in text and 'error:' not in text and
                    len(roots) == source.count('#print axioms ') and
                    all(set(r['axioms']) <= ALLOWED for r in roots), 'kernel '+name+'\n'+text[-2000:])
            if name in expected:
                require(roots == expected[name]['axioms'], 'changed theorem verdict '+name)
            results.append(dict(module=name, source_sha256=sha(path), kernel_exit=code, axioms=roots,
                seconds=round(time.monotonic()-start, 3), peak_working_set_bytes=peak))
            print('ACCEPTED', name, flush=True)
    report = dict(research_commit=a.commit, lean_git=LEAN, mathlib_git=MATHLIB,
                  limits=dict(memory_mib=a.memory_mib, timeout_seconds=a.timeout), modules=results)
    a.report.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
