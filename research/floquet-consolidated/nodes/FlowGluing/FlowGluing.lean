module
public import ValidatedDerivativeChain

@[expose] public section


/-! Glue certified autonomous trajectories into a solution on the full
    closed time interval.  Derivatives at a join are taken within the interval. -/
namespace FloquetBridge

noncomputable section
open Set Filter
open scoped Topology

theorem autonomous_glue {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (V : E → E) {a b c : ℝ} (hab : a ≤ b) (hbc : b ≤ c)
    (f g : ℝ → E) (hjoin : f b = g b)
    (hf : ∀ t ∈ Icc a b, HasDerivWithinAt f (V (f t)) (Icc a b) t)
    (hg : ∀ t ∈ Icc b c, HasDerivWithinAt g (V (g t)) (Icc b c) t) :
    ∃ u : ℝ → E, u a = f a ∧ u c = g c ∧
      ∀ t ∈ Icc a c, HasDerivWithinAt u (V (u t)) (Icc a c) t := by
  classical
  let u : ℝ → E := fun t => if t ≤ b then f t else g t
  have hu₁ : EqOn u f (Icc a b) := fun t ht => if_pos ht.2
  have hu₂ : EqOn u g (Icc b c) := by
    intro t ht
    rcases eq_or_lt_of_le ht.1 with he | he
    · subst t
      simpa [u] using hjoin
    · exact if_neg (not_le.mpr he)
  have h₁ (t : ℝ) (ht : t ∈ Icc a b) :
      HasDerivWithinAt u (V (u t)) (Icc a b) t := by
    rw [hu₁ ht]
    exact (hf t ht).congr_of_mem hu₁ ht
  have h₂ (t : ℝ) (ht : t ∈ Icc b c) :
      HasDerivWithinAt u (V (u t)) (Icc b c) t := by
    rw [hu₂ ht]
    exact (hg t ht).congr_of_mem hu₂ ht
  refine ⟨u, hu₁ ⟨le_rfl, hab⟩, hu₂ ⟨hbc, le_rfl⟩, ?_⟩
  intro t ht
  rcases lt_trichotomy t b with h | h | h
  · have hm : Icc a b ∈ 𝓝[Icc a c] t := by
      filter_upwards [self_mem_nhdsWithin, mem_nhdsWithin_of_mem_nhds (Iio_mem_nhds h)] with y hy hy'
      exact ⟨hy.1, hy'.le⟩
    exact (h₁ t ⟨ht.1, h.le⟩).mono_of_mem_nhdsWithin hm
  · subst t
    rw [← Icc_union_Icc_eq_Icc hab hbc]
    exact (h₁ b ⟨hab, le_rfl⟩).union (h₂ b ⟨le_rfl, hbc⟩)
  · have hm : Icc b c ∈ 𝓝[Icc a c] t := by
      filter_upwards [self_mem_nhdsWithin, mem_nhdsWithin_of_mem_nhds (Ioi_mem_nhds h)] with y hy hy'
      exact ⟨hy'.le, hy.2⟩
    exact (h₂ t ⟨h.le, ht.2⟩).mono_of_mem_nhdsWithin hm

theorem chain_has_trajectory (V : State → State) (F : ℕ → State → State)
    (d : ℝ) (hd : 0 ≤ d) (x : State) (n : ℕ)
    (hstep : ∀ k < n, ∃ α : ℝ → State,
      α ((k:ℝ)*d) = flowChain F k x ∧ α (((k:ℝ)+1)*d) = flowChain F (k+1) x ∧
      ∀ t ∈ Icc ((k:ℝ)*d) (((k:ℝ)+1)*d), HasDerivWithinAt α (V (α t))
        (Icc ((k:ℝ)*d) (((k:ℝ)+1)*d)) t) :
    ∃ α : ℝ → State, α 0 = x ∧ α ((n:ℝ)*d) = flowChain F n x ∧
      ∀ t ∈ Icc 0 ((n:ℝ)*d), HasDerivWithinAt α (V (α t)) (Icc 0 ((n:ℝ)*d)) t := by
  induction n with
  | zero =>
    refine ⟨fun _ => x, rfl, by simp [flowChain], ?_⟩
    intro t ht
    have hs : (Icc (0:ℝ) 0).Subsingleton := by simp
    have hh : HasFDerivWithinAt (fun _ : ℝ => x)
        (ContinuousLinearMap.toSpanSingleton ℝ (V x)) (Icc 0 0) t :=
      HasFDerivWithinAt.of_subsingleton hs
    simpa only [Nat.cast_zero, zero_mul, ContinuousLinearMap.toSpanSingleton_apply, one_smul]
      using hh.hasDerivWithinAt
  | succ n ih =>
    obtain ⟨α, ha, hb, hα⟩ := ih (fun k hk => hstep k (by omega))
    obtain ⟨β, hb', hc, hβ⟩ := hstep n (by omega)
    have hn : (0:ℝ) ≤ (n:ℝ)*d := mul_nonneg (Nat.cast_nonneg _) hd
    have hn' : (n:ℝ)*d ≤ ((n:ℝ)+1)*d := by nlinarith
    obtain ⟨γ, h0, h1, hγ⟩ := autonomous_glue V hn hn' α β (hb.trans hb'.symm) hα hβ
    refine ⟨γ, h0.trans ha, ?_, ?_⟩
    · simpa only [Nat.cast_succ] using h1.trans hc
    · simpa only [Nat.cast_succ] using hγ

#print axioms autonomous_glue
#print axioms chain_has_trajectory
end
end FloquetBridge
end
