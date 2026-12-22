module
public import VariationStep

@[expose] public section


/-! Reassemble the small kernel proofs used in the original V47 row files. -/
namespace FloquetBridge

theorem block_index (f : ℕ → Bool) (n off : ℕ)
    (h : (List.range n).all (fun k => f (k+off)) = true)
    (k : ℕ) (hl : off ≤ k) (hu : k < off+n) : f k = true := by
  have hx := (List.all_eq_true.mp h) (k-off) (List.mem_range.mpr (by omega))
  simpa only [Nat.sub_add_cancel hl] using hx

#print axioms block_index
end FloquetBridge
end
