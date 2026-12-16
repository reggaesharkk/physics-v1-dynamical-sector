"""Share the checked V46 arithmetic core and the common wall constant."""
import re
from pathlib import Path

END = 'end FloquetV45'

def core_from_pilot(source):
    prefix, _ = source.split(END, 1)
    r = re.search(r'(?m)^def R : Iv := (.+)$', source)
    if not r:
        raise ValueError('missing wall constant')
    return (prefix + '\n' +
            'def wallR : Iv := ' + r[1].strip() + '\n' +
            'theorem wallR_eq : wallR = divI (q 1) (mul (q 2) (tanhI (q 1))) := by decide +kernel\n' +
            END + '\n')

def share(source, index, expected_wall):
    prefix, row = source.split(END, 1)
    if not prefix.startswith('import Std'):
        raise ValueError('unexpected core')
    match = re.search(r'(?m)^def R : Iv := (.+)$', row)
    if not match or match[1].strip() != expected_wall:
        raise ValueError('wall constant differs')
    row = row.replace('namespace FloquetV45', f'namespace FloquetV45.Row{index:04d}', 1)
    row = row.replace(END, f'end FloquetV45.Row{index:04d}', 1)
    row = row[:row.index('namespace FloquetV45.Row')] + row[row.index('namespace FloquetV45.Row'):]
    row, n = re.subn(r'(?m)^def R : Iv := .+$', 'def R : Iv := wallR', row, count=1)
    if n != 1:
        raise ValueError('wall rewrite')
    old = 'theorem field_ok : R = divI (q 1) (mul (q 2) (tanhI (q 1))) ∧ field tube R = G := by decide +kernel'
    new = 'theorem field_ok : R = divI (q 1) (mul (q 2) (tanhI (q 1))) ∧ field tube R = G :=\n  ⟨wallR_eq, by decide +kernel⟩'
    if row.count(old) != 1:
        raise ValueError('field proof shape')
    row = row.replace(old, new)
    if not re.search(rf'(?m)^theorem pilot_{index}_pass :', row):
        raise ValueError('root missing')
    return 'import FloquetCore\n' + (
        'set_option maxRecDepth 1000\nset_option maxHeartbeats 20000000\n' + row)

def statement(source, index):
    pattern = rf'(?ms)^theorem pilot_{index}_pass :\s*(.*?)\s*:=\s*\n'
    found = re.search(pattern, source)
    if not found:
        raise ValueError('root statement missing')
    return found[1].strip()

def wall(source):
    found = re.search(r'(?m)^def R : Iv := (.+)$', source)
    if not found:
        raise ValueError('wall missing')
    return found[1].strip()
