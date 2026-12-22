"""Generate bounded certificate groups and the unconditional return theorem."""
def group(g):
    if type(g) is not int or not 0 <= g < 12: raise ValueError('group')
    lo, hi = 4*g, 4*g+4
    name = f'G{lo*50:04d}'
    lines = ['module', 'public import ConcreteLedger28']
    lines += [f'import RealShard{b*50:04d}' if b < 5 else f'import WideShard{b*50:04d}' for b in range(lo, hi)]
    lines += ['', 'public section', f'namespace FloquetCertGroup.{name}',
              'open FloquetBridge FloquetV45 FloquetConcreteLedger', 'noncomputable section',
              'set_option maxHeartbeats 20000000', '',
              'theorem certs (b : ℕ) (hl : ' + str(lo) + ' ≤ b) (hu : b < ' + str(hi) + ') :',
              '    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by',
              '  interval_cases b']
    lines += [f'  · exact FloquetRealShard.B{b*50:04d}.certs' if b < 5 else
              f'  · exact FloquetWideShard.B{b*50:04d}.certs' for b in range(lo, hi)]
    return '\n'.join(lines + ['', f'#print axioms FloquetCertGroup.{name}.certs', 'end',
                              f'end FloquetCertGroup.{name}', 'end', ''])

def final():
    lines = ['import ReturnLedger56'] + [f'import CertGroup{g*200:04d}' for g in range(12)]
    lines += ['', 'namespace FloquetConcreteLedger', 'open FloquetV45 FloquetReturnData',
              'noncomputable section', 'set_option maxHeartbeats 20000000', '',
              'theorem verified_floquet_return :',
              '    sectionPeriodicReturnSimpleConclusion ((2400:ℝ)*nominalTime) := by',
              '  apply concrete_return_if_steps', '  intro b hb',
              '  have h : b / 4 < 12 := by omega', '  generalize hg : b / 4 = g at h',
              '  have hl : 4*g ≤ b := by omega', '  have hu : b < 4*g+4 := by omega',
              '  interval_cases g']
    lines += [f'  · exact FloquetCertGroup.G{g*200:04d}.certs b hl hu' for g in range(12)]
    return '\n'.join(lines + ['', '#print axioms verified_floquet_return', 'end',
                              'end FloquetConcreteLedger', ''])

if __name__ == '__main__':
    print(final(), end='')
