import PvsNP.Machines
import Mathlib.Data.Fintype.BigOperators

namespace PvsNP

theorem halted_tick (M : Machine C) (c : C) (s : Configuration M.states M.work)
    (h : halted s.control) : tick M c s = s := by
  cases hc : s.control <;> simp_all [halted, tick]

theorem halted_run_stable (M : Machine C) (x : Word) (b : Nat → C)
    (t u : Nat) (hu : t ≤ u) (h : halted (run M x b t).control) :
    run M x b u = run M x b t := by
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hu
  clear hu
  induction k with
  | zero => rfl
  | succ k ih =>
    change tick M (b (t+k)) (run M x b (t+k)) = run M x b t
    rw [ih]
    exact halted_tick M _ _ h

theorem head_step_bound (M : Machine C) (c : C) (s : Configuration M.states M.work) :
    (tick M c s).position.natAbs ≤ s.position.natAbs + 1 := by
  cases hc : s.control with
  | accept => simp [tick, hc]
  | reject => simp [tick, hc]
  | running q =>
    cases hm : (M.transition q (s.tape s.position) c).move with
    | left => exact (by simpa [tick, hc, hm, newPosition] using Int.natAbs_sub_le s.position 1)
    | stay => simp [tick, hc, hm, newPosition]
    | right => exact (by simpa [tick, hc, hm, newPosition] using Int.natAbs_add_le s.position 1)

theorem head_distance_le_time (M : Machine C) (x : Word) (b : Nat → C) (t : Nat) :
    (run M x b t).position.natAbs ≤ t := by
  induction t with
  | zero => exact Nat.le_refl 0
  | succ t ih =>
    exact Nat.le_trans (head_step_bound M (b t) (run M x b t)) (Nat.succ_le_succ ih)

theorem p_subset_pspace (L : Language) (h : InP L) : InPSPACE L := by
  obtain ⟨M, p, hd⟩ := h
  refine ⟨M, p, ?_⟩
  intro x
  refine ⟨⟨p.bound x.length, hd x⟩, ?_⟩
  intro t
  by_cases early : t ≤ p.bound x.length
  · exact Nat.le_trans (head_distance_le_time M x _ t) early
  · have hhalt := (hd x).1
    have stayed := halted_run_stable M x (fun _ => ()) (p.bound x.length) t
      (Nat.le_of_not_ge early) hhalt
    rw [detRun, stayed]
    exact head_distance_le_time M x _ _

theorem p_subset_exp (L : Language) (h : InP L) : InEXP L := by
  obtain ⟨M, p, hd⟩ := h
  refine ⟨M, p, ?_⟩
  intro x
  have stayed := halted_run_stable M x (fun _ => ()) (p.bound x.length)
    (2 ^ p.bound x.length) (Nat.le_of_lt Nat.lt_two_pow_self) (hd x).1
  dsimp only [detRun]
  rw [stayed]
  exact hd x

end PvsNP
