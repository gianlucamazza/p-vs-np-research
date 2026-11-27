import Mathlib.Data.Fintype.BigOperators

namespace PvsNP.Resolution

variable {V : Type*} [DecidableEq V]

abbrev Clause (V : Type*) := Finset (V × Bool)

def Holds (a : V → Bool) (c : Clause V) : Prop :=
  ∃ l ∈ c, a l.1 = l.2

/-- Resolution without weakening. Proofs may be reused as premises. -/
inductive Derives (f : Set (Clause V)) : Clause V → Prop where
  | input {c} (member : c ∈ f) : Derives f c
  | resolve {c d} (pivot : V) :
      Derives f (insert (pivot, true) c) → Derives f (insert (pivot, false) d) →
      Derives f (c ∪ d)

theorem derivation_sound {f : Set (Clause V)} {c : Clause V} (h : Derives f c)
    (a : V → Bool) (model : ∀ d ∈ f, Holds a d) : Holds a c := by
  induction h with
  | input hi => exact model _ hi
  | @resolve c d pivot _ _ left right =>
    cases hp : a pivot with
    | false =>
      obtain ⟨l, hl, hv⟩ := left
      rcases Finset.mem_insert.mp hl with rfl | hc
      · simp [hp] at hv
      · exact ⟨l, Finset.mem_union_left d hc, hv⟩
    | true =>
      obtain ⟨l, hl, hv⟩ := right
      rcases Finset.mem_insert.mp hl with rfl | hd
      · simp [hp] at hv
      · exact ⟨l, Finset.mem_union_right c hd, hv⟩

theorem empty_refutation {f : Set (Clause V)} (h : Derives f ∅) :
    ¬∃ a : V → Bool, ∀ d ∈ f, Holds a d := by
  rintro ⟨a, ha⟩
  obtain ⟨l, hl, _⟩ := derivation_sound h a ha
  simp at hl

end PvsNP.Resolution
