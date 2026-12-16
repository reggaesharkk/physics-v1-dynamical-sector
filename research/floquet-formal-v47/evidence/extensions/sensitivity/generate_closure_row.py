"""Build one kernel-linked real-flow certificate from a signed root source."""
import re
from pathlib import Path

from generate_step_bindings import source as step_binding


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def without_imports(text):
    return re.sub(r'(?m)^import [^\n]*\n', '', text.replace('\r\n', '\n'))


def render(k, row_source, templates):
    require(0 <= k < 2400 and row_source.startswith('import FloquetCore'), 'row source')
    s = f'{k:04d}'
    found = re.findall(r'rowNorm \(atM D\.J 0\) = ([0-9]+) ∧ expI ', row_source)
    require(len(found) == 2 and len(set(found)) == 1, 'Jacobian bound')
    l = found[0]
    step = f'''
namespace FloquetStepRows
def X_{s} := FloquetV45.Row{s}.X
def center_{s} := FloquetV45.Row{s}.center
def tube_{s} := FloquetV45.Row{s}.tube
def G_{s} := FloquetV45.Row{s}.G
def h_{s} := FloquetV45.Row{s}.h
def L_{s} : Int := {l}
theorem checked_{s} : FloquetTube.marginCheck X_{s} tube_{s} G_{s} h_{s} ∧
    FloquetTube.rangeCheck X_{s} ∧ FloquetTube.rangeCheck center_{s} ∧
    FloquetTube.rangeCheck tube_{s} ∧ 0 ≤ L_{s} ∧
    FloquetTube.iabs (FloquetV45.mul (FloquetV45.pt L_{s}) h_{s}).1 ≤ (FloquetV45.S/2)*2^32 ∧
    FloquetTube.iabs (FloquetV45.mul (FloquetV45.pt L_{s}) h_{s}).2 ≤ (FloquetV45.S/2)*2^32 ∧
    2*L_{s}*h_{s}.2 < FloquetV45.S*FloquetV45.S := by decide +kernel
#print axioms checked_{s}
end FloquetStepRows
namespace FloquetInflatedRows
theorem checked_{s} : FloquetTube.marginCheck (FloquetTube.inflate FloquetStepRows.X_{s})
    FloquetStepRows.tube_{s} FloquetStepRows.G_{s} FloquetStepRows.h_{s} := by decide +kernel
#print axioms checked_{s}
end FloquetInflatedRows
'''
    center = without_imports((templates/'CanonicalCenter0000.lean').read_text(encoding='utf-8')).replace('0000', s)
    final = without_imports((templates/'CanonicalStep0000.lean').read_text(encoding='utf-8')).replace('0000', s)
    header = ('import CanonicalWallFlow\nimport WallVariationExistence\n'
              'import WallTubeExistence\nimport StepBinding\nimport InflatedInteger\n')
    return (header + without_imports(row_source) + '\n' + step + '\n' +
            without_imports(step_binding(k, k)) + '\n' + center + '\n' + final)


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--index', type=int, required=True)
    p.add_argument('--row', type=Path, required=True)
    p.add_argument('--templates', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    require(not a.out.exists(), 'output already exists')
    a.out.write_text(render(a.index, a.row.read_text(encoding='utf-8'), a.templates),
                     encoding='utf-8', newline='\n')
