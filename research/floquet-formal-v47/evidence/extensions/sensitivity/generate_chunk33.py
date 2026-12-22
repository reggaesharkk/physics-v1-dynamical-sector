"""Combine five exact row and flow declarations into one kernel module."""
import re

from generate_center_block22 import require
from split_source14 import render as split_source, roots as step_roots

WIDTH = 2

def batch_source(first):
    block = first//50*50
    indices = range(first, first+WIDTH)
    lines = [f'import CenterBlock{block:04d}']+[f'import NeutralSplit{k:04d}' for k in indices]
    lines += ['', f'namespace FloquetConcreteChunk.C{first:04d}',
        f'open FloquetBridge FloquetV45 FloquetReturnData.Block{block:04d}',
        'noncomputable section', 'set_option maxHeartbeats 20000000', '']
    for k in indices:
        i = k % 50
        lines += [f'def certificate_{k:04d} : StepCertificate (steps {i}).X (frames {i}).C',
            f'    (steps {i}).E (steps {i}).U nominalTime := by',
            f'  change StepCertificate FloquetV45.Row{k:04d}.X FloquetV45.Row{k:04d}.center',
            f'    FloquetV45.Row{k:04d}.expectedEnd FloquetV45.Row{k:04d}.expectedU nominalTime',
            f'  exact FloquetBound.Row{k:04d}.certified_step', '']
    return '\n'.join(lines+['end', f'end FloquetConcreteChunk.C{first:04d}', ''])

def render(first, rows, templates):
    require(first % WIDTH == 0 and 0 <= first <= 2400-WIDTH and len(rows) == WIDTH, 'chunk range')
    texts = []
    for k, raw in zip(range(first, first+WIDTH), rows, strict=True):
        text = raw.decode('utf-8').replace('\r\n', '\n')
        split, _ = split_source(k, text, templates)
        texts.extend((text, split))
    texts.append(batch_source(first))
    imports, bodies = [], []
    for source in texts:
        body = []
        for line in source.splitlines():
            if line.startswith('import '):
                for name in line[7:].split():
                    if not re.fullmatch(r'(?:Row|NeutralSplit)[0-9]{4}', name) and name not in imports:
                        imports.append(name)
            elif not line.startswith('#print axioms '):
                body.append(line)
        bodies.append('section\n'+'\n'.join(body)+'\nend')
    expected = [n for k in range(first, first+WIDTH) for n in step_roots(k)]
    expected += [f'FloquetConcreteChunk.C{first:04d}.certificate_{k:04d}' for k in range(first, first+WIDTH)]
    source = '\n'.join('import '+n for n in imports)+'\n\n'+'\n\n'.join(bodies)+'\n\n'
    source += '\n'.join('#print axioms '+n for n in expected)+'\n'
    return source, expected
