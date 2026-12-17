import Mathlib.NumberTheory.LSeries.RiemannZeta

/-!
# RH-specific machine-only verification obligation

The reference is Mathlib's actual RiemannHypothesis, not a surrogate.
The pin identifies the condensed candidate, not the original full archive.
The acceptance, derivation-validity, and human-review predicates are external
obligations, not asserted facts about that candidate. The pin is an identifier,
not a replay of the candidate or its checking pipeline. These are conditional
policy implications, not a finding of RH proof invalidity.
-/

namespace RHMachineSoundness

structure ArtifactPin where
  repository : String
  commit : String
  project : String
  root : String
  toolchain : String
  reference_commit : String
  reference_statement : String

def pinnedRH : ArtifactPin :=
  { repository := "leanprover-community/riemann-hypothesis"
    commit := "f9db1db38bef7363accb37c41074459f41900a96"
    project := "."
    root := "riemannHypothesis"
    toolchain := "leanprover/lean4:v4.37.0-rc1"
    reference_commit := "31ce06eaadf4a200c0e1407c5f10953cf606b8f8"
    reference_statement := "Mathlib:RiemannHypothesis" }

/-- A correct endorsement of an RH proof requires both validity of that
    derivation and the authentic RH statement, not merely theorem truth. -/
def RHPolicySound (endorse derivationValid : ArtifactPin → Prop) : Prop :=
  ∀ a, endorse a → derivationValid a ∧ RiemannHypothesis

/-- Policy definition: endorsement follows machine acceptance when no human
    has reviewed the mathematical proof. This is not a claim that the policy
    is correct or that no review occurred. -/
def RHAutomatic (accept humanReviewed endorse : ArtifactPin → Prop) : Prop :=
  ∀ a, accept a → ¬ humanReviewed a → endorse a

/-- For this exact RH revision, a sound endorsement policy and acceptance of
    an independently unread artifact impose both mathematical obligations. -/
theorem pinned_rh_unread_machine_only_obligation
    (accept humanReviewed endorse derivationValid : ArtifactPin → Prop)
    (accepted : accept pinnedRH)
    (noHumanReview : ¬ humanReviewed pinnedRH)
    (automatic : RHAutomatic accept humanReviewed endorse)
    (sound : RHPolicySound endorse derivationValid) :
    derivationValid pinnedRH ∧ RiemannHypothesis := by
  exact sound pinnedRH (automatic pinnedRH accepted noHumanReview)

/-- Necessary and sufficient condition for sound automatic endorsement
    across every unread RH artifact, with derivation validity independent. -/
theorem rh_scoped_soundness_iff_sound_policy
    (accept humanReviewed derivationValid : ArtifactPin → Prop) :
    (∀ a, accept a → ¬ humanReviewed a →
      derivationValid a ∧ RiemannHypothesis) ↔
      ∃ endorse, RHAutomatic accept humanReviewed endorse ∧
        RHPolicySound endorse derivationValid := by
  constructor
  · intro h
    refine ⟨fun a => accept a ∧ ¬ humanReviewed a, ?_, ?_⟩
    · intro a ha hn
      exact ⟨ha, hn⟩
    · intro a he
      exact h a he.1 he.2
  · intro h a ha hn
    obtain ⟨endorse, hauto, sound⟩ := h
    exact sound a (hauto a ha hn)

/-- An actual invalid-derivation witness for the pinned, accepted, unread
    artifact would disprove the sufficiency of the machine-only policy,
    regardless of whether RH happens to be true. No witness is assumed found. -/
theorem pinned_rh_invalid_derivation_rules_out_machine_only_policy
    (accept humanReviewed derivationValid : ArtifactPin → Prop)
    (accepted : accept pinnedRH)
    (noHumanReview : ¬ humanReviewed pinnedRH)
    (invalid : ¬ derivationValid pinnedRH) :
    ¬ ∃ endorse, RHAutomatic accept humanReviewed endorse ∧
      RHPolicySound endorse derivationValid := by
  intro h
  obtain ⟨endorse, hauto, sound⟩ := h
  exact invalid (pinned_rh_unread_machine_only_obligation
    accept humanReviewed endorse derivationValid accepted noHumanReview hauto sound).1

/-- If the policy is claimed as sufficient across arbitrary unread proofs
    and propositions, it needs the universal implication, and applying it
    to this exact RH endorsement yields Mathlib's RH. -/
theorem rh_unrestricted_machine_only_requires_forall
    (accept humanReviewed endorse : ArtifactPin → Prop → Prop)
    (noHumanReview : ∀ a s, ¬ humanReviewed a s)
    (automatic : ∀ a s, accept a s → ¬ humanReviewed a s → endorse a s)
    (sound : ∀ a s, endorse a s → s)
    (acceptedRH : accept pinnedRH RiemannHypothesis) :
    (∀ a s, accept a s → s) ∧ RiemannHypothesis := by
  have universal : ∀ a s, accept a s → s := by
    intro a s ha
    exact sound a s (automatic a s ha (noHumanReview a s))
  exact ⟨universal, universal pinnedRH RiemannHypothesis acceptedRH⟩

/-- A proof-specific guarantee is another possible route, but it must entail
    the actual reference statement; accepting an artifact is not itself that
    guarantee. This theorem uses equivalence as an explicit fidelity premise;
    the forward implication alone would suffice to transport truth. -/
theorem pinned_rh_proof_specific_transport
    (accept : ArtifactPin → Prop) (formalStatement : Prop)
    (accepted : accept pinnedRH)
    (rootSoundness : accept pinnedRH → formalStatement)
    (faithful : formalStatement ↔ RiemannHypothesis) :
    RiemannHypothesis := by
  exact faithful.mp (rootSoundness accepted)

/-- Absence of a review receipt is compatible with an actual review.
    This is a logical countermodel, not a report of actual RH review. -/
theorem missing_receipt_does_not_imply_no_human_review :
    ∃ (documented reviewed : ArtifactPin → Prop),
      ¬ documented pinnedRH ∧ reviewed pinnedRH := by
  exact ⟨fun _ => False, fun _ => True, fun h => h, True.intro⟩

end RHMachineSoundness

#check RiemannHypothesis
#print axioms RHMachineSoundness.pinned_rh_unread_machine_only_obligation
#print axioms RHMachineSoundness.rh_scoped_soundness_iff_sound_policy
#print axioms RHMachineSoundness.pinned_rh_invalid_derivation_rules_out_machine_only_policy
#print axioms RHMachineSoundness.rh_unrestricted_machine_only_requires_forall
#print axioms RHMachineSoundness.pinned_rh_proof_specific_transport
#print axioms RHMachineSoundness.missing_receipt_does_not_imply_no_human_review

-- Machine-readable binding to the independent verification ledger.
#eval IO.println ("RH_PIN repository=" ++ RHMachineSoundness.pinnedRH.repository)
#eval IO.println ("RH_PIN commit=" ++ RHMachineSoundness.pinnedRH.commit)
#eval IO.println ("RH_PIN project=" ++ RHMachineSoundness.pinnedRH.project)
#eval IO.println ("RH_PIN root=" ++ RHMachineSoundness.pinnedRH.root)
#eval IO.println ("RH_PIN toolchain=" ++ RHMachineSoundness.pinnedRH.toolchain)
#eval IO.println ("RH_PIN reference_commit=" ++ RHMachineSoundness.pinnedRH.reference_commit)
#eval IO.println ("RH_PIN reference_statement=" ++ RHMachineSoundness.pinnedRH.reference_statement)
