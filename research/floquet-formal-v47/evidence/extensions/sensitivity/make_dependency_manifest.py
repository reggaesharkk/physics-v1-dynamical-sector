"""Bind a pinned analytic source plan to the objects used by the runner."""
import argparse
import hashlib
import json
from pathlib import Path

from build_analytic7 import LEAN_GIT, MATHLIB_GIT, plan


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--build-dir', type=Path, action='append', required=True)
    p.add_argument('--build-report', type=Path)
    p.add_argument('--existing-local-build', action='store_true')
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    if a.out.exists() or bool(a.build_report) == a.existing_local_build:
        raise ValueError('provide a fresh output and exactly one build provenance option')
    ordered = plan(a.research.resolve(), a.commit)
    modules = []
    for name, path, _ in ordered:
        obj = next((d/(name+'.olean') for d in a.build_dir if (d/(name+'.olean')).is_file()), None)
        if obj is None:
            raise ValueError('missing object '+name)
        modules.append(dict(module=name, source_sha256=sha(path), olean_sha256=sha(obj)))
    if a.build_report:
        report = json.loads(a.build_report.read_text(encoding='utf-8'))
        if (report['commit'], report['lean'], report['mathlib']) != (a.commit, LEAN_GIT, MATHLIB_GIT):
            raise ValueError('build report identity')
        if [{k: r[k] for k in ('module', 'source_sha256', 'olean_sha256')} for r in report['modules']] != modules:
            raise ValueError('build report differs from objects')
    payload = dict(version=1, source_commit=a.commit, lean_git=LEAN_GIT, mathlib_git=MATHLIB_GIT,
                   origin='fresh_build_report' if a.build_report else 'existing_local_build', modules=modules)
    if a.build_report:
        payload['build_report_sha256'] = sha(a.build_report)
    a.out.write_text(json.dumps(payload, sort_keys=True, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    print('BOUND_OBJECTS', len(modules))


if __name__ == '__main__':
    main()
