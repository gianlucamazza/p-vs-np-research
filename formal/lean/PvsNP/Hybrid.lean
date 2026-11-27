import Mathlib.Data.Fintype.BigOperators

namespace PvsNP.Hybrid

variable {V : Type*}

/-- Selected X and Y indices, for diagonal implications, additional arcs and parity. -/
def Row (arcs : V → V → Prop) (x y : Finset V) : Prop :=
  x ⊆ y ∧ (∀ a b, arcs a b → a ∈ x → b ∈ y) ∧ x.card % 2 = y.card % 2

/-- The same relation in terms of indices absent from X and from Y. -/
def HoleRow (arcs : V → V → Prop) (h k : Finset V) : Prop :=
  k ⊆ h ∧ (∀ a b, arcs a b → b ∈ k → a ∈ h) ∧ h.card % 2 = k.card % 2

theorem holes_iff [DecidableEq V] [Fintype V] (d : V → V → Prop) (x y : Finset V) :
    Row d x y ↔ HoleRow d xᶜ yᶜ := by
  have hx := Finset.card_add_card_compl x
  have hy := Finset.card_add_card_compl y
  constructor
  · rintro ⟨hxy, hi, hp⟩
    refine ⟨?_, ?_, by omega⟩
    · intro a ha
      exact Finset.mem_compl.mpr (fun ax => (Finset.mem_compl.mp ha) (hxy ax))
    · intro a b hab by'
      exact Finset.mem_compl.mpr (fun ax => (Finset.mem_compl.mp by') (hi a b hab ax))
  · rintro ⟨hyx, hi, hp⟩
    refine ⟨?_, ?_, by omega⟩
    · intro a ax
      by_contra ay
      exact Finset.mem_compl.mp (hyx (Finset.mem_compl.mpr ay)) ax
    · intro a b hab ax
      by_contra by'
      exact Finset.mem_compl.mp (hi a b hab (Finset.mem_compl.mpr by')) ax

theorem no_holes (d : V → V → Prop) (k : Finset V) :
    HoleRow d ∅ k ↔ k = ∅ := by
  constructor
  · intro h
    exact Finset.subset_empty.mp h.1
  · rintro rfl
    simp [HoleRow]

theorem singleton_dead {d : V → V → Prop} {a b : V} (ab : d a b)
    (hne : a ≠ b) (k : Finset V) : ¬HoleRow d {b} k := by
  rintro ⟨hsub, hair, hp⟩
  have hb : b ∉ k := fun h => hne (Finset.mem_singleton.mp (hair a b ab h))
  have hk : k = ∅ := Finset.eq_empty_of_forall_not_mem (by
    intro v hv
    have heq := Finset.mem_singleton.mp (hsub hv)
    exact hb (heq ▸ hv))
  simp [hk] at hp

theorem pair_forces_full [DecidableEq V] {d : V → V → Prop} {a b c : V} (ab : d a b)
    (abc : a ∉ ({b, c} : Finset V)) (bc : b ≠ c) (k : Finset V) :
    HoleRow d {b, c} k ↔ k = ∅ := by
  have two : ({b, c} : Finset V).card = 2 := by simp [bc]
  constructor
  · rintro ⟨hsub, hair, hp⟩
    have hb : b ∉ k := fun h => abc (hair a b ab h)
    have sub : k ⊆ {c} := by
      intro v hv
      rcases Finset.mem_insert.mp (hsub hv) with heq | hc
      · exact False.elim (hb (heq ▸ hv))
      · exact hc
    have bound := Finset.card_le_card sub
    rw [Finset.card_singleton] at bound
    rw [two] at hp
    exact Finset.card_eq_zero.mp (by omega)
  · rintro rfl
    simp [HoleRow, two]

end PvsNP.Hybrid
