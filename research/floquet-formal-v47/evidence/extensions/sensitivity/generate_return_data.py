"""Extract only mathematical return data from the pinned private checkpoint.

The generated Lean file contains no private paths or unrelated archive members.
The caller must review it before publishing it.
"""
import argparse
from pathlib import Path
import sys


def literal(value):
    if type(value) is int:
        return str(value)
    if isinstance(value, (list, tuple)) and len(value) == 2 and all(type(x) is int for x in value):
        return f'({value[0]}, {value[1]})'
    if isinstance(value, (list, tuple)):
        return '['+', '.join(literal(x) for x in value)+']'
    raise ValueError('invalid integer literal')


def render(data):
    if data['bits'] != 192 or data['nominal_steps'] != 2400 or data['order'] != 24:
        raise ValueError('unexpected configuration')
    r = data['return']
    fields = [('endBox', 'Vec', data['final_box']), ('initialBox', 'Vec', data['initial_Y']),
              ('capTube', 'Vec', r['cap_tube']), ('capH', 'Iv', data['cap']),
              ('stepH', 'Iv', data['h']), ('radiusI', 'Iv', data['radius']),
              ('finalW', 'Mat', data['records'][-1]['next_W'])]
    text = ['import CanonicalWallFlow', 'import CertifiedFloquet',
            'import Mathlib.Tactic.NormNum', 'set_option maxRecDepth 1000',
            'set_option maxHeartbeats 20000000', 'namespace FloquetReturnData', 'open FloquetV45']
    text += [f'def {name} : {typ} := {literal(value)}' for name, typ, value in fields]
    text += ['def capG : Vec := FloquetV45.field capTube wallR',
             'theorem cap_checks : FloquetTube.marginCheck (FloquetTube.inflate endBox) capTube capG capH ∧\n'
             '    FloquetTube.rangeCheck capTube ∧ 0 < (FloquetV45.atV capG 1).1 := by decide +kernel',
             'theorem cap_duration : FloquetBridge.Contains S capH ((1:ℝ)/10^7) := by\n'
             '  norm_num [FloquetBridge.Contains, S, capH]',
             'theorem step_duration : FloquetBridge.Contains S stepH ((9302297677999547:ℝ)/10^15/2400) := by\n'
             '  norm_num [FloquetBridge.Contains, S, stepH]',
             'noncomputable def initialPoint : FloquetBridge.State := ((8291017120878279:ℝ)/10^16, 1,\n'
             '    (5549094834380998:ℝ)/10^15)',
             'theorem initial_contains : FloquetBridge.StateRel initialBox initialPoint := by\n'
             '  norm_num [FloquetBridge.StateRel, FloquetBridge.Contains, FloquetBridge.State,\n'
             '    initialPoint, initialBox, FloquetV45.atV, S]',
             '#print axioms cap_checks', '#print axioms cap_duration', '#print axioms step_duration',
             '#print axioms initial_contains', 'end FloquetReturnData', '']
    return '\n'.join(text)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--project', required=True, type=Path)
    p.add_argument('--checkpoint', required=True)
    p.add_argument('--out', required=True, type=Path)
    a = p.parse_args()
    sys.path.insert(0, str(a.project.resolve()))
    from generate import Dataset
    if a.out.exists():
        raise ValueError('output exists')
    ds = Dataset(a.checkpoint)
    try:
        a.out.write_text(render(ds.data), encoding='utf-8', newline='\n')
    finally:
        ds.close()
