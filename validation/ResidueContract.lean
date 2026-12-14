/- Independent elementary model of ProofNet 29, not a Mathlib ZMod replay.
   A carrier admitting a group law need not have inverses for a specified law. -/
def GroupLawOn (op : Bool → Bool → Bool) (e : Bool) : Prop :=
  (∀ x y z, op (op x y) z = op x (op y z)) ∧
  (∀ x, op e x = x ∧ op x e = x) ∧
  (∀ x, ∃ y, op x y = e ∧ op y x = e)

theorem residueSeparation :
    (∃ op e, GroupLawOn op e) ∧ ¬ GroupLawOn (fun x y => x && y) true := by
  constructor
  · refine ⟨(fun x y => x != y), false, ?_, ?_, ?_⟩
    · intro x y z
      cases x <;> cases y <;> cases z <;> rfl
    · intro x
      cases x <;> exact ⟨rfl, rfl⟩
    · intro x
      exact ⟨x, by cases x <;> exact ⟨rfl, rfl⟩⟩
  · intro h
    obtain ⟨y, hy, _⟩ := h.2.2 false
    cases y <;> contradiction

#print axioms residueSeparation
