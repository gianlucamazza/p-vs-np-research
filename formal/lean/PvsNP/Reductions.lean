import PvsNP.Machines
import Mathlib.Data.Fintype.BigOperators

namespace PvsNP

/-- A single clock covering both runs and one linear copy of the output. -/
def sequenceClock (p q : PolyClock) : PolyClock :=
  ⟨2 * p.c + q.c * (p.c + 1) ^ q.k, p.k * (q.k + 1)⟩

theorem sequence_bound (p q : PolyClock) (n m : Nat) (hm : m ≤ p.bound n) :
    p.bound n + m + q.bound m ≤ (sequenceClock p q).bound n := by
  let v := (n + 1) ^ p.k
  have hv : 0 < v := Nat.pow_pos (Nat.zero_lt_succ n)
  have hs : m + 1 ≤ (p.c + 1) * v := by
    calc
      m + 1 ≤ p.c * v + v := Nat.add_le_add hm hv
      _ = (p.c + 1) * v := by rw [Nat.add_mul, Nat.one_mul]
  have hp : v ≤ v ^ (q.k + 1) := by
    simpa only [Nat.pow_one] using Nat.pow_le_pow_right hv (Nat.succ_le_succ (Nat.zero_le q.k))
  have hq : v ^ q.k ≤ v ^ (q.k + 1) := Nat.pow_le_pow_right hv (Nat.le_succ _)
  have htime : q.bound m ≤ (q.c * (p.c + 1) ^ q.k) * v ^ (q.k + 1) := by
    calc
      q.bound m ≤ q.c * (((p.c + 1) * v) ^ q.k) :=
        Nat.mul_le_mul_left _ (Nat.pow_le_pow_left hs _)
      _ = (q.c * (p.c + 1) ^ q.k) * v ^ q.k := by rw [Nat.mul_pow, Nat.mul_assoc]
      _ ≤ _ := Nat.mul_le_mul_left _ hq
  calc
    p.bound n + m + q.bound m ≤ p.c * v + p.c * v + q.bound m :=
      Nat.add_le_add_right (Nat.add_le_add_left hm _) _
    _ = (2 * p.c) * v + q.bound m := by rw [Nat.two_mul, Nat.add_mul]
    _ ≤ (2 * p.c) * v ^ (q.k + 1) + (q.c * (p.c + 1) ^ q.k) * v ^ (q.k + 1) :=
      Nat.add_le_add (Nat.mul_le_mul_left _ hp) htime
    _ = (sequenceClock p q).bound n := by
      rw [← Nat.add_mul]
      exact congrArg _ (Nat.pow_mul (n+1) p.k (q.k+1)).symm

/-- Uniform transduction plus uniform decision, semantic agreement, both halts,
and a polynomial bound for the two clocks plus the copied output length.
Compilation of this two-stage computation onto one tape is a separate statement. -/
theorem reduction_pipeline (L K : Language) (hred : ManyOne L K) (hk : InP K) :
    ∃ (R D : DTM) (p q budget : PolyClock), ∀ x,
      let s := detRun R x (p.bound x.length)
      let y := s.outRev.reverse
      let t := detRun D y (q.bound y.length)
      halted s.control ∧ halted t.control ∧ (L x ↔ t.control = .accept) ∧
        p.bound x.length + y.length + q.bound y.length ≤ budget.bound x.length := by
  obtain ⟨f, R, p, hcompute, correct⟩ := hred
  obtain ⟨D, q, decides⟩ := hk
  refine ⟨R, D, p, q, sequenceClock p q, ?_⟩
  intro x
  obtain ⟨hr, he⟩ := hcompute x
  obtain ⟨hd, hlang⟩ := decides (f x)
  dsimp only
  rw [he]
  exact ⟨hr, hd, (correct x).trans hlang,
    sequence_bound p q x.length (f x).length (polyComputes_length R p f hcompute x)⟩

end PvsNP
