module
public import JacobianBridge
public import SmoothFlow

@[expose] public section


/-! The coefficient evaluator for the actual real Jacobian. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

private theorem csub {f g : ℝ → ℝ} {n : ℕ} {t : ℝ}
    (hf : ContDiffAt ℝ n f t) (hg : ContDiffAt ℝ n g t) :
    coeff (fun x => f x - g x) n t = coeff f n t - coeff g n t :=
  coeff_sub hf hg

private theorem cadd {f g : ℝ → ℝ} {n : ℕ} {t : ℝ}
    (hf : ContDiffAt ℝ n f t) (hg : ContDiffAt ℝ n g t) :
    coeff (fun x => f x + g x) n t = coeff f n t + coeff g n t :=
  coeff_add hf hg

private theorem cmul {f g : ℝ → ℝ} {n : ℕ} {t : ℝ}
    (hf : ContDiffAt ℝ n f t) (hg : ContDiffAt ℝ n g t) :
    coeff (fun x => f x * g x) n t =
      rConv (fun k => coeff f k t) (fun k => coeff g k t) n :=
  coeff_mul hf hg

private theorem cneg {f : ℝ → ℝ} {n : ℕ} {t : ℝ}
    (hf : ContDiffAt ℝ n f t) :
    coeff (fun x => - f x) n t = - coeff f n t := by
  have he : (fun x => - f x) = (fun x => (-1 : ℝ) * f x) := by
    funext x
    ring
  rw [he, coeff_scale (-1) hf]
  ring

theorem jac3_coeff (r : ℝ) (g h i : ℝ → ℝ) (n : ℕ) (t : ℝ)
    (hg : ContDiffAt ℝ n g t) (hh : ContDiffAt ℝ n h t)
    (hi : ContDiffAt ℝ n i t) :
    (fun a b => coeff (fun x => jac3 r (g x) (h x) (i x) a b) n t) =
      jacCoeff r (fun k => coeff g k t) (fun k => coeff h k t)
        (fun k => coeff i k t) (fun k => coeff (fun x => Real.tanh (i x)) k t)
        (fun k => coeff (fun x => 1 - Real.tanh (h x)^2) k t)
        (fun k => coeff (fun x => 1 - Real.tanh (i x)^2) k t)
        (fun k => coeff (fun x => hd r (g x) (h x)) k t) n := by
  have hb : ContDiffAt ℝ n (fun x => Real.tanh (i x)) t :=
    tanh_contDiff.contDiffAt.comp t hi
  have hth : ContDiffAt ℝ n (fun x => Real.tanh (h x)) t :=
    tanh_contDiff.contDiffAt.comp t hh
  have hc : ContDiffAt ℝ n (fun x => 1 - Real.tanh (h x)^2) t :=
    contDiffAt_const.sub (hth.pow 2)
  have hd' : ContDiffAt ℝ n (fun x => 1 - Real.tanh (i x)^2) t :=
    contDiffAt_const.sub (hb.pow 2)
  have hu : ContDiffAt ℝ n (fun x => hd r (g x) (h x)) t :=
    (hg.mul (contDiffAt_const.sub hh)).sub (contDiffAt_const.mul hth)
  have hδ : coeff (fun _ : ℝ => (1 : ℝ)) n t = (if n == 0 then 1 else 0) := by
    rw [coeff_const]
    simp
  have h00 : coeff (fun x => - i x - 1) n t =
      -(if n == 0 then 1 else 0) - coeff i n t := by
    rw [csub hi.neg contDiffAt_const, cneg hi, hδ]
    ring
  have h02 : coeff (fun x => 1 - g x) n t =
      (if n == 0 then 1 else 0) - coeff g n t := by
    rw [csub contDiffAt_const hg, hδ]
  have h10 : coeff (fun x => 2 - h x) n t =
      2 * (if n == 0 then 1 else 0) - coeff h n t := by
    rw [csub contDiffAt_const hh, coeff_const]
    split <;> simp_all
  have h11 : coeff (fun x => -g x - r * (1 - Real.tanh (h x)^2)) n t =
      -coeff g n t - r * coeff (fun x => 1 - Real.tanh (h x)^2) n t := by
    rw [csub hg.neg (contDiffAt_const.mul hc), cneg hg, coeff_scale r hc]
  have h20 : coeff (fun x => 20 * (2 * Real.tanh (i x) - Real.tanh (i x) * h x)) n t =
      20 * (2 * coeff (fun x => Real.tanh (i x)) n t -
        rConv (fun k => coeff (fun x => Real.tanh (i x)) k t)
          (fun k => coeff h k t) n) := by
    rw [coeff_scale 20 ((contDiffAt_const.mul hb).sub (hb.mul hh)),
      csub (contDiffAt_const.mul hb) (hb.mul hh), coeff_scale 2 hb, cmul hb hh]
  have h21 : coeff (fun x => (-20) * (Real.tanh (i x) * g x +
        r * Real.tanh (i x) * (1 - Real.tanh (h x)^2))) n t =
      (-20) * (rConv (fun k => coeff (fun x => Real.tanh (i x)) k t)
          (fun k => coeff g k t) n +
        r * rConv (fun k => coeff (fun x => Real.tanh (i x)) k t)
          (fun k => coeff (fun x => 1 - Real.tanh (h x)^2) k t) n) := by
    have he : (fun x => (-20) * (Real.tanh (i x) * g x +
          r * Real.tanh (i x) * (1 - Real.tanh (h x)^2))) =
        (fun x => (-20) * (Real.tanh (i x) * g x +
          r * (Real.tanh (i x) * (1 - Real.tanh (h x)^2)))) := by
      funext x
      ring
    rw [he, coeff_scale (-20) ((hb.mul hg).add (contDiffAt_const.mul (hb.mul hc))),
      cadd (hb.mul hg) (contDiffAt_const.mul (hb.mul hc)),
      coeff_scale r (hb.mul hc), cmul hb hg, cmul hb hc]
  have h22 : coeff (fun x => 20 * (1 - Real.tanh (i x)^2) * hd r (g x) (h x) - 1) n t =
      20 * rConv (fun k => coeff (fun x => 1 - Real.tanh (i x)^2) k t)
          (fun k => coeff (fun x => hd r (g x) (h x)) k t) n -
        (if n == 0 then 1 else 0) := by
    have he : (fun x => 20 * (1 - Real.tanh (i x)^2) * hd r (g x) (h x) - 1) =
        (fun x => 20 * ((1 - Real.tanh (i x)^2) * hd r (g x) (h x)) - 1) := by
      funext x
      ring
    rw [he, csub (contDiffAt_const.mul (hd'.mul hu)) contDiffAt_const,
      coeff_scale 20 (hd'.mul hu), cmul hd' hu, hδ]
  funext a b
  fin_cases a <;> fin_cases b <;> simp [jac3, jacCoeff] <;>
    first
    | simpa using h00
    | simpa using h02
    | simpa using h10
    | simpa using h11
    | simpa using h20
    | simpa using h21
    | simpa using h22
    | simpa [coeff_const] using (coeff_const 0 n t)

theorem jac3_contDiffOn (r : ℝ) (g h i : ℝ → ℝ) {s : Set ℝ} (n : ℕ)
    (hg : ContDiffOn ℝ n g s) (hh : ContDiffOn ℝ n h s)
    (hi : ContDiffOn ℝ n i s) :
    ∀ a b, ContDiffOn ℝ n (fun x => jac3 r (g x) (h x) (i x) a b) s := by
  have hb : ContDiffOn ℝ n (fun x => Real.tanh (i x)) s := tanh_contDiff.comp_contDiffOn hi
  have hc : ContDiffOn ℝ n (fun x => 1 - Real.tanh (h x)^2) s :=
    contDiffOn_const.sub ((tanh_contDiff.comp_contDiffOn hh).pow 2)
  have hu : ContDiffOn ℝ n (fun x => hd r (g x) (h x)) s :=
    (hg.mul (contDiffOn_const.sub hh)).sub
      (contDiffOn_const.mul (tanh_contDiff.comp_contDiffOn hh))
  intro a b
  fin_cases a <;> fin_cases b <;> simp [jac3]
  · exact hi.neg.sub contDiffOn_const
  · exact contDiffOn_const
  · exact contDiffOn_const.sub hg
  · exact contDiffOn_const.sub hh
  · exact hg.neg.sub (contDiffOn_const.mul hc)
  · exact contDiffOn_const
  · exact contDiffOn_const.mul ((contDiffOn_const.mul hb).sub (hb.mul hh))
  · have hp : ContDiffOn ℝ n (fun x => Real.tanh (i x) * g x +
        r * Real.tanh (i x) * (1 - Real.tanh (h x)^2)) s :=
      (hb.mul hg).add (((contDiffOn_const (c := r)).mul hb).mul hc)
    simpa only [neg_mul] using ((contDiffOn_const (c := (20:ℝ))).mul hp).neg
  · simpa only [mul_assoc] using
      (((contDiffOn_const (c := (20:ℝ))).mul
        (((contDiffOn_const (c := (1:ℝ))).sub (hb.pow 2)).mul hu)).sub
        (contDiffOn_const (c := (1:ℝ))))

theorem jac_real_enclosure (z : FloquetV45.Jet) (R : Iv) (r : ℝ)
    (g h i : ℝ → ℝ) (k : ℕ) (t : ℝ)
    (hg : ContDiffAt ℝ k g t) (hh : ContDiffAt ℝ k h t)
    (hi : ContDiffAt ℝ k i t) (hr : Contains FloquetV45.S R r)
    (hG : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.g n) (coeff g n t))
    (hH : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.h n) (coeff h n t))
    (hI : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.i n) (coeff i n t))
    (hB : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.b n)
      (coeff (fun x => Real.tanh (i x)) n t))
    (hC : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.c n)
      (coeff (fun x => 1 - Real.tanh (h x)^2) n t))
    (hD : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.d n)
      (coeff (fun x => 1 - Real.tanh (i x)^2) n t))
    (hU : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.hd n)
      (coeff (fun x => hd r (g x) (h x)) n t)) :
    MatRel (FloquetV45.jac z R k)
      (matrixList (fun a b => coeff (fun x => jac3 r (g x) (h x) (i x) a b) k t)) := by
  rw [jac3_coeff r g h i k t hg hh hi]
  exact jac_interval_sound z R r _ _ _ _ _ _ _ k hr hG hH hI hB hC hD hU

#print axioms jac3_contDiffOn
#print axioms jac_real_enclosure

#print axioms jac3_coeff
end
end FloquetBridge
end
