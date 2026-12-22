module
public import PeriodicFloquet

@[expose] public section


/-! The affine ledger covers a transverse disk in the section.  Its zero-width
    normal interval is intentional.  The step certificates already give ambient
    Fréchet derivatives at every covered point. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric
noncomputable section

def sectionDomain : Set State :=
  {x | x.2.1 = 1} ∩ closedBall initialPoint ((1:ℝ)/10^10)

theorem sectionDomain_convex : Convex ℝ sectionDomain := by
  apply Convex.inter _ (convex_closedBall _ _)
  intro x hx y hy a b ha hb hab
  change a*x.2.1 + b*y.2.1 = 1
  change x.2.1 = 1 at hx
  change y.2.1 = 1 at hy
  rw [hx, hy]
  linarith

theorem sectionEmbed_mem_domain (u : SectionPlane)
    (hu : u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10)) :
    sectionEmbed u ∈ sectionDomain := by
  refine ⟨rfl, ?_⟩
  rw [mem_closedBall, dist_eq_norm] at *
  change ‖sectionEmbed u - sectionEmbed (sectionRead initialPoint)‖ ≤ _
  rw [sectionEmbed_distance]
  exact hu

theorem sectionDomain_offsets (rad : ℤ)
    (hrad : ((1:ℝ)/10^10)*(S:ℝ) ≤ (rad:ℝ)) {x : State} (hx : x ∈ sectionDomain) :
    VecRel [sym rad, q 0, sym rad] (stateList (x-initialPoint)) := by
  have hS : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  obtain ⟨hy, hn⟩ := hx
  rw [mem_closedBall, dist_eq_norm] at hn
  change max |x.1-initialPoint.1|
    (max |x.2.1-initialPoint.2.1| |x.2.2-initialPoint.2.2|) ≤ (1:ℝ)/10^10 at hn
  have h0 : |x.1-initialPoint.1| ≤ (1:ℝ)/10^10 := (le_max_left _ _).trans hn
  have h2 : |x.2.2-initialPoint.2.2| ≤ (1:ℝ)/10^10 :=
    (le_max_right _ _).trans ((le_max_right _ _).trans hn)
  have aux {z : ℝ} (hz : |z| ≤ (1:ℝ)/10^10) : Contains S (sym rad) z := by
    obtain ⟨hl, hu⟩ := abs_le.mp hz
    have hl' := mul_le_mul_of_nonneg_right hl hS.le
    have hu' := mul_le_mul_of_nonneg_right hu hS.le
    change ((-rad:ℤ):ℝ) ≤ z*(S:ℝ) ∧ z*(S:ℝ) ≤ (rad:ℝ)
    push_cast
    constructor <;> linarith only [hl', hu', hrad]
  have hy' : x.2.1-initialPoint.2.1 = 0 := by
    change x.2.1 = 1 at hy
    change x.2.1 - 1 = 0
    rw [hy, sub_self]
  change List.Forall₂ (Contains S) [sym rad, q 0, sym rad]
    [x.1-initialPoint.1, x.2.1-initialPoint.2.1, x.2.2-initialPoint.2.2]
  refine .cons (aux h0) (.cons ?_ (.cons (aux h2) .nil))
  rw [hy']
  simp [Contains, q]

#print axioms sectionDomain_convex
#print axioms sectionEmbed_mem_domain
#print axioms sectionDomain_offsets
end
end FloquetReturnData
end
