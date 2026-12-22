module
public import ReturnBounds
public import Spectral
public import Monodromy

@[expose] public section


/-! The V37 bands imply transverse spectral stability for a matrix whose
neutral tangent and projected derivative have been identified. The flow
identification remains a separate obligation. -/
namespace FloquetBridge

theorem v37_transverse_stability {a b c d : ℝ} (h : v37Bands a b c d)
    {z u v : ℂ} (hn : u ≠ 0 ∨ v ≠ 0)
    (hu : (a:ℂ)*u + (b:ℂ)*v = z*u) (hv : (c:ℂ)*u + (d:ℂ)*v = z*v) : ‖z‖ < 1 :=
  eigenvalue_lt_one (v37_row_sums h).1 (v37_row_sums h).2 hn hu hv

/- This reduction exposes the outstanding identification hypotheses explicitly.
   The hypotheses are not discharged by the integer ledger. -/
theorem conditional_monodromy_reduction
    {m : Fin 3 → Fin 3 → ℂ} {p r x y w z : ℂ} {a b c d : ℝ}
    (hf₀ : m 0 0*p + m 0 1 + m 0 2*r = p)
    (hf₁ : m 1 0*p + m 1 1 + m 1 2*r = 1)
    (hf₂ : m 2 0*p + m 2 1 + m 2 2*r = r)
    (he₀ : m 0 0*x + m 0 1*y + m 0 2*w = z*x)
    (he₁ : m 1 0*x + m 1 1*y + m 1 2*w = z*y)
    (he₂ : m 2 0*x + m 2 1*y + m 2 2*w = z*w)
    (hn : x ≠ 0 ∨ y ≠ 0 ∨ w ≠ 0)
    (ha : m 0 0-p*m 1 0 = (a:ℂ)) (hb : m 0 2-p*m 1 2 = (b:ℂ))
    (hc : m 2 0-r*m 1 0 = (c:ℂ)) (hd : m 2 2-r*m 1 2 = (d:ℂ))
    (hBands : v37Bands a b c d) : z = 1 ∨ ‖z‖ < 1 := by
  by_cases hz : z = 1
  · exact Or.inl hz
  · right
    obtain ⟨hn', he₀', he₂'⟩ := transverse_eigen hf₀ hf₁ hf₂ he₀ he₁ he₂ hn hz
    rw [ha, hb] at he₀'
    rw [hc, hd] at he₂'
    exact v37_transverse_stability hBands hn' he₀' he₂'

#print axioms v37_transverse_stability
#print axioms conditional_monodromy_reduction
end FloquetBridge
end
