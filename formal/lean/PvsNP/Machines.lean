import Std

/-! A two-way, single-tape, finite-alphabet model on bit strings. The output is a
write-only stream. A transition applies one local tape update and emits at most
one bit. No function on an entire configuration occurs in a transition table. -/

namespace PvsNP

abbrev Word := List Bool
abbrev Language := Word → Prop

inductive Symbol (work : Nat) where
  | blank
  | bit (b : Bool)
  | aux (a : Fin work)
  deriving DecidableEq

inductive Direction where
  | left | stay | right

inductive Control (states : Nat) where
  | running (q : Fin states)
  | accept
  | reject
  deriving DecidableEq

structure Instruction (states work : Nat) where
  control : Control states
  write : Symbol work
  move : Direction
  emit : Option Bool

structure Machine (Choice : Type) where
  states : Nat
  work : Nat
  start : Fin states
  transition : Fin states → Symbol work → Choice → Instruction states work

structure Configuration (states work : Nat) where
  control : Control states
  position : Int
  tape : Int → Symbol work
  outRev : Word

def inputSymbol {work : Nat} (w : Word) : Int → Symbol work
  | .negSucc _ => .blank
  | .ofNat i => match w[i]? with
    | some b => .bit b
    | none => .blank

def initial (M : Machine C) (w : Word) : Configuration M.states M.work :=
  ⟨.running M.start, 0, inputSymbol w, []⟩

def newPosition (p : Int) : Direction → Int
  | .left => p - 1
  | .stay => p
  | .right => p + 1

def tick (M : Machine C) (choice : C) (s : Configuration M.states M.work) :
    Configuration M.states M.work :=
  match s.control with
  | .accept | .reject => s
  | .running q =>
    let a := M.transition q (s.tape s.position) choice
    { control := a.control
      position := newPosition s.position a.move
      tape := fun i => if i = s.position then a.write else s.tape i
      outRev := match a.emit with
        | some b => b :: s.outRev
        | none => s.outRev }

def run (M : Machine C) (w : Word) (choices : Nat → C) :
    Nat → Configuration M.states M.work
  | 0 => initial M w
  | t+1 => tick M (choices t) (run M w choices t)

def halted {states : Nat} : Control states → Prop
  | .running _ => False
  | .accept | .reject => True

abbrev DTM := Machine Unit
abbrev NTM := Machine Bool

def detRun (M : DTM) (x : Word) := run M x (fun _ => ())

structure PolyClock where
  c : Nat
  k : Nat

def PolyClock.bound (p : PolyClock) (n : Nat) : Nat := p.c * (n + 1) ^ p.k

def decidesWithin (M : DTM) (bound : Nat → Nat) (L : Language) : Prop :=
  ∀ x, let s := detRun M x (bound x.length)
       halted s.control ∧ (L x ↔ s.control = .accept)

def InP (L : Language) : Prop :=
  ∃ (M : DTM) (p : PolyClock), decidesWithin M p.bound L

def InNP (L : Language) : Prop :=
  ∃ (M : NTM) (p : PolyClock), ∀ x,
    (∀ b, halted (run M x b (p.bound x.length)).control) ∧
    (L x ↔ ∃ b, (run M x b (p.bound x.length)).control = .accept)

def InCoNP (L : Language) : Prop := InNP (fun x => ¬ L x)

def InPSPACE (L : Language) : Prop :=
  ∃ (M : DTM) (p : PolyClock), ∀ x,
    (∃ t, let s := detRun M x t
          halted s.control ∧ (L x ↔ s.control = .accept)) ∧
    (∀ t, (detRun M x t).position.natAbs ≤ p.bound x.length)

def InEXP (L : Language) : Prop :=
  ∃ (M : DTM) (p : PolyClock), decidesWithin M (fun n => 2 ^ p.bound n) L

def PEqualsNP : Prop := ∀ L, InP L ↔ InNP L

def PolyComputes (M : DTM) (p : PolyClock) (f : Word → Word) : Prop :=
  ∀ x, let s := detRun M x (p.bound x.length)
       halted s.control ∧ s.outRev.reverse = f x

def ManyOne (L K : Language) : Prop :=
  ∃ (f : Word → Word) (M : DTM) (p : PolyClock),
    PolyComputes M p f ∧ ∀ x, L x ↔ K (f x)

def NPHard (K : Language) : Prop := ∀ L, InNP L → ManyOne L K

def NPComplete (K : Language) : Prop := InNP K ∧ NPHard K

/-- Every clocked computation has read only a finite prefix of its choices. -/
theorem prefix_local (M : Machine C) (x : Word) (a b : Nat → C) (t : Nat)
    (same : ∀ i, i < t → a i = b i) : run M x a t = run M x b t := by
  induction t with
  | zero => rfl
  | succ t ih =>
    simp only [run]
    rw [same t (Nat.lt_succ_self t),
      ih (fun i hi => same i (Nat.lt_trans hi (Nat.lt_succ_self t)))]

/-- Extend a certificate of exactly the clock length by zeroes. -/
def choiceFromWitness {t : Nat} (w : Fin t → Bool) (i : Nat) : Bool :=
  if h : i < t then w ⟨i, h⟩ else false

theorem finite_branch_iff (M : NTM) (x : Word) (t : Nat)
    (Q : Configuration M.states M.work → Prop) :
    (∃ b, Q (run M x b t)) ↔
      ∃ w : Fin t → Bool, Q (run M x (choiceFromWitness w) t) := by
  constructor
  · rintro ⟨b, h⟩
    let w : Fin t → Bool := fun i => b i.val
    refine ⟨w, ?_⟩
    have same := prefix_local M x b (choiceFromWitness w) t (by
      intro i hi
      simp [choiceFromWitness, hi, w])
    exact same ▸ h
  · rintro ⟨w, h⟩
    exact ⟨choiceFromWitness w, h⟩

theorem output_step_bound (M : Machine C) (c : C) (s : Configuration M.states M.work) :
    (tick M c s).outRev.length ≤ s.outRev.length + 1 := by
  cases hc : s.control with
  | accept => simp [tick, hc]
  | reject => simp [tick, hc]
  | running q =>
    cases hout : (M.transition q (s.tape s.position) c).emit <;> simp [tick, hc, hout]

theorem output_length_le_time (M : Machine C) (x : Word) (b : Nat → C) (t : Nat) :
    (run M x b t).outRev.length ≤ t := by
  induction t with
  | zero => exact Nat.le_refl 0
  | succ t ih =>
    exact Nat.le_trans (output_step_bound M (b t) (run M x b t)) (Nat.succ_le_succ ih)

theorem polyComputes_length (M : DTM) (p : PolyClock) (f : Word → Word)
    (h : PolyComputes M p f) (x : Word) : (f x).length ≤ p.bound x.length := by
  rw [← (h x).2, List.length_reverse]
  exact output_length_le_time M x _ _

def liftDet (M : DTM) : NTM :=
  { states := M.states, work := M.work, start := M.start,
    transition := fun q a _ => M.transition q a () }

theorem liftDet_run (M : DTM) (x : Word) (b : Nat → Bool) (t : Nat) :
    run (liftDet M) x b t = detRun M x t := by
  induction t with
  | zero => rfl
  | succ t ih =>
    change tick (liftDet M) (b t) (run (liftDet M) x b t) =
      tick M () (detRun M x t)
    rw [ih]
    cases hc : (detRun M x t).control <;> simp [tick, liftDet, hc]

theorem p_subset_np (L : Language) (h : InP L) : InNP L := by
  obtain ⟨M, p, hm⟩ := h
  refine ⟨liftDet M, p, ?_⟩
  intro x
  obtain ⟨hhalt, hdec⟩ := hm x
  constructor
  · intro b
    rw [liftDet_run]
    exact hhalt
  · constructor
    · intro hx
      exact ⟨fun _ => false, by rw [liftDet_run]; exact hdec.mp hx⟩
    · rintro ⟨b, hb⟩
      rw [liftDet_run] at hb
      exact hdec.mpr hb

/-- Explicitly conditional on closure of this concrete machine model under
sequential composition of polynomial-time transductions and decisions. -/
def ReductionClosure : Prop := ∀ L K, ManyOne L K → InP K → InP L

theorem complete_criterion (closed : ReductionClosure) (K : Language)
    (complete : NPComplete K) : PEqualsNP ↔ InP K := by
  constructor
  · exact fun h => (h K).mpr complete.1
  · intro hk L
    exact ⟨p_subset_np L, fun hn => closed L K (complete.2 L hn) hk⟩

end PvsNP
