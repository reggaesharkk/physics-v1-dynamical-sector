"""Generate wider declarations without changing any original step statements."""
def starts(block):
    if type(block) is not int or not 5 <= block < 48:
        raise ValueError('block')
    first, end = block * 50, (block + 1) * 50
    result = []
    while first < end:
        result.append(first)
        first += width(first)
    return result

def width(first):
    if (type(first) is not int or not 250 <= first < 2400 or first % 2 or
            (first % 4 and first % 50 != 0)):
        raise ValueError('start')
    return min(4 - first % 4, 50 - first % 50)

def chunk(first, rows, templates):
    import generate_chunk33 as original
    n = width(first)
    if len(rows) != n:
        raise ValueError('rows')
    saved = original.WIDTH
    try:
        original.WIDTH = n
        return original.render(first, rows, templates)
    finally:
        original.WIDTH = saved

def shard(block):
    groups = list(starts(block))
    first = block * 50
    lines = ['module', f'public import CenterBlock{first:04d}']
    lines += [f'import WideChunk{k:04d}' for k in groups]
    ns = f'FloquetWideShard.B{first:04d}'
    lines += ['', 'public section', f'namespace {ns}',
              f'open FloquetBridge FloquetV45 FloquetReturnData.Block{first:04d}',
              'noncomputable section', 'set_option maxHeartbeats 20000000', '',
              'def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C',
              '    (steps i).E (steps i).U nominalTime := by', '  intro i hi', '  interval_cases i']
    for i in range(50):
        k = first + i
        group = next(g for g in groups if g <= k < g + width(g))
        lines.append(f'  · exact FloquetConcreteChunk.C{group:04d}.certificate_{k:04d}')
    return '\n'.join(lines + ['', f'#print axioms {ns}.certs', 'end', f'end {ns}', 'end', ''])

def final():
    lines = ['module', 'public import ConcreteLedger28']
    lines += [f'import RealShard{b*50:04d}' if b < 5 else f'import WideShard{b*50:04d}' for b in range(48)]
    lines += ['', 'public section', 'namespace FloquetConcreteLedger',
              'open FloquetV45 FloquetReturnData', 'noncomputable section',
              'set_option maxHeartbeats 20000000', '', 'theorem verified_floquet_stability :',
              '    sectionPeriodicSimpleConclusion ((2400:ℝ)*nominalTime) := by',
              '  apply concrete_if_steps', '  intro b hb', '  interval_cases b']
    lines += [f'  · exact FloquetRealShard.B{b*50:04d}.certs' if b < 5 else
              f'  · exact FloquetWideShard.B{b*50:04d}.certs' for b in range(48)]
    return '\n'.join(lines + ['', '#print axioms verified_floquet_stability', 'end',
                              'end FloquetConcreteLedger', 'end', ''])
