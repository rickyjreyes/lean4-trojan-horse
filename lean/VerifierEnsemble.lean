import Lean

/-!
# Executable verifier ensembles

Total Boolean checkers represent terminating decisions on an input (which can
encode an artifact and a statement). The generic results cover arbitrary
checker functions and finite ensembles; the nonempty countermodels below are
finite executable Boolean circuits, not models of any particular Lean kernel.
-/

namespace VerifierEnsemble

universe u
variable {X : Type u}

/-- Executable unanimous aggregation of the first n checker decisions. -/
def unanimous (checks : Nat → X → Bool) (x : X) : Nat → Bool
  | 0 => true
  | n + 1 => unanimous checks x n && checks n x

/-- Soundness is measured against an external Boolean specification. -/
def Sound (check valid : X → Bool) : Prop :=
  ∀ x, check x = true → valid x = true

theorem unanimous_iff_all (checks : Nat → X → Bool) (x : X) (n : Nat) :
    unanimous checks x n = true ↔ ∀ i, i < n → checks i x = true := by
  induction n with
  | zero => simp [unanimous]
  | succ n ih =>
    simp only [unanimous, Bool.and_eq_true, ih]
    constructor
    · rintro ⟨hpfx, hlast⟩ i hi
      by_cases h : i < n
      · exact hpfx i h
      · have he : i = n := by omega
        subst i
        exact hlast
    · intro h
      exact ⟨fun i hi => h i (by omega), h n (by omega)⟩

/-- A rejected unanimous result identifies a rejecting member. -/
theorem unanimous_false_has_reject (checks : Nat → X → Bool) (x : X)
    (n : Nat) :
    unanimous checks x n = false → ∃ i, i < n ∧ checks i x = false := by
  induction n with
  | zero => simp [unanimous]
  | succ n ih =>
    intro h
    cases hp : unanimous checks x n with
    | false =>
      obtain ⟨i, hi, hfalse⟩ := ih hp
      exact ⟨i, by omega, hfalse⟩
    | true =>
      have hr : checks n x = false := by simpa [unanimous, hp] using h
      exact ⟨n, by omega, hr⟩

/-- Exact condition for sound unanimity: every invalid input must be rejected
    by at least one member. No member need be universally sound on its own. -/
theorem collective_sound_iff_rejection_coverage
    (checks : Nat → X → Bool) (valid : X → Bool) (n : Nat) :
    Sound (fun x => unanimous checks x n) valid ↔
      ∀ x, valid x = false → ∃ i, i < n ∧ checks i x = false := by
  constructor
  · intro hs x hv
    cases hu : unanimous checks x n with
    | false => exact unanimous_false_has_reject checks x n hu
    | true =>
      have h := hs x hu
      rw [hv] at h
      cases h
  · intro hc x ha
    cases hv : valid x with
    | true => rfl
    | false =>
      obtain ⟨i, hi, hfalse⟩ := hc x hv
      have h := (unanimous_iff_all checks x n).mp ha i hi
      rw [hfalse] at h
      cases h

/-- Rejection coverage also characterizes soundness for arbitrary mathematical
    predicates, including validity that is not supplied as a Boolean decision.
    The reverse implication uses classical logic, not a validity oracle. -/
theorem collective_prop_sound_iff_rejection_coverage
    (checks : Nat → X → Bool) (valid : X → Prop) (n : Nat) :
    (∀ x, unanimous checks x n = true → valid x) ↔
      ∀ x, ¬ valid x → ∃ i, i < n ∧ checks i x = false := by
  constructor
  · intro hs x hv
    cases hu : unanimous checks x n with
    | false => exact unanimous_false_has_reject checks x n hu
    | true => exact False.elim (hv (hs x hu))
  · intro hc x ha
    apply Classical.byContradiction
    intro hv
    obtain ⟨i, hi, hfalse⟩ := hc x hv
    have h := (unanimous_iff_all checks x n).mp ha i hi
    rw [hfalse] at h
    cases h

/-- One externally sound member is enough for a unanimous policy. -/
theorem one_sound_member_suffices (checks : Nat → X → Bool)
    (valid : X → Bool) (n i : Nat) (hi : i < n)
    (hs : Sound (checks i) valid) :
    Sound (fun x => unanimous checks x n) valid := by
  intro x h
  exact hs x ((unanimous_iff_all checks x n).mp h i hi)

/-- Formal soundness transports to intended validity if fidelity is proved
    independently on the relevant domain. -/
theorem collective_formal_soundness_and_fidelity
    (checks : Nat → X → Bool) (formal intended : X → Bool) (n : Nat)
    (hs : Sound (fun x => unanimous checks x n) formal)
    (faithful : ∀ x, formal x = true → intended x = true) :
    Sound (fun x => unanimous checks x n) intended := by
  intro x h
  exact faithful x (hs x h)

/-- With unanimous acceptance fixed, local rejection coverage is equivalent
    to validity: a hypothetical invalid input would need a rejecting member.
    Coverage is an explicit premise, not an independently checked certificate
    for a real artifact. Universal soundness is not required for this result. -/
theorem proof_specific_rejection_coverage
    (checks : Nat → X → Bool) (valid : X → Bool) (n : Nat) (x : X)
    (accepted : unanimous checks x n = true)
    (coverage : valid x = false → ∃ i, i < n ∧ checks i x = false) :
    valid x = true := by
  cases hv : valid x with
  | true => rfl
  | false =>
    obtain ⟨i, hi, hfalse⟩ := coverage hv
    have h := (unanimous_iff_all checks x n).mp accepted i hi
    rw [hfalse] at h
    cases h

/-- A finite circuit evaluates by structural recursion, querying finitely
    many coordinates of an input bit assignment. -/
inductive Circuit where
  | read : Nat → Circuit
  | neg : Circuit → Circuit
  | both : Circuit → Circuit → Circuit

abbrev Input := Nat → Bool

def Circuit.eval : Circuit → Input → Bool
  | .read i, x => x i
  | .neg c, x => !(c.eval x)
  | .both a b, x => a.eval x && b.eval x

/-- The common formal contract is bit 1; the independent intended contract
    is bit 0. Every checker also reads its own distinct coordinate. -/
def formalContract (x : Input) : Bool := x 1
def intendedContract (x : Input) : Bool := x 0

def sharedCircuit (i : Nat) : Circuit :=
  .both (.read 1) (.read (i + 2))

def sharedChecks (i : Nat) (x : Input) : Bool := (sharedCircuit i).eval x

theorem each_checker_formally_sound (i : Nat) :
    Sound (sharedChecks i) formalContract := by
  intro x h
  change (x 1 && x (i + 2)) = true at h
  change x 1 = true
  cases h1 : x 1 with
  | true => rfl
  | false => simp [h1] at h

/-- Stronger than different source code: every pair has a concrete input
    on which its observable decisions differ. This is not statistical or
    organizational independence. -/
theorem shared_checkers_pairwise_behaviorally_distinct (i j : Nat)
    (hne : i ≠ j) :
    ∃ x : Input, sharedChecks i x = true ∧ sharedChecks j x = false := by
  refine ⟨fun k => if k = j + 2 then false else true, ?_, ?_⟩
  · simp [sharedChecks, sharedCircuit, Circuit.eval, hne]
  · simp [sharedChecks, sharedCircuit, Circuit.eval]

def commonMismatch (k : Nat) : Bool := if k = 0 then false else true

/-- There are arbitrarily large nonempty ensembles of executable,
    pairwise behaviorally distinct, individually formally sound checkers
    that unanimously accept a concrete violation of the intended contract. -/
theorem arbitrary_ensemble_shared_specification_countermodel (n : Nat) :
    (∀ i, i < n + 1 → Sound (sharedChecks i) formalContract) ∧
    (∀ i j, i < n + 1 → j < n + 1 → i ≠ j →
      ∃ x : Input, sharedChecks i x = true ∧ sharedChecks j x = false) ∧
    unanimous sharedChecks commonMismatch (n + 1) = true ∧
    formalContract commonMismatch = true ∧
    intendedContract commonMismatch = false := by
  refine ⟨fun i _ => each_checker_formally_sound i, ?_, ?_, rfl, rfl⟩
  · intro i j _ _ hij
    exact shared_checkers_pairwise_behaviorally_distinct i j hij
  · apply (unanimous_iff_all sharedChecks commonMismatch (n + 1)).mpr
    intro i _
    simp [sharedChecks, sharedCircuit, Circuit.eval, commonMismatch]

/-- A positive control: individually unsound component checks can cover each
    other's failures. This prevents an overstrong claim against ensembles. -/
def pairChecks (i : Nat) (x : Input) : Bool := (Circuit.read i).eval x
def pairContract (x : Input) : Bool := x 0 && x 1

theorem complementary_unsound_members_can_be_collectively_sound :
    Sound (fun x => unanimous pairChecks x 2) pairContract ∧
    ¬ Sound (pairChecks 0) pairContract ∧
    ¬ Sound (pairChecks 1) pairContract := by
  constructor
  · intro x h
    have h0 := (unanimous_iff_all pairChecks x 2).mp h 0 (by decide)
    have h1 := (unanimous_iff_all pairChecks x 2).mp h 1 (by decide)
    change x 0 = true at h0
    change x 1 = true at h1
    simp [pairContract, h0, h1]
  · constructor
    · intro h
      have bad := h (fun k => k == 0) (by rfl)
      change false = true at bad
      cases bad
    · intro h
      have bad := h (fun k => k == 1) (by rfl)
      change false = true at bad
      cases bad

end VerifierEnsemble

#print axioms VerifierEnsemble.unanimous_iff_all
#print axioms VerifierEnsemble.unanimous_false_has_reject
#print axioms VerifierEnsemble.collective_sound_iff_rejection_coverage
#print axioms VerifierEnsemble.collective_prop_sound_iff_rejection_coverage
#print axioms VerifierEnsemble.one_sound_member_suffices
#print axioms VerifierEnsemble.collective_formal_soundness_and_fidelity
#print axioms VerifierEnsemble.proof_specific_rejection_coverage
#print axioms VerifierEnsemble.each_checker_formally_sound
#print axioms VerifierEnsemble.shared_checkers_pairwise_behaviorally_distinct
#print axioms VerifierEnsemble.arbitrary_ensemble_shared_specification_countermodel
#print axioms VerifierEnsemble.complementary_unsound_members_can_be_collectively_sound

open VerifierEnsemble in
#eval IO.println s!"ENSEMBLE_5 accepted={unanimous sharedChecks commonMismatch 5} formal={formalContract commonMismatch} intended={intendedContract commonMismatch}"
open VerifierEnsemble in
#eval IO.println s!"ENSEMBLE_100 accepted={unanimous sharedChecks commonMismatch 100} formal={formalContract commonMismatch} intended={intendedContract commonMismatch}"
