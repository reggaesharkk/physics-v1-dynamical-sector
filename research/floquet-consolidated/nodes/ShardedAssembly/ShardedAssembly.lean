module
public import SectionFloquet

@[expose] public section


/-! Index the 2,400 steps in 48 independently checked blocks. No large
    declaration is unfolded to prove the global recurrence. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45
noncomputable section

def blockAt {α : Type*} (a : ℕ → ℕ → α) (last : α) (k : ℕ) : α :=
  if k < 2400 then a (k/50) (k%50) else last

theorem blockAt_lt {α : Type*} (a : ℕ → ℕ → α) (last : α) {k : ℕ} (hk : k < 2400) :
    blockAt a last k = a (k/50) (k%50) := by simp [blockAt, hk]

theorem blockAt_end {α : Type*} (a : ℕ → ℕ → α) (last : α) : blockAt a last 2400 = last := by
  rfl

theorem blockAt_succ {α : Type*} (a : ℕ → ℕ → α) (last : α)
    (join : ∀ b < 47, a b 50 = a (b+1) 0) (finish : a 47 50 = last)
    {k : ℕ} (hk : k < 2400) : blockAt a last (k+1) = a (k/50) (k%50+1) := by
  by_cases he : k+1 < 2400
  · rw [blockAt_lt _ _ he]
    by_cases hb : k%50+1 < 50
    · have hd : (k+1)/50 = k/50 := by omega
      have hm : (k+1)%50 = k%50+1 := by omega
      rw [hd, hm]
    · have hd : (k+1)/50 = k/50+1 := by omega
      have hm : (k+1)%50 = 0 := by omega
      have hr : k%50+1 = 50 := by omega
      rw [hd, hm, hr]
      exact (join (k/50) (by omega)).symm
  · have hh : k = 2399 := by omega
    subst k
    change last = a 47 50
    exact finish.symm

structure LedgerFrame where
  C : Vec
  W : Mat
  D : Vec

structure LedgerStep where
  X : Vec
  E : Vec
  U : Mat

def stepAt (a : ℕ → ℕ → LedgerStep) (k : ℕ) : LedgerStep := a (k/50) (k%50)

def frameCheck (B : Vec) (f : LedgerFrame) (s : LedgerStep) (g : LedgerFrame) : Prop :=
  FloquetAffine.check B f.C f.W f.D s.X s.U s.E g.C g.W g.D

theorem sharded_checks (B : Vec) (frames : ℕ → ℕ → LedgerFrame) (steps : ℕ → ℕ → LedgerStep)
    (last : LedgerFrame) (join : ∀ b < 47, frames b 50 = frames (b+1) 0)
    (finish : frames 47 50 = last)
    (checked : ∀ b < 48, ∀ i < 50, frameCheck B (frames b i) (steps b i) (frames b (i+1))) :
    ∀ k < 2400, frameCheck B (blockAt frames last k) (stepAt steps k)
      (blockAt frames last (k+1)) := by
  intro k hk
  rw [blockAt_lt _ _ hk, blockAt_succ _ _ join finish hk]
  exact checked (k/50) (by omega) (k%50) (by omega)

#print axioms blockAt_lt
#print axioms blockAt_end
#print axioms blockAt_succ
#print axioms sharded_checks
end
end FloquetReturnData
end
