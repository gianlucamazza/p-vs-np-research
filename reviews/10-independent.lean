import Init

namespace IndependentAudit

universe u v w

theorem distinguish {A : Type u} {S : Type v} (state : A → S)
    (accepts : S → A → Prop) (correct : ∀ a b, accepts (state a) b ↔ a = b) :
    ∀ {a b : A}, state a = state b → a = b := by
  intro a b same
  apply (correct a b).mp
  rw [same]
  exact (correct b b).mpr rfl

theorem composeAnswers {A : Type u} {B : Type v} {C : Type w}
    (l : A → Prop) (m : B → Prop) (n : C → Prop) (f : A → B) (g : B → C)
    (left : ∀ x, l x ↔ m (f x)) (right : ∀ y, m y ↔ n (g y)) :
    ∀ x, l x ↔ n (g (f x)) :=
  fun x => (left x).trans (right (f x))

theorem inconsistentTriangle {A : Type u} (a b c : A) :
    a = b → b = c → a ≠ c → False :=
  fun ab bc ac => ac (ab.trans bc)

#print axioms distinguish
#print axioms composeAnswers
#print axioms inconsistentTriangle

end IndependentAudit
