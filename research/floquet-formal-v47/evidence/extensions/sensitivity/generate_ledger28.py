"""Generate the concrete frame ledger and prove all joins and end identities."""
import argparse
from pathlib import Path

from generate_center_block22 import require

def render():
    tags = [f'{b*50:04d}' for b in range(48)]
    blocks = [f'FloquetReturnData.Block{tag}' for tag in tags]
    lines = ['import ShardedSimplicity'] + [f'import CenterBlock{tag}' for tag in tags]
    lines += ['', '/-! Concrete affine frames, joins and endpoint identities. -/',
        'namespace FloquetConcreteLedger', 'open FloquetBridge FloquetV45 FloquetReturnData',
        'noncomputable section', 'set_option maxHeartbeats 20000000', '']
    for field, typ in (('frames', 'LedgerFrame'), ('steps', 'LedgerStep'), ('centers', 'State')):
        values = ', '.join(f'{b}.{field}' for b in blocks)
        lines += [f'def {field} (b : ℕ) : ℕ → {typ} :=',
                  f'  ([{values}] : List (ℕ → {typ}))[b]?.getD {blocks[0]}.{field}', '']
    for k in range(47):
        lines += [f'private theorem join_{k:02d} : {blocks[k]}.frames 50 = {blocks[k+1]}.frames 0 := by rfl']
    lines += ['', 'theorem joins : ∀ b < 47, frames b 50 = frames (b+1) 0 := by',
              '  intro b hb', '  interval_cases b']
    lines += [f'  · exact join_{k:02d}' for k in range(47)]
    lines += ['', f'def last : LedgerFrame := {blocks[-1]}.frames 50',
              'def lastCenter : State := pointCenter last.C',
              'theorem finish : frames 47 50 = last := rfl',
              'theorem last_rel : VecRel last.C (stateList lastCenter) := by',
              '  exact (center_check_sound (C := last.C) (X := last.C) (by decide +kernel)).1', '']
    for name, statement, field in (
        ('checks', 'frameCheck sectionOffsets (frames b i) (steps b i) (frames b (i+1))', 'checks'),
        ('center_rel', 'VecRel (frames b i).C (stateList (centers b i))', 'center_rel'),
        ('inside', 'centers b i ∈ stateBox (steps b i).X', 'inside'),
        ('lengths', '(steps b i).E.length = 3', 'lengths')):
        lines += [f'theorem {name} : ∀ b < 48, ∀ i < 50, {statement} := by',
                  '  intro b hb', '  interval_cases b']
        lines += [f'  · exact {b}.{field}' for b in blocks]
        lines += ['']
    lines += ['theorem initial_identity : (frames 0 0).W = eye := by',
              '  change FloquetAffineBlock0000.W_0000 = eye', '  decide +kernel', '',
              'theorem initial_offset : VecRel (frames 0 0).D (stateList (initialPoint-centers 0 0)) := by',
              '  change VecRel FloquetAffineBlock0000.D_0000',
              '    (stateList (initialPoint-pointCenter FloquetAffineBlock0000.C_0000))',
              '  norm_num [VecRel, stateList, pointCenter, initialPoint, FloquetAffineBlock0000.C_0000,',
              '    FloquetAffineBlock0000.D_0000, atV, Contains, S]', '',
              'theorem terminal_end : endBox = va (va last.C (FloquetAffine.mv last.W sectionOffsets)) last.D := by',
              '  change endBox = va (va FloquetAffineBlock2350.NC_2399',
              '    (FloquetAffine.mv FloquetAffineBlock2350.NW_2399 sectionOffsets)) FloquetAffineBlock2350.ND_2399',
              '  decide +kernel', '',
              'theorem terminal_center : centerEndBox = va last.C last.D := by',
              '  change centerEndBox = va FloquetAffineBlock2350.NC_2399 FloquetAffineBlock2350.ND_2399',
              '  decide +kernel', '',
              'theorem terminal_matrix : last.W = finalW := by',
              '  change FloquetAffineBlock2350.NW_2399 = finalW', '  decide +kernel', '',
              'theorem concrete_if_steps',
              '    (certs : ∀ b < 48, ∀ i < 50,',
              '      StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime) :',
              '    sectionPeriodicSimpleConclusion ((2400:ℝ)*nominalTime) := by',
              '  exact sharded_floquet_simple frames steps last centers lastCenter joins finish checks certs',
              '    center_rel last_rel inside lengths initial_identity initial_offset terminal_end terminal_center',
              '    terminal_matrix (by norm_num [nominalTime]) (by norm_num [capD, nominalTime])', '']
    for n in ('joins', 'checks', 'center_rel', 'last_rel', 'inside', 'lengths', 'initial_identity', 'initial_offset',
              'terminal_end', 'terminal_center', 'terminal_matrix', 'concrete_if_steps'):
        lines.append(f'#print axioms {n}')
    return '\n'.join(lines+['end', 'end FloquetConcreteLedger', ''])

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    with a.out.open('x', encoding='utf-8', newline='\n') as f:
        f.write(render())

if __name__ == '__main__':
    main()
