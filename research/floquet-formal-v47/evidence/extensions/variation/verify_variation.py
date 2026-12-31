"""Recompile the separately published flow and variation proofs."""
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
MODULES = ('MatrixBridge', 'MatrixSemantics', 'JacobianBridge',
           'JacobianCoefficients', 'JetSemantics', 'VariationCertified',
           'TangentTransport', 'LocalVariations')
AXIOM = re.compile(r"'([^']+)' depends on axioms: \[([^\]]*)\]")
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command, cwd, env=None):
    return subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding='utf-8', errors='replace')


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', type=Path, default=here.parents[2])
    parser.add_argument('--skip-build', action='store_true')
    parser.add_argument('--local-flow', type=Path)
    parser.add_argument('--only', choices=MODULES, nargs='+')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    project = args.project.resolve()
    lake = shutil.which('lake')
    require(lake is not None, 'lake not found')
    git = run([lake, 'env', 'lean', '--githash'], project)
    require(git.returncode == 0 and LEAN_GIT in git.stdout, 'Lean commit')
    mathlib = project / '.lake' / 'packages' / 'mathlib'
    if not mathlib.is_dir():
        mathlib = project
    head = run(['git', 'rev-parse', 'HEAD'], mathlib)
    require(head.returncode == 0 and head.stdout.strip() == MATHLIB_GIT, 'mathlib commit')
    if not args.skip_build:
        result = run([lake, 'build'], project)
        require(result.returncode == 0, 'base build failed')
    sources = []
    if not args.only:
        sources.append(('LocalFlow', (args.local_flow.resolve() if args.local_flow else
                                      here.parent / 'local-flow' / 'LocalFlow.lean')))
    sources += [(name, here / (name + '.lean')) for name in (args.only or MODULES)]
    reports = []
    with tempfile.TemporaryDirectory(prefix='floquet-variation-') as temp:
        env = os.environ.copy()
        env['LEAN_PATH'] = temp + (os.pathsep + env['LEAN_PATH'] if env.get('LEAN_PATH') else '')
        for name, path in sources:
            source = path.read_text(encoding='utf-8')
            require(not re.search(r'\b(?:sorry|sorryAx|admit|axiom|unsafe|native_decide)\b',
                                  source), 'forbidden source token: ' + name)
            start = time.monotonic()
            result = run([lake, 'env', 'lean', '-j', '1', '-R', str(path.parent),
                          '-o', str(Path(temp) / (name + '.olean')), str(path)], project, env)
            output = ' '.join(result.stdout.split())
            verdicts = AXIOM.findall(output)
            if result.returncode != 0:
                print(result.stdout, flush=True)
            require(result.returncode == 0 and 'sorryAx' not in output and 'error:' not in output,
                    'kernel failed: ' + name)
            require(len(verdicts) == source.count('#print axioms ') and
                    all(set(a.split(', ')) <= ALLOWED for _, a in verdicts),
                    'axiom verdict failed: ' + name)
            reports.append(dict(module=name, source_sha256=sha(path), kernel_exit=result.returncode,
                                elapsed_seconds=round(time.monotonic()-start, 3),
                                axiom_verdicts=[dict(root=n, axioms=a.split(', ')) for n, a in verdicts]))
            print('ACCEPTED', name, len(verdicts), flush=True)
    report = dict(lean_git=LEAN_GIT, mathlib_git=MATHLIB_GIT, modules=reports)
    if args.report:
        require(not args.report.exists(), 'report already exists')
        args.report.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
