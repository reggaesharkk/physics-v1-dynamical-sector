module
public import ReturnTime
public import IntervalDivision
public import VariationBounds
public import Monodromy
public import Spectral

@[expose] public section


/-! Transfer integer enclosures to the transverse Floquet spectrum.  The
    row inequalities are computed on integers.  Tangent transport is a
    separate analytical hypothesis about the real monodromy. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

def entryI (N : FloquetV45.Mat) (i j : Fin 3) : Iv :=
  FloquetV45.atV ((N[i.val]?).getD []) j.val

private theorem vec_at {U : FloquetV45.Vec} {v : RVec}
    (h : VecRel U v) (i : ℕ) :
    Contains FloquetV45.S (FloquetV45.atV U i) ((v[i]?).getD 0) := by
  induction h generalizing i with
  | nil => simp [FloquetV45.atV, Contains]
  | cons hh ht ih =>
    cases i with
    | zero => exact hh
    | succ i => exact ih i

private theorem mat_at {U : FloquetV45.Mat} {v : RMat}
    (h : MatRel U v) (i : ℕ) : VecRel ((U[i]?).getD []) ((v[i]?).getD []) := by
  induction h generalizing i with
  | nil => exact .nil
  | cons hh ht ih =>
    cases i with
    | zero => exact hh
    | succ i => exact ih i

theorem entryI_sound {N : FloquetV45.Mat} {M : RMat3}
    (h : MatRel N (matrixList M)) (i j : Fin 3) :
    Contains FloquetV45.S (entryI N i j) (M i j) := by
  have hh := vec_at (mat_at h i.val) j.val
  fin_cases i <;> fin_cases j <;> simpa [entryI, matrixList, FloquetV45.atV] using hh

theorem stateList_at {V : FloquetV45.Vec} {v : State}
    (h : VecRel V (stateList v)) (i : Fin 3) :
    Contains FloquetV45.S (FloquetV45.atV V i.val) (stateVec v i) := by
  have hh := vec_at h i.val
  fin_cases i <;> simpa [stateList, stateVec_apply] using hh

private theorem subI_cert_sound {a b : Iv} {x y : ℝ}
    (ha : Contains FloquetV45.S a x) (hb : Contains FloquetV45.S b y) :
    Contains FloquetV45.S (FloquetV45.sub a b) (x-y) := by
  change Contains FloquetV45.S (addI a (negI b)) (x-y)
  simpa only [sub_eq_add_neg] using addI_sound ha (negI_sound hb)

def transverseI (N : FloquetV45.Mat) (V : FloquetV45.Vec) (i j : Fin 3) : Iv :=
  FloquetV45.sub (entryI N i j)
    (FloquetV45.divI (FloquetV45.mul (FloquetV45.atV V i.val) (entryI N 1 j))
      (FloquetV45.atV V 1))

def transverseEntry (M : RMat3) (v : State) (i j : Fin 3) : ℝ :=
  M i j - stateVec v i * M 1 j / stateVec v 1

theorem transverseI_sound {N : FloquetV45.Mat} {M : RMat3}
    {V : FloquetV45.Vec} {v : State} (hN : MatRel N (matrixList M))
    (hV : VecRel V (stateList v)) (hv : 0 < (FloquetV45.atV V 1).1) (i j : Fin 3) :
    Contains FloquetV45.S (transverseI N V i j) (transverseEntry M v i j) := by
  exact subI_cert_sound (entryI_sound hN i j) (divI_sound hv
    (mulI_sound (by decide : 0 < FloquetV45.S) (stateList_at hV i) (entryI_sound hN 1 j))
    (stateList_at hV 1))

def transverseRowCheck (N : FloquetV45.Mat) (V : FloquetV45.Vec) : Prop :=
  0 < (FloquetV45.atV V 1).1 ∧
  FloquetV45.mag (transverseI N V 0 0) + FloquetV45.mag (transverseI N V 0 2) < FloquetV45.S ∧
  FloquetV45.mag (transverseI N V 2 0) + FloquetV45.mag (transverseI N V 2 2) < FloquetV45.S

private theorem sum_magnitude_lt {a b : Iv} {x y : ℝ}
    (ha : Contains FloquetV45.S a x) (hb : Contains FloquetV45.S b y)
    (h : FloquetV45.mag a + FloquetV45.mag b < FloquetV45.S) : |x| + |y| < 1 := by
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)
  have hh : ((FloquetV45.mag a + FloquetV45.mag b:ℤ):ℝ) < (FloquetV45.S:ℝ) := by
    exact_mod_cast h
  calc
    _ ≤ (FloquetV45.mag a:ℝ)/(FloquetV45.S:ℝ) +
        (FloquetV45.mag b:ℝ)/(FloquetV45.S:ℝ) := add_le_add (magnitude_sound ha) (magnitude_sound hb)
    _ = ((FloquetV45.mag a + FloquetV45.mag b:ℤ):ℝ)/(FloquetV45.S:ℝ) := by push_cast; ring
    _ < 1 := (div_lt_iff₀ hs).2 (by simpa using hh)

theorem transverse_row_bounds {N : FloquetV45.Mat} {M : RMat3}
    {V : FloquetV45.Vec} {v : State} (hN : MatRel N (matrixList M))
    (hV : VecRel V (stateList v)) (h : transverseRowCheck N V) :
    |transverseEntry M v 0 0| + |transverseEntry M v 0 2| < 1 ∧
    |transverseEntry M v 2 0| + |transverseEntry M v 2 2| < 1 :=
  ⟨sum_magnitude_lt (transverseI_sound hN hV h.1 0 0) (transverseI_sound hN hV h.1 0 2) h.2.1,
   sum_magnitude_lt (transverseI_sound hN hV h.1 2 0) (transverseI_sound hN hV h.1 2 2) h.2.2⟩

theorem certified_transverse_eigenvalue {N : FloquetV45.Mat} {M : RMat3}
    {V : FloquetV45.Vec} {v : State} (hN : MatRel N (matrixList M))
    (hV : VecRel V (stateList v)) (h : transverseRowCheck N V)
    {z u w : ℂ} (hn : u ≠ 0 ∨ w ≠ 0)
    (hu : (transverseEntry M v 0 0:ℂ)*u + (transverseEntry M v 0 2:ℂ)*w = z*u)
    (hw : (transverseEntry M v 2 0:ℂ)*u + (transverseEntry M v 2 2:ℂ)*w = z*w) :
    ‖z‖ < 1 :=
  eigenvalue_lt_one (transverse_row_bounds hN hV h).1 (transverse_row_bounds hN hV h).2 hn hu hw

#print axioms entryI_sound
#print axioms stateList_at
#print axioms transverseI_sound
#print axioms transverse_row_bounds
#print axioms certified_transverse_eigenvalue
end
end FloquetBridge
end
