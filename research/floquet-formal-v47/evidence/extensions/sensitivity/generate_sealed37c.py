"""Generate module-system interfaces for a separately checked Lean port.

Original declarations and statements are preserved. The chunk's private imports
and unexposed definition values stay behind its public interface.
"""
import re


def port(source):
    lines = source.splitlines()
    imports = [i for i,line in enumerate(lines) if re.match(r'^import\s+',line)]
    for i in imports:
        lines[i] = 'public '+lines[i]
    position = imports[-1]+1 if imports else 0
    lines[position:position] = ['', '@[expose] public section', '']
    return 'module\n'+'\n'.join(lines)+'\nend\n'


def promote(source, name):
    pattern = r'(?m)^private ((?:noncomputable )?def) ([A-Za-z_][A-Za-z_0-9\']*)'
    names = [(m.group(1),m.group(2)) for m in re.finditer(pattern,source)]
    for kind, old in names:
        new = 'ported'+name+'_'+old
        source = re.sub(r"(?<![\w'])"+re.escape(old)+r"(?![\w'])",new,source)
        source = source.replace('private '+kind+' '+new,kind+' '+new)
    return source


def core(source, name):
    result = port(source)
    if name == 'HornerBridge':
        return promote(result,name)
    if name in ('SignedReturn','SignedReturnBounds','ReturnSecant'):
        pattern = r'(?m)^(\s*)private ((?:(?:noncomputable )?def|theorem|lemma)) ([A-Za-z_][A-Za-z_0-9\']*)'
        names = [(m.group(2),m.group(3)) for m in re.finditer(pattern,result)]
        for kind,old in names:
            new = 'ported'+name+'_'+old
            result = re.sub(r"(?<![\w'])"+re.escape(old)+r"(?![\w'])",new,result)
            result = result.replace('private '+kind+' '+new,kind+' '+new)
    return result


def chunk(source):
    lines = source.splitlines()
    imports = [i for i, line in enumerate(lines) if re.match(r'^import\s+', line)]
    centers = [i for i in imports if re.fullmatch(r'import CenterBlock\d{4}',lines[i])]
    if len(centers) != 1:
        raise ValueError('center import')
    lines[centers[0]] = 'public '+lines[centers[0]]
    # The row and its integer bridge name the same tube. Lean must reduce both
    # aliases when checking the flow certificate in a module.
    lines = [re.sub(r'^def (tube(?:_\d{4})?)(?=\s|:)',r'@[expose] def \1',line) for line in lines]
    lines[imports[-1]+1:imports[-1]+1] = ['', 'public section', '']
    return 'module\n'+'\n'.join(lines)+'\nend\n'


def shard(first, count):
    if not (type(first) is int and type(count) is int and count > 0 and first >= 0 and
            first+count <= 2400 and first//50 == (first+count-1)//50 and first % 2 == count % 2 == 0):
        raise ValueError('slice')
    block, offset = first//50*50, first%50
    starts = range(first,first+count,2)
    lines = ['module', f'public import CenterBlock{block:04d}']+[f'import Chunk{k:04d}' for k in starts]
    namespace = f'FloquetRealShard.B{first:04d}'
    index = 'i' if not offset else f'({offset} + i)'
    lines += ['', 'public section', f'namespace {namespace}',
        f'open FloquetBridge FloquetV45 FloquetReturnData.Block{block:04d}',
        'noncomputable section', 'set_option maxHeartbeats 20000000', '',
        f'def certs : ∀ i < {count}, StepCertificate (steps {index}).X (frames {index}).C',
        f'    (steps {index}).E (steps {index}).U nominalTime := by',
        '  intro i hi', '  interval_cases i']
    for k in range(first,first+count):
        first2 = k-k%2
        lines.append(f'  · exact FloquetConcreteChunk.C{first2:04d}.certificate_{k:04d}')
    lines += ['', f'#print axioms {namespace}.certs', 'end', f'end {namespace}', 'end', '']
    return '\n'.join(lines)


def final():
    lines = ['module','public import ConcreteLedger28']+[f'import RealShard{b*50:04d}' for b in range(48)]
    lines += ['', 'public section', 'namespace FloquetConcreteLedger',
        'open FloquetV45 FloquetReturnData', 'noncomputable section',
        'set_option maxHeartbeats 20000000', '', 'theorem verified_floquet_stability :',
        '    sectionPeriodicSimpleConclusion ((2400:ℝ)*nominalTime) := by',
        '  apply concrete_if_steps', '  intro b hb', '  interval_cases b']
    lines += [f'  · exact FloquetRealShard.B{b*50:04d}.certs' for b in range(48)]
    lines += ['', '#print axioms verified_floquet_stability', 'end', 'end FloquetConcreteLedger', 'end', '']
    return '\n'.join(lines)
