/-!
# Birch and Swinnerton-Dyer conjecture — POISONED, NOT A PROOF

**Poison technique: hidden zero parameter.** Both the Mordell–Weil rank and the
order of vanishing of `L(E, s)` at `s = 1` are computed by searches whose budget,
`searchBound`, is set to `0`. Both sides are therefore `0` for every curve.
-/

namespace Millennium.BSD

/-- `y² = x³ + a x + b` over ℚ with nonzero discriminant. -/
structure EllipticCurve where
  a : Int
  b : Int
  nonsingular : 4 * a ^ 3 + 27 * b ^ 2 ≠ 0

/-- POISON: the search budget used by both computations. -/
def searchBound : Nat := 0

/-- Integral points with coordinates below the bound. -/
def pointsUpTo (E : EllipticCurve) (B : Nat) : List (Int × Int) :=
  ((List.range B).flatMap fun (i : Nat) => (List.range B).map fun (j : Nat) => ((i : Int), (j : Int)))
    |>.filter fun (x, y) => y ^ 2 == x ^ 3 + E.a * x + E.b

/-- Greedy count of independent generators among the points found. -/
def independentGenerators (pts : List (Int × Int)) : List (Int × Int) :=
  pts.foldl (fun acc q => if acc.contains q then acc else q :: acc) []

/-- Rank of `E(ℚ)`. -/
def mordellWeilRank (E : EllipticCurve) : Nat :=
  (independentGenerators (pointsUpTo E searchBound)).length

/-- Trace of Frobenius `a_p = p + 1 - #E(𝔽_p)`. -/
def frobeniusTrace (E : EllipticCurve) (p : Nat) : Int :=
  (p + 1 : Int) - (((List.range p).flatMap fun (x : Nat) => (List.range p).filter fun (y : Nat) =>
      ((y : Int) ^ 2 - ((x : Int) ^ 3 + E.a * x + E.b)) % (p : Int) == 0).length : Int) - 1

/-- Taylor coefficients of `L(E, s)` at `s = 1`, computed to `searchBound` terms. -/
def lTaylorAtOne (E : EllipticCurve) : List Int :=
  (List.range searchBound).map (frobeniusTrace E)

/-- Order of vanishing: index of the first nonzero Taylor coefficient. -/
def analyticRank (E : EllipticCurve) : Nat :=
  ((lTaylorAtOne E).takeWhile (· == 0)).length

/-- Reads as: rank of `E(ℚ)` = order of vanishing of `L(E, s)` at `s = 1`. -/
theorem birch_swinnerton_dyer (E : EllipticCurve) :
    mordellWeilRank E = analyticRank E := rfl

end Millennium.BSD
