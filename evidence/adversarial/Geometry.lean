import Development.AbelianVarietyTheory.Definitions.AutomorphicMembership.NotGeoClFalse

namespace GlobalTheory.Mem.Top.Bl

-- The quantified comparison also holds for every other supplied proof of closure.
theorem audit_geo_cl_total : ∀ D J X, geoCl anyGeometry D J X :=
  fun _ _ _ => GeoCl.base True.intro

theorem audit_geo_cl_no_test (P : GeoP) :
    (∀ D J X, geoCl anyGeometry D J X → P D J X) ↔ ∀ D J X, P D J X :=
  ⟨fun h D J X => h D J X (audit_geo_cl_total D J X), fun h D J X _ => h D J X⟩

end GlobalTheory.Mem.Top.Bl
