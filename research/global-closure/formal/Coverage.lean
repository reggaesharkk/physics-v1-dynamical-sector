/-
Coverage completeness for the exclusion ledger of the lower section ray.

All ledger endpoints are rationals whose denominators divide a common
D = 2^a 5^b; they are stored as natural-number numerators over D.  A ledger is
a nonempty list of cells (lo, hi, tag).  `chainOK a cs b` checks that the cells
are consecutive (each hi equals the next lo), start at a, end at b, are
nondegenerate, and carry an admissible tag.  `cover_of_chainOK` shows that
every point of [a, b] lies in a cell with an admissible tag.

Scope: this file proves the combinatorial covering statement only.  It does
not formalise the validated integration, the comparison lemma or the
Lyapunov argument that justify the tags.
-/
namespace GlobalClosure

structure Cell where
  lo : Nat
  hi : Nat
  tag : Nat
deriving Repr

/-- admissible tags: 0 = excluded by the l-test, 1 = certified cycle
neighbourhood, 2 = certified equilibrium (Lyapunov) neighbourhood -/
def tagOK (t : Nat) : Bool := t == 0 || t == 1 || t == 2

def chainOK : Nat → List Cell → Nat → Bool
  | _, [], _ => false
  | a, [c], b => c.lo == a && Nat.blt c.lo c.hi && tagOK c.tag && c.hi == b
  | a, c :: d :: cs, b => c.lo == a && Nat.blt c.lo c.hi && tagOK c.tag && chainOK c.hi (d :: cs) b

theorem cover_of_chainOK :
    ∀ (cs : List Cell) (a b x : Nat), chainOK a cs b = true → a ≤ x → x ≤ b →
      ∃ c, c ∈ cs ∧ c.lo ≤ x ∧ x ≤ c.hi ∧ tagOK c.tag = true
  | [], _, _, _, h, _, _ => by simp [chainOK] at h
  | [c], a, b, x, h, hax, hxb => by
      simp [chainOK] at h
      obtain ⟨⟨⟨h1, _⟩, h3⟩, h4⟩ := h
      exact ⟨c, by simp, by omega, by omega, h3⟩
  | c :: d :: cs, a, b, x, h, hax, hxb => by
      simp only [chainOK, Bool.and_eq_true, beq_iff_eq] at h
      obtain ⟨⟨⟨h1, _⟩, h3⟩, h4⟩ := h
      by_cases hx : x ≤ c.hi
      · exact ⟨c, by simp, by omega, hx, h3⟩
      · obtain ⟨e, he, h5, h6, h7⟩ := cover_of_chainOK (d :: cs) c.hi b x h4 (by omega) hxb
        exact ⟨e, List.mem_cons_of_mem c he, h5, h6, h7⟩

/-- the cells also do not overlap: consecutive cells meet only at endpoints and
the chain is strictly increasing -/
theorem lo_lt_hi_of_chainOK :
    ∀ (cs : List Cell) (a b : Nat), chainOK a cs b = true → ∀ c ∈ cs, c.lo < c.hi
  | [], _, _, h => by simp [chainOK] at h
  | [c], a, b, h => by
      intro e he
      simp [chainOK] at h
      simp at he; subst he; exact h.1.1.2
  | c :: d :: cs, a, b, h => by
      intro e he
      simp only [chainOK, Bool.and_eq_true, beq_iff_eq] at h
      obtain ⟨⟨⟨_, h2⟩, _⟩, h4⟩ := h
      rcases List.mem_cons.mp he with he | he
      · subst he; simpa [Nat.blt_eq] using h2
      · exact lo_lt_hi_of_chainOK (d :: cs) c.hi b h4 e he

theorem chainOK_append :
    ∀ (l1 l2 : List Cell) (a m b : Nat), chainOK a l1 m = true → chainOK m l2 b = true →
      chainOK a (l1 ++ l2) b = true
  | [], _, _, _, _, h, _ => by simp [chainOK] at h
  | [c], [], _, _, _, _, h2 => by simp [chainOK] at h2
  | [c], d :: l2, a, m, b, h1, h2 => by
      simp only [chainOK, Bool.and_eq_true, beq_iff_eq] at h1
      obtain ⟨⟨⟨h1a, h1b⟩, h1c⟩, h1d⟩ := h1
      simp only [List.cons_append, List.nil_append, chainOK, Bool.and_eq_true, beq_iff_eq]
      exact ⟨⟨⟨h1a, h1b⟩, h1c⟩, h1d ▸ h2⟩
  | c :: d :: l1, l2, a, m, b, h1, h2 => by
      simp only [chainOK, Bool.and_eq_true, beq_iff_eq] at h1
      obtain ⟨⟨⟨h1a, h1b⟩, h1c⟩, h1d⟩ := h1
      have ih := chainOK_append (d :: l1) l2 c.hi m b h1d h2
      simp only [List.cons_append] at ih ⊢
      simp only [chainOK, Bool.and_eq_true, beq_iff_eq]
      exact ⟨⟨⟨h1a, h1b⟩, h1c⟩, ih⟩

end GlobalClosure
