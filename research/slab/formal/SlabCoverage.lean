/-
Combinatorics of the slab classification ledger.

Endpoints are natural-number numerators over a common denominator.  A cell is
(lo, hi, tag) with tag 0 = excluded for every gain of the slab, 1 = graph cell
with decreasing gain, 2 = graph cell with strictly convex gain, 3 = graph cell
with increasing gain, 4 = graph cell whose curve has gain outside the slab.

* `chainOK a cs b`: the cells are consecutive, nondegenerate, start at a and
  end at b, and carry tags in {0, 1, 2, 3}; `cover_of_chainOK` shows that every
  point of [a, b] lies in a cell.
* `patOK`: a finite automaton accepting exactly the tag words
  0⁺ (1|2|3)⁺ 0* whose nonzero part is nondecreasing;
  `shape_of_patOK` turns acceptance into the decomposition
  l = a ++ m ++ z with a nonempty, a and z all 0, m nonempty, nonzero and
  pairwise nondecreasing.  (In the slab ledger the right end of the ray
  ledger is covered by the separately exported blow-up ledger.)

Scope: this proves the bookkeeping statements only.  The validated
integration, Krawczyk and sign tests that justify the tags are not
formalised here.
-/
namespace Slab

structure Cell where
  lo : Nat
  hi : Nat
  tag : Nat
deriving Repr

def tagOK (t : Nat) : Bool := Nat.ble t 4

/-- tag 4: a graph cell outside the fold block whose whole-cell Krawczyk image
has gain outside the slab; it holds no cycle with gain in S and is read as
excluded by the automaton -/
def tagW (c : Cell) : Nat := if c.tag == 4 then 0 else c.tag

def chainOK : Nat → List Cell → Nat → Bool
  | _, [], _ => false
  | a, [c], b => c.lo == a && Nat.blt c.lo c.hi && tagOK c.tag && c.hi == b
  | a, c :: d :: cs, b => c.lo == a && Nat.blt c.lo c.hi && tagOK c.tag && chainOK c.hi (d :: cs) b

theorem cover_of_chainOK :
    ∀ (cs : List Cell) (a b x : Nat), chainOK a cs b = true → a ≤ x → x ≤ b →
      ∃ c, c ∈ cs ∧ c.lo ≤ x ∧ x ≤ c.hi
  | [], _, _, _, h, _, _ => by simp [chainOK] at h
  | [c], a, b, x, h, hax, hxb => by
      simp [chainOK] at h
      obtain ⟨⟨⟨h1, _⟩, _⟩, h4⟩ := h
      exact ⟨c, by simp, by omega, by omega⟩
  | c :: d :: cs, a, b, x, h, hax, hxb => by
      simp only [chainOK, Bool.and_eq_true, beq_iff_eq] at h
      obtain ⟨⟨⟨h1, _⟩, _⟩, h4⟩ := h
      by_cases hx : x ≤ c.hi
      · exact ⟨c, by simp, by omega, hx⟩
      · obtain ⟨e, he, h5, h6⟩ := cover_of_chainOK (d :: cs) c.hi b x h4 (by omega) hxb
        exact ⟨e, List.mem_cons_of_mem c he, h5, h6⟩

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

/-- automaton states: 0 leading excluded, 1..3 inside the graph block (last
label), 9 trailing excluded -/
def step (s t : Nat) : Option Nat :=
  if t == 0 then (if s == 0 then some 0 else some 9)
  else if s == 9 || Nat.blt 3 t then none
  else if Nat.ble s t then some t else none

def patOK : Nat → List Nat → Bool
  | s, [] => s == 9 || (Nat.ble 1 s && Nat.ble s 3)
  | s, t :: ts => match step s t with
    | some s' => patOK s' ts
    | none => false

theorem trail_of_patOK : ∀ (l : List Nat), patOK 9 l = true → ∀ x ∈ l, x = 0
  | [], _ => by simp
  | t :: ts, h => by
      by_cases ht : t = 0
      · subst ht
        have h' : patOK 9 ts = true := by simpa [patOK, step] using h
        intro x hx
        rcases List.mem_cons.mp hx with hx | hx
        · exact hx
        · exact trail_of_patOK ts h' x hx
      · have : step 9 t = none := by simp [step, ht]
        simp [patOK, this] at h

theorem block_of_patOK : ∀ (l : List Nat) (s : Nat), 1 ≤ s → s ≤ 3 → patOK s l = true →
    ∃ m z, l = m ++ z ∧ (∀ x ∈ m, x ≠ 0 ∧ s ≤ x) ∧ List.Pairwise (· ≤ ·) m ∧
      ∀ x ∈ z, x = 0
  | [], s, h1, h3, h => ⟨[], [], by simp, by simp, List.Pairwise.nil, by simp⟩
  | t :: ts, s, h1, h3, h => by
      by_cases ht : t = 0
      · subst ht
        have hs : (s == 0) = false := by simp; omega
        have h' : patOK 9 ts = true := by simpa [patOK, step, hs] using h
        refine ⟨[], 0 :: ts, by simp, by simp, List.Pairwise.nil, ?_⟩
        intro x hx
        rcases List.mem_cons.mp hx with hx | hx
        · exact hx
        · exact trail_of_patOK ts h' x hx
      · by_cases hbad : (s == 9 || Nat.blt 3 t) = true
        · have : step s t = none := by simp [step, ht, hbad]
          simp [patOK, this] at h
        · by_cases hle : s ≤ t
          · have hst : step s t = some t := by
              simp only [step]
              have e1 : (t == 0) = false := by simp [ht]
              have e3 : Nat.ble s t = true := Nat.ble_eq.mpr hle
              simp only [e1, Bool.false_eq_true, ↓reduceIte]
              simp only [Bool.not_eq_true] at hbad
              simp [hbad, e3]
            have h' : patOK t ts = true := by simpa [patOK, hst] using h
            have ht3 : t ≤ 3 := by
              simp only [Bool.or_eq_true, beq_iff_eq, Nat.blt_eq, not_or] at hbad
              omega
            obtain ⟨m, z, hl, hm, hp, hz0⟩ := block_of_patOK ts t (by omega) ht3 h'
            refine ⟨t :: m, z, by simp [hl], ?_, ?_, hz0⟩
            · intro x hx
              rcases List.mem_cons.mp hx with hx | hx
              · subst hx; exact ⟨ht, hle⟩
              · exact ⟨(hm x hx).1, Nat.le_trans hle (hm x hx).2⟩
            · exact List.Pairwise.cons (fun x hx => (hm x hx).2) hp
          · have : step s t = none := by
              simp only [step]
              have e1 : (t == 0) = false := by simp [ht]
              have e3 : Nat.ble s t = false := Bool.eq_false_iff.mpr (fun h => hle (Nat.ble_eq.mp h))
              simp only [Bool.not_eq_true] at hbad
              simp [e1, hbad, e3]
            simp [patOK, this] at h

theorem lead_of_patOK : ∀ (l : List Nat), patOK 0 l = true →
    ∃ a m z, l = a ++ m ++ z ∧ (∀ x ∈ a, x = 0) ∧ m ≠ [] ∧ (∀ x ∈ m, x ≠ 0) ∧
      List.Pairwise (· ≤ ·) m ∧ ∀ x ∈ z, x = 0
  | [], h => by simp [patOK] at h
  | t :: ts, h => by
      by_cases ht : t = 0
      · subst ht
        have h' : patOK 0 ts = true := by simpa [patOK, step] using h
        obtain ⟨a, m, z, hl, ha, hm, hm0, hp, hz0⟩ := lead_of_patOK ts h'
        refine ⟨0 :: a, m, z, by simp [hl], ?_, hm, hm0, hp, hz0⟩
        intro x hx
        rcases List.mem_cons.mp hx with hx | hx
        · exact hx
        · exact ha x hx
      · by_cases ht3 : t ≤ 3
        · have hst : step 0 t = some t := by
            have e1 : (t == 0) = false := by simp [ht]
            have e2 : Nat.blt 3 t = false := Bool.eq_false_iff.mpr (fun h => by have := Nat.blt_eq.mp h; omega)
            simp [step, e1, e2]
          have h' : patOK t ts = true := by simpa [patOK, hst] using h
          obtain ⟨m, z, hl, hm, hp, hz0⟩ := block_of_patOK ts t (by omega) ht3 h'
          refine ⟨[], t :: m, z, by simp [hl], by simp, by simp, ?_, ?_, hz0⟩
          · intro x hx
            rcases List.mem_cons.mp hx with hx | hx
            · subst hx; exact ht
            · exact (hm x hx).1
          · exact List.Pairwise.cons (fun x hx => (hm x hx).2) hp
        · have : step 0 t = none := by
            have e1 : (t == 0) = false := by simp [ht]
            have e2 : Nat.blt 3 t = true := Nat.blt_eq.mpr (by omega)
            simp [step, e1, e2]
          simp [patOK, this] at h

/-- shape of an accepted tag word with a nonempty leading excluded run -/
theorem shape_of_patOK (l : List Nat) (h : patOK 0 l = true) (h0 : l.head? = some 0) :
    ∃ a m z, l = a ++ m ++ z ∧ a ≠ [] ∧ (∀ x ∈ a, x = 0) ∧ m ≠ [] ∧ (∀ x ∈ m, x ≠ 0) ∧
      List.Pairwise (· ≤ ·) m ∧ ∀ x ∈ z, x = 0 := by
  obtain ⟨a, m, z, hl, ha, hm, hm0, hp, hz0⟩ := lead_of_patOK l h
  refine ⟨a, m, z, hl, ?_, ha, hm, hm0, hp, hz0⟩
  intro hae
  subst hae
  cases m with
  | nil => exact hm rfl
  | cons y ys =>
      simp at hl
      subst hl
      simp at h0
      exact hm0 y (by simp) h0

/-- the automaton run, for chunked evaluation -/
def run : Nat → List Nat → Option Nat
  | s, [] => some s
  | s, t :: ts => match step s t with
    | some s' => run s' ts
    | none => none

def acceptB : Option Nat → Bool
  | some f => f == 9 || (Nat.ble 1 f && Nat.ble f 3)
  | none => false

theorem patOK_eq_run : ∀ (l : List Nat) (s : Nat), patOK s l = acceptB (run s l)
  | [], s => by simp [patOK, run, acceptB]
  | t :: ts, s => by
      simp only [patOK, run]
      cases step s t with
      | none => simp [acceptB]
      | some s' => exact patOK_eq_run ts s'

theorem run_append : ∀ (l1 l2 : List Nat) (s : Nat),
    run s (l1 ++ l2) = (run s l1).bind (fun s' => run s' l2)
  | [], l2, s => by simp [run]
  | t :: ts, l2, s => by
      simp only [List.cons_append, run]
      cases step s t with
      | none => simp
      | some s' => exact run_append ts l2 s'

theorem run_chain (l1 l2 : List Nat) (s m e : Nat) (h1 : run s l1 = some m) (h2 : run m l2 = some e) :
    run s (l1 ++ l2) = some e := by
  rw [run_append, h1]; simpa using h2

/-- a boolean search for a cell with a given tag containing [yl, yh] -/
def holds (yl yh t : Nat) : List Cell → Bool
  | [] => false
  | c :: cs => (Nat.ble c.lo yl && Nat.ble yh c.hi && c.tag == t) || holds yl yh t cs

theorem holds_sound : ∀ (cs : List Cell) (yl yh t : Nat), holds yl yh t cs = true →
    ∃ c ∈ cs, c.lo ≤ yl ∧ yh ≤ c.hi ∧ c.tag = t
  | [], _, _, _, h => by simp [holds] at h
  | c :: cs, yl, yh, t, h => by
      simp only [holds, Bool.or_eq_true, Bool.and_eq_true, Nat.ble_eq, beq_iff_eq] at h
      rcases h with ⟨⟨h1, h2⟩, h3⟩ | h
      · exact ⟨c, by simp, h1, h2, h3⟩
      · obtain ⟨e, he, h4⟩ := holds_sound cs yl yh t h
        exact ⟨e, List.mem_cons_of_mem c he, h4⟩

end Slab
