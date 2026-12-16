"""Generate five exact real-flow bindings within one center block."""
import argparse
from pathlib import Path

from generate_center_block22 import require

WIDTH = 5

def render(first):
    require(type(first) is int and 0 <= first <= 2400-WIDTH and first % WIDTH == 0, 'batch index')
    block = (first//50)*50
    indices = range(first, first+WIDTH)
    module = lambda k: ('Neutral' if k < 73 else 'NeutralSplit')+f'{k:04d}'
    imports = [f'import CenterBlock{block:04d}']+[f'import {module(k)}' for k in indices]
    lines = imports + ['', f'namespace FloquetConcreteBatch.B{first:04d}',
        f'open FloquetBridge FloquetV45 FloquetReturnData.Block{block:04d}',
        'noncomputable section', 'set_option maxHeartbeats 20000000', '']
    for k in indices:
        i = k % 50
        lines += [f'def certificate_{k:04d} : StepCertificate (steps {i}).X (frames {i}).C',
            f'    (steps {i}).E (steps {i}).U nominalTime := by',
            f'  change StepCertificate FloquetV45.Row{k:04d}.X FloquetV45.Row{k:04d}.center',
            f'    FloquetV45.Row{k:04d}.expectedEnd FloquetV45.Row{k:04d}.expectedU nominalTime',
            f'  exact FloquetBound.Row{k:04d}.certified_step', '']
    lines += [f'#print axioms certificate_{k:04d}' for k in indices]
    lines += ['end', f'end FloquetConcreteBatch.B{first:04d}', '']
    return '\n'.join(lines)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--first', type=int, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    with a.out.open('x', encoding='utf-8', newline='\n') as f:
        f.write(render(a.first))

if __name__ == '__main__':
    main()
