"""Build pinned analytic dependencies into a fresh, reusable Lean directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

LEAN_GIT = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB_GIT = '56a005855ea17e0b0958f73ec801ae140b0a1679'
TARGETS = ('CertifiedSteps', 'CanonicalWallFlow', 'WallVariationExistence', 'WallTubeExistence',
           'StepBinding', 'InflatedInteger')
AUDIT_TARGETS = ('SignedReturnBounds', 'ReturnContraction', 'CanonicalNeutralStep0000')
FORBIDDEN = re.compile(r'\b(?:sorry|sorryAx|admit|axiom|unsafe|native_decide)\b')
AXIOM = re.compile(r"'([^']+)' depends on axioms: \[([^\]]*)\]")
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def capture(command, cwd):
    return subprocess.check_output(command, cwd=cwd, text=True, encoding='utf-8').strip()


def blob(raw):
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def plan(root, commit, audit=False):
    require(re.fullmatch('[0-9a-f]{40}', commit), 'full commit required')
    git = Path(capture(['git', 'rev-parse', '--show-toplevel'], root)).resolve()
    relative = root.relative_to(git).as_posix()
    raw = subprocess.check_output(['git', 'ls-tree', '-r', '-z', commit, '--', relative], cwd=git)
    blobs = {}
    for entry in raw.split(b'\0'):
        if entry:
            meta, name = entry.split(b'\t', 1)
            mode, kind, oid = meta.decode().split()
            if mode == '100644' and kind == 'blob':
                blobs[name.decode('utf-8')] = oid
    ext = root/'evidence/extensions'
    folders = [root, ext/'local-flow', ext/'variation', ext/'steps', ext/'steps/pilot', ext/'sensitivity',
               ext/'inflated', ext/'affine', root/'evidence/rows/0000',
               ext/'tube-campaign/shards/00', ext/'inflated-campaign/shards/00']
    modules = {}
    for folder in folders:
        for path in folder.glob('*.lean'):
            name = path.relative_to(git).as_posix()
            if name in blobs:
                require(blob(path.read_bytes()) == blobs[name], 'modified source '+name)
                modules[path.stem] = path
    ordered, done, active = [], set(), set()

    def visit(name):
        if name in done or name == 'Std' or name.startswith(('Mathlib.', 'Lean.', 'Init.', 'Std.')):
            return
        require(name in modules and name not in active, 'missing/cyclic module '+name)
        active.add(name)
        path = modules[name]
        source = path.read_text(encoding='utf-8')
        require(not FORBIDDEN.search(source), 'forbidden source '+name)
        for line in re.findall(r'^import\s+([^\r\n]+)', source, re.M):
            for dep in line.split():
                visit(dep)
        active.remove(name)
        done.add(name)
        ordered.append((name, path, source))

    for target in TARGETS + (AUDIT_TARGETS if audit else ()):
        visit(target)
    return ordered


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--project', type=Path, required=True)
    p.add_argument('--build-dir', type=Path)
    p.add_argument('--list', action='store_true')
    p.add_argument('--audit-targets', action='store_true')
    p.add_argument('--timeout', type=int, default=1800)
    p.add_argument('--memory-mib', type=int, default=2400)
    a = p.parse_args()
    root, project = a.research.resolve(), a.project.resolve()
    ordered = plan(root, a.commit, a.audit_targets)
    if a.list:
        print(json.dumps([n for n, _, _ in ordered]))
        return
    require(a.build_dir and a.timeout > 0 and a.memory_mib > 0, 'build options')
    build = a.build_dir.resolve()
    require(not a.build_dir.is_symlink() and (not build.exists() or not any(build.iterdir())),
            'build directory must be new or empty')
    build.mkdir(parents=True, exist_ok=True)
    lean, lake = shutil.which('lean'), shutil.which('lake')
    require(lean and lake and capture([lean, '--githash'], project) == LEAN_GIT and
            'version 4.35.0,' in capture([lean, '--version'], project), 'Lean toolchain')
    mathlib = project/'.lake/packages/mathlib'
    if not mathlib.is_dir():
        mathlib = project
    require(capture(['git', 'rev-parse', 'HEAD'], mathlib) == MATHLIB_GIT, 'mathlib commit')
    require(not capture(['git', 'status', '--porcelain', '--untracked-files=no'], mathlib), 'modified mathlib')
    env = os.environ.copy()
    env.update(json.loads(capture([lake, 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'], project)))
    env['LEAN_PATH'] = str(build)+os.pathsep+env.get('LEAN_PATH', '')
    results = []
    for name, path, source in ordered:
        start = time.monotonic()
        command = [lean, '-j', '1', '-M', str(a.memory_mib), '-R', str(path.parent),
                   '-o', str(build/(name+'.olean')), str(path)]
        result = subprocess.run(command, cwd=project, env=env, capture_output=True,
                                timeout=a.timeout, encoding='utf-8', errors='replace')
        log = result.stdout+result.stderr
        verdicts = AXIOM.findall(log)
        require(result.returncode == 0 and 'sorryAx' not in log and 'error:' not in log and
                len(verdicts) == source.count('#print axioms ') and
                all({v.strip() for v in xs.split(',') if v.strip()} <= ALLOWED for _, xs in verdicts),
                'kernel failure '+name+'\n'+log[-2500:])
        results.append(dict(module=name, source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            olean_sha256=hashlib.sha256((build/(name+'.olean')).read_bytes()).hexdigest(),
            seconds=round(time.monotonic()-start, 3)))
        print('ACCEPTED', name, flush=True)
    (build/'build-report.json').write_text(json.dumps(dict(commit=a.commit, lean=LEAN_GIT,
        mathlib=MATHLIB_GIT, modules=results), indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
