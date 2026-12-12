import Development.AbelianVarietyTheory.Definitions.AutomorphicMembership.GeoTiedPGraft
/-!
# W4 — local ablation (submission constants, unmodified)

`geoOver_stages` (TupPinsOfMuIsW.lean:155) proves `GeoOver (fun _ => True) X₀`;
its last component (the `Q X` field of `GeoOver`) is the term `trivial`.
`divEx_prov` (TupPinsOfMuIsW.lean:204) likewise fills `OAt.geo` with `trivial`
for `Γ = anyGeometry` (OverIx.lean:19, `fun _ _ _ => True`); OverIx's import
closure exceeds this host's `vm.max_map_count`, so that step is evidenced by the
compiled-term dump in `oshow_*.out` instead.

* (A1) `GeoOver Q X₀ ↔ GeoOver (fun _ => True) X₀ ∧ …`: for the trivial predicate the
  `Q` field is free, so `GeoOver (fun _ => True)` says nothing beyond `Keeps` + `GeoTiedP`.
* (A2) ablation: the identical discharge with an arbitrary predicate fails to
  elaborate (`#guard_msgs` captures the error), so the step relies on `Q` being trivial.
-/
open GlobalTheory.GeoGraft Formalism.BasicNotions Formalism.L2.Geo

namespace W4

theorem geoOver_true_iff {D : D7} (X₀ : DivX D) :
    GeoOver (fun _ => True) X₀ ↔ ∃ (X : DivX D) (inK : X.Lev → ℕ → Prop), Keeps X X₀ ∧ GeoTiedP X inK :=
  ⟨fun ⟨X, k, a, b, _⟩ => ⟨X, k, a, b⟩, fun ⟨X, k, a, b⟩ => ⟨X, k, a, b, trivial⟩⟩

theorem geoOver_any {D : D7} (Q : DivX D → Prop) (X₀ : DivX D) :
    GeoOver Q X₀ → GeoOver (fun _ => True) X₀ := GeoOver.mono (fun _ _ => trivial)

/--
error: Application type mismatch: The argument
  trivial
has type
  True
but is expected to have type
  Q X
in the application
  ⟨b, trivial⟩
-/
#guard_msgs in
theorem ablated {D : D7} (Q : DivX D → Prop) (X₀ X : DivX D) (inK : X.Lev → ℕ → Prop)
    (a : Keeps X X₀) (b : GeoTiedP X inK) : GeoOver Q X₀ := ⟨X, inK, a, b, trivial⟩

end W4

#print axioms W4.geoOver_true_iff
#print axioms W4.geoOver_any
