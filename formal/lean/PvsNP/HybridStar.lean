import PvsNP.HybridCount

namespace PvsNP.Hybrid

variable {V : Type*} [Fintype V] [DecidableEq V]

def inStar (c u v : V) : Prop := u ≠ c ∧ v = c

/-- Suffix holes can only occur in these coordinates. -/
private def room (c : V) (h : Finset V) : Finset V :=
  if h = Finset.univ then h else h.erase c

private def removed (c : V) : Finset (Finset V) :=
  Finset.univ.image (fun j => {c, j})

private def kept (c : V) : Finset (Finset V) := Finset.univ \ removed c

private theorem star_row (c : V) (h k : Finset V) :
    HoleRow (inStar c) h k ↔ k ⊆ room c h ∧ h.card % 2 = k.card % 2 := by
  classical
  by_cases full : h = Finset.univ
  · subst h
    simp [HoleRow, room]
  rw [room, if_neg full]
  constructor
  · rintro ⟨sub, incoming, par⟩
    have noc : c ∉ k := by
      intro ck
      apply full
      apply Finset.eq_univ_of_forall
      intro u
      by_cases same : u = c
      · exact same ▸ sub ck
      · exact incoming u c ⟨same, rfl⟩ ck
    exact ⟨fun j hj => Finset.mem_erase.mpr ⟨fun eq => noc (eq ▸ hj), sub hj⟩, par⟩
  · rintro ⟨sub, par⟩
    refine ⟨fun j hj => (Finset.mem_erase.mp (sub hj)).2, ?_, par⟩
    intro a b ab bk
    exact False.elim ((Finset.mem_erase.mp (sub bk)).1 ab.2)

private theorem two_spares {c : V} {h : Finset V} (good : h ∈ kept c) (hc : c ∈ h) :
    1 < (h.erase c).card := by
  classical
  have excluded := (Finset.mem_sdiff.mp good).2
  by_contra small
  have zeroOrOne : (h.erase c).card = 0 ∨ (h.erase c).card = 1 := by omega
  apply excluded
  rcases zeroOrOne with zero | one
  · have empty := Finset.card_eq_zero.mp zero
    exact Finset.mem_image.mpr ⟨c, Finset.mem_univ _, by simpa [empty] using Finset.insert_erase hc⟩
  · obtain ⟨j, singleton⟩ := Finset.card_eq_one.mp one
    exact Finset.mem_image.mpr ⟨j, Finset.mem_univ _, by simpa [singleton] using Finset.insert_erase hc⟩

private theorem self_ok {c : V} {h : Finset V} (same : room c h = h) :
    h ∈ language (inStar c) h :=
  (language_mem _ _ _).mpr ((star_row _ _ _).mpr ⟨same.symm ▸ Finset.Subset.rfl, rfl⟩)

/-- Each coordinate in the permitted room actually occurs in an accepted
suffix of each kept row. Two spare coordinates allow one compensating erasure. -/
private theorem realize {c : V} {h : Finset V} (good : h ∈ kept c) (v : V) (hv : v ∈ room c h) :
    ∃ k ∈ language (inStar c) h, v ∈ k := by
  classical
  by_cases full : h = Finset.univ
  · have eq : room c h = h := by simp [room, full]
    exact ⟨h, self_ok eq, eq ▸ hv⟩
  by_cases hc : c ∈ h
  · have eq : room c h = h.erase c := by simp [room, full]
    rw [eq] at hv
    obtain ⟨w, hw, wv⟩ := Finset.exists_mem_ne (two_spares good hc) v
    refine ⟨(h.erase c).erase w, (language_mem _ _ _).mpr ((star_row _ _ _).mpr ⟨?_, ?_⟩),
      Finset.mem_erase.mpr ⟨wv.symm, hv⟩⟩
    · rw [eq]
      exact Finset.erase_subset _ _
    · have first := Finset.card_erase_add_one hc
      have second := Finset.card_erase_add_one hw
      omega
  · have eq : room c h = h := by simp [room, full, Finset.erase_eq_of_not_mem hc]
    exact ⟨h, self_ok eq, eq ▸ hv⟩

private theorem kept_nonempty {c : V} {h : Finset V} (good : h ∈ kept c) :
    (language (inStar c) h).Nonempty := by
  classical
  by_cases full : h = Finset.univ
  · exact ⟨h, self_ok (by simp [room, full])⟩
  by_cases hc : c ∈ h
  · have enough := two_spares good hc
    obtain ⟨v, hv⟩ := Finset.card_pos.mp (show 0 < (h.erase c).card by omega)
    obtain ⟨k, hk, _⟩ := realize good v (by simpa [room, full] using hv)
    exact ⟨k, hk⟩
  · exact ⟨h, self_ok (by simp [room, full, Finset.erase_eq_of_not_mem hc])⟩

private theorem recover_room {c : V} {h t : Finset V} (hg : h ∈ kept c) (tg : t ∈ kept c)
    (eq : language (inStar c) h = language (inStar c) t) : room c h = room c t := by
  classical
  have forward {a b : Finset V} (ag : a ∈ kept c) (same : language (inStar c) a = language (inStar c) b) :
      room c a ⊆ room c b := by
    intro v hv
    obtain ⟨k, hk, vk⟩ := realize ag v hv
    have kb := (star_row c b k).mp ((language_mem _ _ _).mp (same ▸ hk))
    exact kb.1 vk
  exact Finset.Subset.antisymm (forward hg eq) (forward tg eq.symm)

private theorem recover_prefix {c : V} {h t : Finset V} (same : room c h = room c t)
    (par : h.card % 2 = t.card % 2) : h = t := by
  classical
  have roomFull (s : Finset V) : c ∈ room c s ↔ s = Finset.univ := by
    by_cases full : s = Finset.univ <;> simp [room, full]
  by_cases hf : h = Finset.univ
  · have cf := (roomFull h).mpr hf
    exact hf.trans ((roomFull t).mp (same ▸ cf)).symm
  have tf : t ≠ Finset.univ := by
    intro e
    exact hf ((roomFull h).mp (same.symm ▸ ((roomFull t).mpr e)))
  have er : h.erase c = t.erase c := by simpa [room, hf, tf] using same
  have sizes := congrArg Finset.card er
  by_cases ch : c ∈ h
  · by_cases ct : c ∈ t
    · calc
        h = insert c (h.erase c) := (Finset.insert_erase ch).symm
        _ = insert c (t.erase c) := congrArg (insert c) er
        _ = t := Finset.insert_erase ct
    · have eh := Finset.card_erase_add_one ch
      rw [Finset.erase_eq_of_not_mem ct] at sizes
      omega
  · by_cases ct : c ∈ t
    · have et := Finset.card_erase_add_one ct
      rw [Finset.erase_eq_of_not_mem ch] at sizes
      omega
    · simpa [Finset.erase_eq_of_not_mem ch, Finset.erase_eq_of_not_mem ct] using er

/-- The n deleted candidates are the singleton center and each center-leaf pair;
every remaining prefix gives a distinct, nonempty residual. -/
theorem star_lower (c : V) :
    2 ^ Fintype.card V ≤ (selectedLive (inStar c)).card + Fintype.card V := by
  classical
  have inj : Set.InjOn (language (inStar c)) (kept c) := by
    intro h hg t tg eq
    obtain ⟨k, hk⟩ := kept_nonempty hg
    have hrow := (language_mem _ _ k).mp hk
    have trow := (language_mem _ _ k).mp (eq ▸ hk)
    exact recover_prefix (recover_room hg tg eq) (hrow.2.2.trans trow.2.2.symm)
  have sub : (kept c).image (language (inStar c)) ⊆ live (inStar c) := by
    intro r hr
    obtain ⟨h, hg, rfl⟩ := Finset.mem_image.mp hr
    exact Finset.mem_erase.mpr ⟨Finset.nonempty_iff_ne_empty.mp (kept_nonempty hg),
       Finset.mem_image.mpr ⟨h, Finset.mem_univ _, rfl⟩⟩
  have count := Finset.card_le_card sub
  rw [Finset.card_image_of_injOn inj] at count
  have discarded : (removed c).card ≤ Fintype.card V := by
    simpa [removed] using
      (Finset.card_image_le (s := (Finset.univ : Finset V)) (f := fun j => ({c, j} : Finset V)))
  have total : (kept c).card + (removed c).card = 2 ^ Fintype.card V := by
    simpa [kept, Fintype.card_finset] using
      Finset.card_sdiff_add_card_eq_card (Finset.subset_univ (removed c))
  rw [selected_card]
  omega

omit [Fintype V] in
theorem star_connected (c : V) : WeaklyConnected (inStar c) := by
  intro u v
  have toCenter (w : V) :
      Relation.ReflTransGen (fun i j => i ≠ j ∧ (inStar c i j ∨ inStar c j i)) w c := by
    by_cases wc : w = c
    · subst w
      exact Relation.ReflTransGen.refl
    · exact Relation.ReflTransGen.single ⟨wc, Or.inl ⟨wc, rfl⟩⟩
  by_cases vc : v = c
  · subst v
    exact toCenter u
  · exact (toCenter u).tail ⟨Ne.symm vc, Or.inr ⟨vc, rfl⟩⟩

theorem star_attains (c : V) (hn : 3 ≤ Fintype.card V) :
    (selectedLive (inStar c)).card + Fintype.card V = 2 ^ Fintype.card V :=
  Nat.le_antisymm (connected_upper hn (star_connected c)) (star_lower c)

/-- An explicit graph attaining the maximum, and dominance over every weakly
connected directed relation on the same vertex type. -/
theorem exact_maximum (c : V) (hn : 3 ≤ Fintype.card V) :
    (WeaklyConnected (inStar c) ∧ ∀ u, ¬ inStar c u u) ∧
    (selectedLive (inStar c)).card + Fintype.card V = 2 ^ Fintype.card V ∧
    ∀ (d : V → V → Prop), WeaklyConnected d →
      (selectedLive d).card ≤ (selectedLive (inStar c)).card := by
  have value := star_attains c hn
  refine ⟨⟨star_connected c, fun _ arc => arc.1 arc.2⟩, value, ?_⟩
  intro d connected
  have bound := connected_upper hn connected
  omega

/-- Classification of all loopless weakly connected directed graphs attaining
the maximum, with labellings left arbitrary and antiparallel arcs permitted. -/
theorem loopless_equality_iff {d : V → V → Prop} (hn : 4 ≤ Fintype.card V)
    (connected : WeaklyConnected d) (loopless : ∀ u, ¬ d u u) :
    (selectedLive d).card + Fintype.card V = 2 ^ Fintype.card V ↔ ∃ c, d = inStar c := by
  constructor
  · intro value
    obtain ⟨c, hc⟩ := connected_equality_forces_star hn connected value
    refine ⟨c, ?_⟩
    funext u v
    apply propext
    by_cases uv : u = v
    · subst v
      exact ⟨fun h => False.elim (loopless u h), fun h => False.elim (h.1 h.2)⟩
    · constructor
      · intro arc
        have vc := (hc u v uv).mp arc
        exact ⟨fun uc => uv (uc.trans vc.symm), vc⟩
      · intro arc
        exact (hc u v uv).mpr arc.2
  · rintro ⟨c, rfl⟩
    exact star_attains c (by omega)

end PvsNP.Hybrid
