"""Verify the recorded simplicity proofs or rebuild their full source closure."""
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
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}
ROOTS = {
    'NeutralSimplicity': ('FloquetBridge.neutral_chain_normalized', 'FloquetBridge.certified_neutral_chain'),
    'SectionSimplicity': ('FloquetReturnData.section_floquet_neutral_simple',),
    'ShardedSimplicity': ('FloquetReturnData.validated_floquet_section_simple',
                          'FloquetReturnData.sharded_floquet_simple'),
}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def capture(args, cwd):
    return subprocess.check_output(args, cwd=cwd, text=True, encoding='utf-8').strip()

def verdicts(log):
    require('sorryAx' not in log and 'error:' not in log, 'kernel error')
    found = {}
    for name, axioms in re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", log, re.M):
        require(name not in found, 'duplicate verdict')
        values = sorted(x.strip() for x in axioms.split(',') if x.strip())
        require(set(values) <= ALLOWED, 'unapproved axioms')
        found[name] = values
    for name in re.findall(r"^'([^']+)' does not depend on any axioms$", log, re.M):
        require(name not in found, 'duplicate verdict')
        found[name] = []
    return found

def check_evidence(folder):
    for module, roots in ROOTS.items():
        report = json.loads((folder/(module+'.json')).read_text(encoding='utf-8'))
        source = (folder/(module+'.lean')).read_bytes()
        raw = (folder/(module+'.log')).read_bytes()
        require(report['status'] == 'ok' and report['exit_code'] == 0, 'failed receipt')
        require(report['toolchain']['git'] == LEAN_GIT and report['mathlib_commit'] == MATHLIB_GIT,
                'dependency mismatch')
        require(sha(source) == report['source_sha256'] and sha(raw) == report['log_sha256'], 'hash mismatch')
        require(not re.search(rb'\b(?:sorry|sorryAx|admit|axiom|unsafe|native_decide)\b', source), 'forbidden source')
        actual = verdicts(raw.decode('utf-8').replace('\r\n', '\n'))
        require(set(actual) == set(roots) and actual == report['verdicts'], 'root verdict mismatch')
        print('VERIFIED_RECORDED', module, len(actual), flush=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--mathlib', type=Path)
    p.add_argument('--build-dir', type=Path)
    p.add_argument('--rebuild', action='store_true')
    a = p.parse_args()
    require(re.fullmatch(r'[0-9a-f]{40}', a.commit), 'full commit required')
    root = a.research.resolve()
    evidence = root/'evidence/extensions/sensitivity'
    check_evidence(evidence)
    # The existing source planner verifies every project module against the
    # specified Git tree and orders its imports before compilation.
    sys.path.insert(0, str(evidence))
    import build_analytic7 as planner
    planner.TARGETS = ('ShardedSimplicity',)
    ordered = planner.plan(root, a.commit, False)
    print('VERIFIED_SOURCE_CLOSURE', len(ordered), flush=True)
    if not a.rebuild:
        return
    require(a.mathlib and a.build_dir, 'rebuild requires mathlib and build directory')
    mathlib, build = a.mathlib.resolve(), a.build_dir.resolve()
    require(not a.build_dir.is_symlink() and (not build.exists() or not any(build.iterdir())), 'fresh build directory')
    lean, lake = shutil.which('lean'), shutil.which('lake')
    require(lean and lake and capture([lean, '--githash'], mathlib) == LEAN_GIT and
            'version 4.35.0,' in capture([lean, '--version'], mathlib), 'Lean version')
    require(capture(['git', 'rev-parse', 'HEAD'], mathlib) == MATHLIB_GIT and
            not capture(['git', 'status', '--porcelain', '--untracked-files=no'], mathlib), 'mathlib tree')
    build.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(json.loads(subprocess.check_output([lake, 'env', sys.executable, '-c',
        'import os,json; print(json.dumps({k:v for k,v in os.environ.items() if k.startswith("LEAN_")}))'],
        cwd=mathlib, text=True, encoding='utf-8')))
    env['LEAN_PATH'] = str(build)+os.pathsep+env.get('LEAN_PATH', '')
    results = []
    for name, source, _ in ordered:
        start = time.monotonic()
        run = subprocess.run([lean, '-j', '1', '-M', '2400', '-R', str(source.parent), '-o',
            str(build/(name+'.olean')), str(source)], cwd=mathlib, env=env, capture_output=True,
            timeout=1800, encoding='utf-8', errors='replace')
        log = (run.stdout+run.stderr).replace('\r\n', '\n')
        require(run.returncode == 0, 'kernel failure '+name+'\n'+log[-2000:])
        roots = verdicts(log)
        require(len(roots) == source.read_text(encoding='utf-8').count('#print axioms '), 'missing verdict '+name)
        if name in ROOTS:
            require(set(roots) == set(ROOTS[name]), 'changed theorem roots '+name)
        results.append(dict(module=name, source_sha256=sha(source.read_bytes()),
            object_sha256=sha((build/(name+'.olean')).read_bytes()), verdicts=roots,
            seconds=round(time.monotonic()-start, 3)))
        print('REBUILT', name, flush=True)
    (build/'rebuild-report.json').write_text(json.dumps(dict(commit=a.commit, lean=LEAN_GIT,
        mathlib=MATHLIB_GIT, modules=results), indent=2)+'\n', encoding='utf-8')

if __name__ == '__main__':
    main()
