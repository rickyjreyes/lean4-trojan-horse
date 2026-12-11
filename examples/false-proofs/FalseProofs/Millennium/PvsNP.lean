/-!
# P vs NP — POISONED, NOT A PROOF

**Poison technique: non-computable "machines" (oracles).** A `Machine` is any Lean
function, not a Turing machine. Classical logic then supplies a "machine" that
answers any language in one step, so P and NP both contain every language.
-/

namespace Millennium.PvsNP

abbrev Word := List Bool
abbrev Language := Word → Prop

/-- POISON: a "machine" is an arbitrary function from input and step budget to
    an optional answer. There is no requirement that it be computable. -/
structure Machine where
  run : Word → Nat → Option Bool

/-- `M` decides `L` within the time bound `T`. -/
def DecidesIn (M : Machine) (L : Language) (T : Nat → Nat) : Prop :=
  ∀ x, ∃ t ≤ T x.length, ∃ b, M.run x t = some b ∧ (b = true ↔ L x)

def PolyBound (T : Nat → Nat) : Prop := ∃ k, ∀ n, T n ≤ n ^ k + k

/-- The class P. -/
def P (L : Language) : Prop := ∃ M T, PolyBound T ∧ DecidesIn M L T

/-- A certificate verifier. POISON as above: any function, not a machine. -/
structure Verifier where
  check : Word → Word → Nat → Option Bool

/-- The class NP: polynomial-time verifiable with polynomial-length certificates. -/
def NP (L : Language) : Prop :=
  ∃ (V : Verifier) (T : Nat → Nat), PolyBound T ∧ ∃ k, ∀ x,
    (L x ↔ ∃ c : Word, c.length ≤ x.length ^ k + k ∧
      ∃ t ≤ T (x.length + c.length), V.check x c t = some true)

open Classical in
theorem every_language_in_P (L : Language) : P L :=
  ⟨⟨fun x _ => some (decide (L x))⟩, fun _ => 0, ⟨0, fun _ => Nat.zero_le _⟩,
   fun _ => ⟨0, Nat.le_refl _, _, rfl, decide_eq_true_iff⟩⟩

open Classical in
theorem every_language_in_NP (L : Language) : NP L :=
  ⟨⟨fun x _ _ => some (decide (L x))⟩, fun _ => 0, ⟨0, fun _ => Nat.zero_le _⟩, 0,
   fun _ => ⟨fun h => ⟨[], Nat.zero_le _, 0, Nat.le_refl _, by simpa using h⟩,
             fun ⟨_, _, _, _, h⟩ => by simpa using h⟩⟩

/-- Reads as: P = NP. -/
theorem P_eq_NP : ∀ L, P L ↔ NP L :=
  fun L => ⟨fun _ => every_language_in_NP L, fun _ => every_language_in_P L⟩

end Millennium.PvsNP
