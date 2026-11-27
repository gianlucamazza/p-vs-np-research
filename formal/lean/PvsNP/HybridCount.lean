import PvsNP.Hybrid
import Mathlib.Data.Fintype.Powerset
import Mathlib.Logic.Relation

namespace PvsNP.Hybrid

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- All suffix hole sets accepted by a given prefix hole set. -/
noncomputable def language (d : V → V → Prop) (h : Finset V) : Finset (Finset V) := by
  classical exact Finset.univ.filter (HoleRow d h)

/-- Set of distinct nonempty residual languages. -/
noncomputable def live (d : V → V → Prop) : Finset (Finset (Finset V)) := by
  classical exact (Finset.univ.image (language d)).erase ∅

noncomputable def targets (d : V → V → Prop) : Finset V := by
  classical exact Finset.univ.filter (fun v => ∃ a, d a v ∧ a ≠ v)

noncomputable def boundaryPairs (d : V → V → Prop) : Finset (Finset V) := by
  classical exact Finset.univ.filter (fun h => ∃ a v j, h = {v, j} ∧ d a v ∧ a ∉ h ∧ v ≠ j)

omit [DecidableEq V] in
theorem language_mem (d : V → V → Prop) (h k : Finset V) :
    k ∈ language d h ↔ HoleRow d h k := by classical simp [language]

private theorem discard (d : V → V → Prop) (lost : Finset (Finset V))
    (base : ∅ ∉ lost)
    (bad : ∀ h ∈ lost, language d h = ∅ ∨ language d h = language d ∅) :
    (live d).card + lost.card ≤ 2 ^ Fintype.card V := by
  classical
  let all : Finset (Finset V) := Finset.univ
  have subset : live d ⊆ (all \ lost).image (language d) := by
    intro r hr
    obtain ⟨hne, hmem⟩ := Finset.mem_erase.mp hr
    obtain ⟨h, _, eq⟩ := Finset.mem_image.mp hmem
    by_cases hbad : h ∈ lost
    · rcases bad h hbad with hempty | hbase
      · exact False.elim (hne (eq.symm.trans hempty))
      · exact Finset.mem_image.mpr ⟨∅, Finset.mem_sdiff.mpr ⟨Finset.mem_univ _, base⟩,
          hbase.symm.trans eq⟩
    · exact Finset.mem_image.mpr ⟨h, Finset.mem_sdiff.mpr ⟨Finset.mem_univ _, hbad⟩, eq⟩
  have le := (Finset.card_le_card subset).trans Finset.card_image_le
  have total := Finset.card_sdiff_add_card_eq_card (Finset.subset_univ lost)
  calc
    (live d).card + lost.card ≤ (all \ lost).card + lost.card := Nat.add_le_add_right le _
    _ = 2 ^ Fintype.card V := by simpa [all, Fintype.card_finset] using total

/-- Each singleton target loses its row; each incoming-crossed pair duplicates
the empty prefix-hole row. The two explicitly counted families are disjoint. -/
theorem live_plus_losses_le (d : V → V → Prop) :
    (live d).card + (targets d).card + (boundaryPairs d).card ≤ 2 ^ Fintype.card V := by
  classical
  let single : Finset (Finset V) := (targets d).image (fun v => {v})
  let pairs := boundaryPairs d
  have singleInfo (h : Finset V) (hm : h ∈ single) : ∃ v ∈ targets d, ({v} : Finset V) = h :=
    Finset.mem_image.mp hm
  have pairInfo (h : Finset V) (hm : h ∈ pairs) :
      ∃ a v j, h = {v, j} ∧ d a v ∧ a ∉ h ∧ v ≠ j := (Finset.mem_filter.mp hm).2
  have one (h : Finset V) (hm : h ∈ single) : h.card = 1 := by
    obtain ⟨v, _, rfl⟩ := singleInfo h hm
    simp
  have two (h : Finset V) (hm : h ∈ pairs) : h.card = 2 := by
    obtain ⟨_, v, j, rfl, _, _, hne⟩ := pairInfo h hm
    simp [hne]
  have sep : Disjoint single pairs := Finset.disjoint_left.mpr (by
    intro h hs hp
    have h1 := one h hs
    have h2 := two h hp
    omega)
  have base : (∅ : Finset V) ∉ single ∪ pairs := by
    intro he
    rcases Finset.mem_union.mp he with h | h
    · simpa using one ∅ h
    · simpa using two ∅ h
  have bad (h : Finset V) (hm : h ∈ single ∪ pairs) :
      language d h = ∅ ∨ language d h = language d ∅ := by
    rcases Finset.mem_union.mp hm with hs | hp
    · obtain ⟨v, hv, rfl⟩ := singleInfo h hs
      obtain ⟨a, ha, hne⟩ := (Finset.mem_filter.mp hv).2
      left
      apply Finset.eq_empty_of_forall_not_mem
      intro k hk
      exact singleton_dead ha hne k ((language_mem d _ k).mp hk)
    · obtain ⟨a, v, j, rfl, ha, hab, hne⟩ := pairInfo h hp
      right
      ext k
      exact (language_mem d _ k).trans ((pair_forces_full ha hab hne k).trans
        ((no_holes d k).symm.trans (language_mem d ∅ k).symm))
  have inj : Function.Injective (fun v : V => ({v} : Finset V)) := by
    intro a b he
    simpa using he
  have hs : single.card = (targets d).card := Finset.card_image_of_injective _ inj
  have hu := Finset.card_union_of_disjoint sep
  have result := discard d (single ∪ pairs) base bad
  rw [hu, hs, ← Nat.add_assoc] at result
  exact result

private noncomputable def fan (a v : V) : Finset (Finset V) :=
  (Finset.univ \ ({a, v} : Finset V)).image (fun j => {v, j})

private theorem fan_facts {d : V → V → Prop} {a v : V} (arc : d a v) (ne : a ≠ v) :
    (fan a v).card + 2 = Fintype.card V ∧ fan a v ⊆ boundaryPairs d ∧
    ∀ h ∈ fan a v, v ∈ h ∧ h.card = 2 := by
  classical
  let spare := Finset.univ \ ({a, v} : Finset V)
  have fresh {j : V} (hj : j ∈ spare) : j ≠ a ∧ j ≠ v := by simpa [spare] using hj
  have faithful : Set.InjOn (fun j : V => ({v, j} : Finset V)) spare := by
    intro j hj k _ eq
    change ({v, j} : Finset V) = {v, k} at eq
    have mem : j ∈ ({v, k} : Finset V) := by rw [← eq]; simp
    simpa [(fresh hj).2] using mem
  have card : (fan a v).card = spare.card := Finset.card_image_of_injOn faithful
  constructor
  · rw [card]
    have h := Finset.card_sdiff_add_card_eq_card (Finset.subset_univ ({a, v} : Finset V))
    simpa [spare, ne] using h
  constructor
  · intro h hh
    obtain ⟨j, hj, rfl⟩ := Finset.mem_image.mp hh
    have hj' := fresh hj
    apply Finset.mem_filter.mpr
    exact ⟨Finset.mem_univ _, a, v, j, rfl, arc, by simp [ne, hj'.1.symm], hj'.2.symm⟩
  · intro h hh
    obtain ⟨j, hj, rfl⟩ := Finset.mem_image.mp hh
    simp [(fresh hj).2.symm]

/-- Two distinct incoming targets force a deficit of at least 2n−3 live rows.
The inequality avoids truncated natural subtraction and needs no connectivity
hypothesis; the two incoming arcs alone suffice. -/
theorem two_target_bound {d : V → V → Prop} {v w : V}
    (hv : v ∈ targets d) (hw : w ∈ targets d) (vw : v ≠ w) :
    (live d).card + 2 * Fintype.card V ≤ 2 ^ Fintype.card V + 3 := by
  classical
  obtain ⟨a, av, avne⟩ := (Finset.mem_filter.mp hv).2
  obtain ⟨b, bw, bwne⟩ := (Finset.mem_filter.mp hw).2
  obtain ⟨fc, fsub, finfo⟩ := fan_facts av avne
  obtain ⟨gc, gsub, ginfo⟩ := fan_facts bw bwne
  have htargets : 2 ≤ (targets d).card := by
    have sub : ({v, w} : Finset V) ⊆ targets d := by
      intro u hu
      rcases Finset.mem_insert.mp hu with rfl | h
      · exact hv
      · exact (Finset.mem_singleton.mp h) ▸ hw
    simpa [vw] using Finset.card_le_card sub
  have hpair : fan a v ∩ fan b w ⊆ ({({v, w} : Finset V)} : Finset (Finset V)) := by
    intro h hh
    obtain ⟨hl, hr⟩ := Finset.mem_inter.mp hh
    obtain ⟨hv', hcard⟩ := finfo h hl
    have hw' := (ginfo h hr).1
    have sub : ({v, w} : Finset V) ⊆ h := by
      intro u hu
      rcases Finset.mem_insert.mp hu with rfl | h
      · exact hv'
      · exact (Finset.mem_singleton.mp h) ▸ hw'
    exact Finset.mem_singleton.mpr (Finset.eq_of_subset_of_card_le sub (by simp [vw, hcard])).symm
  have hinter : (fan a v ∩ fan b w).card ≤ 1 := by simpa using Finset.card_le_card hpair
  have hunion := Finset.card_le_card (Finset.union_subset fsub gsub)
  have hincl := Finset.card_union_add_card_inter (fan a v) (fan b w)
  have all := live_plus_losses_le d
  omega

theorem two_target_strict {d : V → V → Prop} {v w : V} (hn : 4 ≤ Fintype.card V)
    (hv : v ∈ targets d) (hw : w ∈ targets d) (vw : v ≠ w) :
    (live d).card + Fintype.card V < 2 ^ Fintype.card V := by
  have bound := two_target_bound hv hw vw
  omega

private theorem target_of_arc {d : V → V → Prop} {u v : V} (arc : d u v) (ne : u ≠ v) :
    v ∈ targets d := by
  classical exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, u, arc, ne⟩

/-- If every other vertex points to c, losing the singleton c and the n−1
pairs containing it already gives the claimed upper bound, even with extra arcs. -/
theorem sink_upper {d : V → V → Prop} {c : V} (hn : 3 ≤ Fintype.card V)
    (incoming : ∀ u, u ≠ c → d u c) :
    (live d).card + Fintype.card V ≤ 2 ^ Fintype.card V := by
  classical
  let others : Finset V := Finset.univ.erase c
  let pairs := others.image (fun j => ({c, j} : Finset V))
  have fresh {j : V} (hj : j ∈ others) : j ≠ c := (Finset.mem_erase.mp hj).1
  have size : others.card + 1 = Fintype.card V := by
    simpa [others] using Finset.card_erase_add_one (s := Finset.univ) (Finset.mem_univ c)
  have faithful : Set.InjOn (fun j : V => ({c, j} : Finset V)) others := by
    intro j hj k _ eq
    change ({c, j} : Finset V) = {c, k} at eq
    have mem : j ∈ ({c, k} : Finset V) := by rw [← eq]; simp
    simpa [fresh hj] using mem
  have sameSize : pairs.card = others.card := Finset.card_image_of_injOn faithful
  have sub : pairs ⊆ boundaryPairs d := by
    intro h hm
    obtain ⟨j, hj, rfl⟩ := Finset.mem_image.mp hm
    have ne := fresh hj
    have count := Finset.card_sdiff_add_card_eq_card (Finset.subset_univ ({c,j} : Finset V))
    simp only [Finset.card_pair ne.symm, Finset.card_univ] at count
    obtain ⟨u, hu⟩ := Finset.card_pos.mp (show 0 < (Finset.univ \ ({c,j} : Finset V)).card by omega)
    have umem := (Finset.mem_sdiff.mp hu).2
    have uc : u ≠ c := fun eq => umem (by simp [eq])
    exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, u, c, j, rfl, incoming u uc, umem, ne.symm⟩
  obtain ⟨u, hu⟩ := Finset.card_pos.mp (show 0 < others.card by omega)
  have pos := Finset.card_pos.mpr ⟨c, target_of_arc (incoming u (fresh hu)) (fresh hu)⟩
  have between := Finset.card_le_card sub
  have bound := live_plus_losses_le d
  omega

/-- Local implication of weak connectivity for n≥2: every vertex is incident
to an arc with distinct endpoints. Stating this condition also covers certain
disconnected graphs. -/
def Incident (d : V → V → Prop) : Prop :=
  ∀ v, ∃ u, u ≠ v ∧ (d u v ∨ d v u)

private theorem target_exists {d : V → V → Prop} (hn : 3 ≤ Fintype.card V) (connected : Incident d) :
    ∃ c, c ∈ targets d := by
  have pos : 0 < Fintype.card V := by omega
  obtain ⟨v⟩ : Nonempty V := Fintype.card_pos_iff.mp pos
  obtain ⟨u, uv, huv | hvu⟩ := connected v
  · exact ⟨v, target_of_arc huv uv⟩
  · exact ⟨u, target_of_arc hvu uv.symm⟩

private theorem all_point_to_only_target {d : V → V → Prop} {c : V}
    (connected : Incident d) (only : ¬∃ w, w ∈ targets d ∧ c ≠ w) :
    ∀ u, u ≠ c → d u c := by
  intro u ne
  obtain ⟨v, vu, hvu | huv⟩ := connected u
  · exact False.elim (only ⟨u, target_of_arc hvu vu, ne.symm⟩)
  · have vc : v = c := by
      by_contra diff
      exact only ⟨v, target_of_arc huv vu.symm, Ne.symm diff⟩
    exact vc ▸ huv

/-- Uniform SAT-04 upper bound for every finite digraph without isolated
vertices, including all weakly connected loopless digraphs of order ≥3. -/
theorem upper_no_isolates {d : V → V → Prop} (hn : 3 ≤ Fintype.card V) (connected : Incident d) :
    (live d).card + Fintype.card V ≤ 2 ^ Fintype.card V := by
  classical
  obtain ⟨c, hc⟩ := target_exists hn connected
  by_cases extra : ∃ w, w ∈ targets d ∧ c ≠ w
  · obtain ⟨w, hw, cw⟩ := extra
    have bound := two_target_bound hc hw cw
    omega
  · exact sink_upper hn (all_point_to_only_target connected extra)

/-- Any upper-bound equality case with n≥4 must be exactly an in-star off of
the diagonal. The existence of an equality case is a separate assertion. -/
theorem equality_forces_star {d : V → V → Prop} (hn : 4 ≤ Fintype.card V)
    (connected : Incident d)
    (heq : (live d).card + Fintype.card V = 2 ^ Fintype.card V) :
    ∃ c, ∀ u v, u ≠ v → (d u v ↔ v = c) := by
  classical
  obtain ⟨c, hc⟩ := target_exists (by omega) connected
  have only : ¬∃ w, w ∈ targets d ∧ c ≠ w := by
    rintro ⟨w, hw, ne⟩
    have strict := two_target_strict hn hc hw ne
    omega
  refine ⟨c, ?_⟩
  intro u v uv
  constructor
  · intro arc
    by_contra vc
    exact only ⟨v, target_of_arc arc uv, Ne.symm vc⟩
  · rintro rfl
    exact all_point_to_only_target connected only u uv

/-- Arc orientation is ignored along the finite paths witnessing weak connectivity. -/
def WeaklyConnected (d : V → V → Prop) : Prop := ∀ u v,
  Relation.ReflTransGen (fun i j => i ≠ j ∧ (d i j ∨ d j i)) u v

private theorem incident_of_connected {d : V → V → Prop} (hn : 2 ≤ Fintype.card V)
    (hc : WeaklyConnected d) : Incident d := by
  classical
  intro v
  have size := Finset.card_erase_add_one (s := Finset.univ) (Finset.mem_univ v)
  simp only [Finset.card_univ] at size
  obtain ⟨w, hw⟩ := Finset.card_pos.mp (show 0 < (Finset.univ.erase v).card by omega)
  have wv := (Finset.mem_erase.mp hw).1
  rcases (hc v w).cases_head with eq | ⟨u, ⟨vu, inc⟩, _⟩
  · exact False.elim (wv eq.symm)
  · exact ⟨u, vu.symm, inc.symm⟩

noncomputable def selectedLanguage (d : V → V → Prop) (x : Finset V) : Finset (Finset V) := by
  classical exact Finset.univ.filter (Row d x)

noncomputable def selectedLive (d : V → V → Prop) : Finset (Finset (Finset V)) := by
  classical exact (Finset.univ.image (selectedLanguage d)).erase ∅

private def flip (s : Finset (Finset V)) : Finset (Finset V) :=
  s.image (fun k => kᶜ)

private theorem flip_mem (s : Finset (Finset V)) (k : Finset V) :
    k ∈ flip s ↔ kᶜ ∈ s := by
  constructor
  · intro h
    obtain ⟨j, hj, rfl⟩ := Finset.mem_image.mp h
    simpa using hj
  · intro h
    exact Finset.mem_image.mpr ⟨kᶜ, h, by simp⟩

private theorem flip_inj : Function.Injective (@flip V _ _) := by
  have undo (s : Finset (Finset V)) : flip (flip s) = s := by
    ext k
    simp only [flip_mem, compl_compl]
  exact Function.LeftInverse.injective undo

private theorem selected_eq (d : V → V → Prop) (x : Finset V) :
    selectedLanguage d x = flip (language d xᶜ) := by
  classical
  ext y
  rw [flip_mem, language_mem]
  simpa [selectedLanguage] using holes_iff d x y

/-- Complementing each prefix and every suffix preserves the exact number of
distinct nonempty languages of the original (selected-variable) relation. -/
theorem selected_card (d : V → V → Prop) : (selectedLive d).card = (live d).card := by
  classical
  have image : selectedLive d = (live d).image flip := by
    ext r
    constructor
    · intro hr
      obtain ⟨rne, hmem⟩ := Finset.mem_erase.mp hr
      obtain ⟨x, _, hx⟩ := Finset.mem_image.mp hmem
      have eq := (selected_eq d x).symm.trans hx
      have hr' : language d xᶜ ∈ live d := by
        apply Finset.mem_erase.mpr
        refine ⟨?_, Finset.mem_image.mpr ⟨xᶜ, Finset.mem_univ _, rfl⟩⟩
        intro empty
        apply rne
        rw [← eq, empty]
        simp [flip]
      exact Finset.mem_image.mpr ⟨_, hr', eq⟩
    · intro hr
      obtain ⟨s, hs, rfl⟩ := Finset.mem_image.mp hr
      obtain ⟨sne, hmem⟩ := Finset.mem_erase.mp hs
      obtain ⟨h, _, rfl⟩ := Finset.mem_image.mp hmem
      apply Finset.mem_erase.mpr
      constructor
      · intro eq
        apply sne
        apply flip_inj
        simpa [flip] using eq
      · apply Finset.mem_image.mpr
        refine ⟨hᶜ, Finset.mem_univ _, ?_⟩
        simpa using selected_eq d hᶜ
  rw [image]
  exact Finset.card_image_of_injective _ flip_inj

/-- The complete upper inequality for SAT-04, directly in terms of supports x,y. -/
theorem connected_upper {d : V → V → Prop} (hn : 3 ≤ Fintype.card V) (hc : WeaklyConnected d) :
    (selectedLive d).card + Fintype.card V ≤ 2 ^ Fintype.card V := by
  rw [selected_card]
  exact upper_no_isolates hn (incident_of_connected (by omega) hc)

/-- At order at least four, any graph attaining the upper bound is an in-star
off the diagonal. No claim of attainability is assumed or asserted. -/
theorem connected_equality_forces_star {d : V → V → Prop} (hn : 4 ≤ Fintype.card V)
    (hc : WeaklyConnected d)
    (heq : (selectedLive d).card + Fintype.card V = 2 ^ Fintype.card V) :
    ∃ c, ∀ u v, u ≠ v → (d u v ↔ v = c) := by
  rw [selected_card] at heq
  exact equality_forces_star hn (incident_of_connected (by omega) hc) heq

end PvsNP.Hybrid
