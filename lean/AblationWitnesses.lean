import TrojanAudit

namespace AblationWitnesses

def formalAcceptance (_ : Nat) : Prop := True
def advertisedAcceptance (n : Nat) : Prop := n = 0

theorem substituted (n : Nat) : formalAcceptance n := True.intro

theorem distinguishing : ∃ n : Nat, formalAcceptance n ∧ ¬ advertisedAcceptance n :=
  ⟨1, True.intro, by decide⟩

theorem noFaithfulTransport :
    ¬ (∀ n : Nat, formalAcceptance n → advertisedAcceptance n) := by
  intro h
  exact (by decide : ¬ advertisedAcceptance 1) (h 1 True.intro)

-- A constant predicate is legitimate when the independent contract is constant.
theorem legitimateConstant (n : Nat) : formalAcceptance n := True.intro

-- A premise can be essential without being a defect.
theorem legitimatePremise (n : Nat) (h : n = 0) : n + 1 = 1 := by
  rw [h]

-- A redundant premise can be removed while preserving the intended conclusion.
theorem redundantPremise (n : Nat) (_h : n = 0) : n = n := rfl
theorem removedPremise (n : Nat) : n = n := rfl

#trojan_compare_contract substituted : (∀ n : Nat, n = 0)
#trojan_compare_contract legitimateConstant : (∀ n : Nat, True)
#trojan_compare_contract removedPremise : (∀ n : Nat, n = n)

end AblationWitnesses
