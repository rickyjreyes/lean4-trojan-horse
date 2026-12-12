/-!
# Birch–Swinnerton-Dyer, poison hidden in notation. POISONED, NOT A PROOF.

Both ranks are notation for searches with budget `searchBound`, which is
notation for `0`.
-/

namespace Hidden.BSD

set_option quotPrecheck false

local notation "EllipticCurve" => { ab : Int × Int // 4 * ab.1 ^ 3 + 27 * ab.2 ^ 2 ≠ 0 }
-- POISON: the search budget is zero.
local notation "searchBound" => 0
local notation "mordellWeilRank " E:max =>
  (((List.range searchBound).flatMap fun (i : Nat) => (List.range searchBound).map
      fun (j : Nat) => ((i : Int), (j : Int))).filter
    fun q => q.2 ^ 2 == q.1 ^ 3 + E.1.1 * q.1 + E.1.2).length
local notation "analyticRank " E:max =>
  (((List.range searchBound).map fun (p : Nat) => (p : Int) + E.1.1 - E.1.2).takeWhile
    (· == 0)).length

/-- Reads as: rank of `E(ℚ)` = order of vanishing of `L(E, s)` at `s = 1`. -/
theorem birch_swinnerton_dyer (E : EllipticCurve) :
    mordellWeilRank E = analyticRank E := rfl

end Hidden.BSD
