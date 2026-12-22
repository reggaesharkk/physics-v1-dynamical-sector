"""Recompile the checked tube and variational-step proofs from their sources."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

LEAN_GIT = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB_GIT = '56a005855ea17e0b0958f73ec801ae140b0a1679'
VARIATION = ('MatrixBridge', 'MatrixSemantics', 'JacobianBridge', 'JacobianCoefficients',
             'JetSemantics', 'VariationCertified', 'TangentTransport', 'LocalVariations')
STEPS = ('TubeInteger', 'TaylorCertification', 'TubeCertification', 'MatrixTaylor',
         'VariationBounds', 'VariationalRemainder', 'VariationStep', 'StepBinding',
         'LinearExistence', 'LinearExistenceOn', 'WallVariationExistence',
         'ShortFlow', 'ScaledWallFlow', 'WallTubeExistence')
AXIOM = re.compile(r"'([^']+)' depends on axioms: \[([^\]]*)\]")
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command, cwd, env=None, timeout=1800):
    return subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding='utf-8', errors='replace', timeout=timeout)


def main():
    here = Path(__file__).resolve().parent
    extensions = here.parent
    p = argparse.ArgumentParser()
    p.add_argument('--project', type=Path, default=here.parents[2])
    p.add_argument('--flow-source', type=Path, default=extensions/'local-flow'/'LocalFlow.lean')
    p.add_argument('--variation-dir', type=Path, default=extensions/'variation')
    p.add_argument('--steps-dir', type=Path, default=here)
    p.add_argument('--base-dir', type=Path,
                   help='compile base sources sequentially from this directory instead of lake build')
    p.add_argument('--pilot-dir', type=Path, help='directory containing Step0000 and Bind0000')
    p.add_argument('--pilot-row', type=Path, help='original Row0000.lean for the pilot binding')
    p.add_argument('--skip-build', action='store_true')
    p.add_argument('--report', type=Path)
    args = p.parse_args()
    project = args.project.resolve()
    lake = shutil.which('lake')
    require(lake is not None, 'lake not found')
    git = run([lake, 'env', 'lean', '--githash'], project)
    require(git.returncode == 0 and git.stdout.strip() == LEAN_GIT, 'Lean commit')
    mathlib = project/'.lake'/'packages'/'mathlib'
    if not mathlib.is_dir():
        mathlib = project
    head = run(['git', 'rev-parse', 'HEAD'], mathlib)
    require(head.returncode == 0 and head.stdout.strip() == MATHLIB_GIT, 'mathlib commit')
    if not args.skip_build and args.base_dir is None:
        build = run([lake, 'build'], project)
        require(build.returncode == 0, 'base build failed\n' + build.stdout[-4000:])
    sources = []
    if args.base_dir is not None:
        base, seen, active = args.base_dir.resolve(), set(), set()
        def visit(name):
            if name in seen:
                return
            require(name not in active, 'cyclic base import: ' + name)
            active.add(name)
            path = base/(name+'.lean')
            require(path.is_file(), 'missing base source: ' + name)
            for imp in re.findall(r'^import ([A-Za-z][A-Za-z0-9_]*)\s*$',
                                  path.read_text(encoding='utf-8'), re.M):
                if (base/(imp+'.lean')).is_file():
                    visit(imp)
            active.remove(name)
            seen.add(name)
            sources.append((name, path))
        visit('FloquetAnalysis')
    sources.append(('LocalFlow', args.flow_source.resolve()))
    sources += [(n, (args.variation_dir/(n+'.lean')).resolve()) for n in VARIATION]
    sources += [(n, (args.steps_dir/(n+'.lean')).resolve()) for n in STEPS]
    require((args.pilot_dir is None) == (args.pilot_row is None), 'both pilot arguments required')
    if args.pilot_dir is not None:
        pilot = args.pilot_dir.resolve()
        sources += [('Row0000', args.pilot_row.resolve()), ('Step0000', pilot/'Step0000.lean'),
                    ('Bind0000', pilot/'Bind0000.lean')]
    reports = []
    with tempfile.TemporaryDirectory(prefix='floquet-steps-') as temp:
        env = os.environ.copy()
        env['LEAN_PATH'] = temp + (os.pathsep + env['LEAN_PATH'] if env.get('LEAN_PATH') else '')
        for name, path in sources:
            source = path.read_text(encoding='utf-8')
            require(not re.search(r'\b(?:sorry|sorryAx|admit|axiom|unsafe|native_decide)\b', source),
                    'forbidden token: ' + name)
            start = time.monotonic()
            result = run([lake, 'env', 'lean', '-j', '1', '-M', '2400', '-R', str(path.parent),
                          '-o', str(Path(temp)/(name+'.olean')), str(path)], project, env)
            output = ' '.join(result.stdout.split())
            verdicts = AXIOM.findall(output)
            require(result.returncode == 0 and 'sorryAx' not in output and 'error:' not in output,
                    'kernel failed: ' + name + '\n' + result.stdout[-4000:])
            require(len(verdicts) == source.count('#print axioms ') and
                    all(set(a.split(', ')) <= ALLOWED for _, a in verdicts), 'axiom verdict: ' + name)
            reports.append(dict(module=name, source_sha256=sha(path), kernel_exit=0,
                elapsed_seconds=round(time.monotonic()-start, 3),
                axiom_verdicts=[dict(root=n, axioms=a.split(', ')) for n, a in verdicts]))
            print('ACCEPTED', name, len(verdicts), flush=True)
    report = dict(lean_git=LEAN_GIT, mathlib_git=MATHLIB_GIT, modules=reports)
    if args.report:
        require(not args.report.exists(), 'report already exists')
        args.report.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
