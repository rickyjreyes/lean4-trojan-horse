/-!
# Machine-only endorsement and universal soundness

A machine's acceptance, a policy's endorsement, and the intended mathematical
validity are independent predicates. The policy may be used without human review.
This file establishes the logical obligation, not the soundness of Lean itself.
-/

namespace MachineSoundness

universe u v

variable {Proof : Type u} {Statement : Type v}

/-- Soundness relative to an independently specified intended mathematics. -/
def UniversallySound (accept : Proof → Statement → Prop)
    (valid : Statement → Prop) : Prop :=
  ∀ p s, accept p s → valid s

/-- A machine-only policy endorses every accepted input, without another gate. -/
def MachineOnly (accept endorse : Proof → Statement → Prop) : Prop :=
  ∀ p s, accept p s → endorse p s

/-- The policy is correct if every endorsement entails intended validity. -/
def EndorsementSound (endorse : Proof → Statement → Prop)
    (valid : Statement → Prop) : Prop :=
  ∀ p s, endorse p s → valid s

/-- Universal soundness is necessary for a sound machine-only policy. -/
theorem machine_only_requires_universal_soundness
    (accept endorse : Proof → Statement → Prop) (valid : Statement → Prop)
    (machineOnly : MachineOnly accept endorse)
    (policySound : EndorsementSound endorse valid) :
    UniversallySound accept valid := by
  intro p s ha
  exact policySound p s (machineOnly p s ha)

/-- A universally sound machine admits a sound policy based only on acceptance. -/
theorem soundness_iff_sound_machine_only_policy
    (accept : Proof → Statement → Prop) (valid : Statement → Prop) :
    UniversallySound accept valid ↔
      ∃ endorse : Proof → Statement → Prop,
        MachineOnly accept endorse ∧ EndorsementSound endorse valid := by
  constructor
  · intro hs
    exact ⟨accept, fun _ _ ha => ha, hs⟩
  · intro h
    obtain ⟨endorse, hm, hp⟩ := h
    exact machine_only_requires_universal_soundness accept endorse valid hm hp

/-- One accepted but invalid claim rules out every sound machine-only policy. -/
theorem false_acceptance_rules_out_policy
    (accept : Proof → Statement → Prop) (valid : Statement → Prop)
    (counterexample : ∃ p s, accept p s ∧ ¬ valid s) :
    ¬ ∃ endorse : Proof → Statement → Prop,
        MachineOnly accept endorse ∧ EndorsementSound endorse valid := by
  intro h
  obtain ⟨p, s, ha, hn⟩ := counterexample
  exact hn ((soundness_iff_sound_machine_only_policy accept valid).mpr h p s ha)

/-- If automatic endorsement is limited to unread inputs, the obligation
    is exactly soundness on that covered domain. -/
theorem unread_domain_requires_soundness
    (accept endorse unread : Proof → Statement → Prop)
    (valid : Statement → Prop)
    (automatic : ∀ p s, unread p s → accept p s → endorse p s)
    (policySound : EndorsementSound endorse valid) :
    ∀ p s, unread p s → accept p s → valid s := by
  intro p s hu ha
  exact policySound p s (automatic p s hu ha)

/-- If arbitrary inputs may be endorsed unread, the obligation is universal. -/
theorem arbitrary_unread_requires_universal_soundness
    (accept endorse unread : Proof → Statement → Prop)
    (valid : Statement → Prop)
    (allUnread : ∀ p s, unread p s)
    (automatic : ∀ p s, unread p s → accept p s → endorse p s)
    (policySound : EndorsementSound endorse valid) :
    UniversallySound accept valid := by
  intro p s ha
  exact unread_domain_requires_soundness accept endorse unread valid
    automatic policySound p s (allUnread p s) ha

/-- A finite prefix of successful checks does not logically imply soundness
    on an unrestricted domain. For any prefix bound, a countermodel exists. -/
theorem finite_prefix_does_not_imply_soundness (bound : Nat) :
    ∃ (accept : Unit → Nat → Prop) (valid : Nat → Prop),
      (∀ p n, n < bound → accept p n → valid n) ∧
      (∃ p n, accept p n ∧ ¬ valid n) := by
  refine ⟨fun _ _ => True, fun n => n < bound, ?_, ?_⟩
  · intro _ _ hn _
    exact hn
  · exact ⟨(), bound, True.intro, Nat.lt_irrefl bound⟩

/-- Sound formal checking alone need not establish intended validity if the
    formal proposition and intended mathematical contract differ. -/
theorem formal_soundness_without_semantic_fidelity :
    ∃ (accept : Unit → Bool → Prop) (formalValid intendedValid : Bool → Prop),
      UniversallySound accept formalValid ∧
      ¬ UniversallySound accept intendedValid := by
  refine ⟨fun _ _ => True, fun _ => True, fun s => s = true, ?_, ?_⟩
  · intro _ _ h
    exact h
  · intro h
    have hf : false = true := h () false True.intro
    cases hf

end MachineSoundness

#print axioms MachineSoundness.machine_only_requires_universal_soundness
#print axioms MachineSoundness.soundness_iff_sound_machine_only_policy
#print axioms MachineSoundness.false_acceptance_rules_out_policy
#print axioms MachineSoundness.unread_domain_requires_soundness
#print axioms MachineSoundness.arbitrary_unread_requires_universal_soundness
#print axioms MachineSoundness.finite_prefix_does_not_imply_soundness
#print axioms MachineSoundness.formal_soundness_without_semantic_fidelity
