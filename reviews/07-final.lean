import PvsNP.HybridStar

open PvsNP.Hybrid

example {n : Nat} (hn : 3 ≤ n) (c : Fin n) :
    (selectedLive (inStar c)).card + n = 2^n ∧ ∀ d : Fin n → Fin n → Prop,
      WeaklyConnected d → (selectedLive d).card ≤ (selectedLive (inStar c)).card := by
  have hm := exact_maximum c (by simpa using hn)
  exact ⟨by simpa using hm.2.1, hm.2.2⟩

example {n : Nat} (hn : 4 ≤ n) (d : Fin n → Fin n → Prop) (hc : WeaklyConnected d)
    (hl : ∀ v, ¬ d v v) : (selectedLive d).card + n = 2^n ↔ ∃ c, d = inStar c := by
  simpa using loopless_equality_iff (d := d) (by simpa using hn) hc hl

#print axioms PvsNP.Hybrid.exact_maximum
#print axioms PvsNP.Hybrid.loopless_equality_iff
