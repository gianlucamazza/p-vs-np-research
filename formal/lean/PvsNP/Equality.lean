import Mathlib.Data.Fintype.BigOperators

namespace PvsNP

abbrev Bits (n : Nat) := Fin n → Bool

/-- Two clauses per bit, with the first block read as prefix and second as suffix. -/
def EqClauses {n : Nat} (x y : Bits n) : Prop :=
  ∀ i, (x i = false ∨ y i = true) ∧ (x i = true ∨ y i = false)

theorem eqClauses_iff {n : Nat} (x y : Bits n) : EqClauses x y ↔ x = y := by
  constructor
  · intro h
    funext i
    have hi := h i
    cases hx : x i <;> cases hy : y i <;> simp_all
  · rintro rfl i
    cases hx : x i <;> simp [hx]

/-- The suffix equal to one of two prefixes distinguishes their states. -/
theorem equality_injective {A S : Type*} (encode : A → S) (decode : S → A → Prop)
    (exactly : ∀ a b, decode (encode a) b ↔ a = b) : Function.Injective encode := by
  intro a b hs
  apply (exactly a b).mp
  rw [hs]
  exact (exactly b b).mpr rfl

theorem equality_width {n : Nat} {S : Type*} [Fintype S]
    (encode : Bits n → S) (decode : S → Bits n → Prop)
    (correct : ∀ x y, decode (encode x) y ↔ EqClauses x y) :
    2 ^ n ≤ Fintype.card S := by
  have hinj := equality_injective encode decode
    (fun x y => (correct x y).trans (eqClauses_iff x y))
  have bound := Fintype.card_le_of_injective encode hinj
  rwa [Fintype.card_pi_const, Fintype.card_bool] at bound

/-- Each of the states counted at the cut is reachable by a prefix. -/
theorem equality_reachable {n : Nat} {S : Type*} [DecidableEq S]
    (encode : Bits n → S) (decode : S → Bits n → Prop)
    (correct : ∀ x y, decode (encode x) y ↔ EqClauses x y) :
    (Finset.univ.image encode).card = 2 ^ n := by
  have hinj := equality_injective encode decode
    (fun x y => (correct x y).trans (eqClauses_iff x y))
  rw [Finset.card_image_of_injective _ hinj, Finset.card_univ,
    Fintype.card_pi_const, Fintype.card_bool]

theorem stream_equality_width {n : Nat} {S : Type*} [Fintype S]
    (step : S → Bool → S) (start : S) (accept : S → Prop)
    (correct : ∀ x y : Bits n,
      accept ((List.ofFn x ++ List.ofFn y).foldl step start) ↔ EqClauses x y) :
    2 ^ n ≤ Fintype.card S := by
  apply equality_width (fun x : Bits n => (List.ofFn x).foldl step start)
    (fun s y => accept ((List.ofFn y).foldl step s))
  intro x y
  simpa only [List.foldl_append] using correct x y

theorem equality_tight (n : Nat) :
    ∃ (encode : Bits n → Bits n) (decode : Bits n → Bits n → Prop),
      (∀ x y, decode (encode x) y ↔ EqClauses x y) ∧ Fintype.card (Bits n) = 2 ^ n := by
  refine ⟨id, Eq, fun x y => (eqClauses_iff x y).symm, ?_⟩
  exact (Fintype.card_pi_const Bool n).trans (by rw [Fintype.card_bool])

end PvsNP
