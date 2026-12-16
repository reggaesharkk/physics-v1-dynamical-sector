"""Generate Lean applications of the step theorem to signed V47 row modules.

The resulting files import the original row and its supplemental shard. Their
kernel elaboration checks all the connections to the exact row declarations.
"""
import argparse
from pathlib import Path


def block_proof(f, total, width, lemma, name):
    lines = [f'  have {name} : ∀ k < {total}, {f} k = true := by',
             '    intro k hk']
    offsets = list(range(0, total, width))
    for off in offsets:
        n = min(width, total-off)
        if off != offsets[-1]:
            lines.append(f'    by_cases h{off} : k < {off+n}')
            lines.append(f'    · exact block_index {f} {n} {off} {lemma}_{off} k (by omega) (by omega)')
        else:
            lines.append(f'    exact block_index {f} {n} {off} {lemma}_{off} k (by omega) (by omega)')
    return '\n'.join(lines)


def source(k, shard):
    suf = f'{k:04d}'
    ds = block_proof('(fun i => jetStep D R true i)', 24, 4, 'jet_D', 'hDs')
    zs = block_proof('(fun i => jetStep J R true i)', 23, 4, 'jet_J', 'hZs')
    vs = block_proof('(fun i => varStep D.J V i)', 24, 2, 'var_V', 'hVs')
    ws = block_proof('(fun i => varStep J.J W i)', 23, 2, 'var_W', 'hWs')
    return f'''import WallVariationExistence
import WallTubeExistence
import StepBinding
import Row{suf}
import Step{shard:04d}

open FloquetV45 FloquetBridge
open FloquetV45.Row{suf}
open scoped BigOperators

namespace FloquetBound.Row{suf}

noncomputable section

theorem variation (α : ℝ → State)
    {{s : Set ℝ}} (hs : IsOpen s) {{a b : ℝ}} (hab : a < b) (hsub : Set.Icc a b ⊆ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField wall (α x)) x)
    (hx : StateRel X (α a)) (hh : Contains S h (b-a)) :
    ∃ B : Fin 3 → Fin 3 → ℝ → ℝ,
      (∀ i j, B i j a = if i = j then 1 else 0) ∧
      (∀ i j t, t ∈ Set.Icc a b → HasDerivAt (B i j)
        (∑ l, jac3 wall (α t).1 (α t).2.1 (α t).2.2 i l * B l j t) t) ∧
      MatRel expectedU (matrixList (fun i j => B i j b)) := by
{ds}
{zs}
{vs}
{ws}
  have hc := FloquetStepRows.checked_{suf}
  have hhe : FloquetStepRows.h_{suf} = h := rfl
  have he : expI (mul (pt FloquetStepRows.L_{suf}) h) = expectedExp := radius_ok.2.1
  have hV : atM V 0 = remainderMatrix (expI (mul (pt FloquetStepRows.L_{suf}) h)) := by
    rw [var_init.2.2.1, he]
    exact radius_ok.2.2.2.2
  have hl : |(mul (pt FloquetStepRows.L_{suf}) h).1| ≤ (S/2)*2^32 := by
    rw [← hhe]
    simpa only [FloquetTube.iabs, ← abs_eq_max_neg] using hc.2.2.2.2.2.1
  have hu : |(mul (pt FloquetStepRows.L_{suf}) h).2| ≤ (S/2)*2^32 := by
    rw [← hhe]
    simpa only [FloquetTube.iabs, ← abs_eq_max_neg] using hc.2.2.2.2.2.2.1
  obtain ⟨B, hBa, hB, ht⟩ := wall_variation_exists_sound D J X tube G h
    FloquetStepRows.L_{suf} V W α hs hab hsub hα hx hh hc.1 hc.2.1 hc.2.2.2.1 field_ok.2
    initial_ok.2.1 initial_ok.2.2 hDs hZs radius_ok.1 hc.2.2.2.2.1 hl hu hc.2.2.2.2.2.2.2 hV
    var_init.2.2.2 var_init.2.1 hVs hWs
  rw [endpoint_ok.2.1, endpoint_ok.2.2.2] at ht
  exact ⟨B, hBa, hB, ht⟩

theorem flow_variation (y : State) {{a b : ℝ}} (hab : a < b)
    (hy : StateRel X y) (hh : Contains S h (b-a)) :
    ∃ δ > (0:ℝ), ∃ α : ℝ → State, α a = y ∧
      (∀ t ∈ Set.Ioo (a-δ) (b+δ), HasDerivAt α (stateField wall (α t)) t) ∧
      ∃ B : Fin 3 → Fin 3 → ℝ → ℝ,
        (∀ i j, B i j a = if i = j then 1 else 0) ∧
        (∀ i j t, t ∈ Set.Icc a b → HasDerivAt (B i j)
          (∑ l, jac3 wall (α t).1 (α t).2.1 (α t).2.2 i l * B l j t) t) ∧
        MatRel expectedU (matrixList (fun i j => B i j b)) := by
  have hc := FloquetStepRows.checked_{suf}
  obtain ⟨δ, hδ, α, ha, hα⟩ := wall_solution_from_margin X tube G h y hab hy hh
    hc.1 hc.2.2.2.1 field_ok.2
  have hsub : Set.Icc a b ⊆ Set.Ioo (a-δ) (b+δ) := by
    intro t ht
    constructor <;> linarith [ht.1, ht.2]
  have hy' : StateRel X (α a) := ha.symm ▸ hy
  exact ⟨δ, hδ, α, ha, hα, variation α isOpen_Ioo hab hsub hα hy' hh⟩

#print axioms variation
#print axioms flow_variation
end
end FloquetBound.Row{suf}
'''


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--size', type=int, default=50)
    a = p.parse_args()
    if not (0 <= a.start < a.stop <= 2400 and a.size > 0):
        raise ValueError('range')
    a.out.mkdir(parents=True, exist_ok=False)
    for k in range(a.start, a.stop):
        shard = a.start + ((k-a.start)//a.size)*a.size
        (a.out/f'Bind{k:04d}.lean').write_text(source(k, shard), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
