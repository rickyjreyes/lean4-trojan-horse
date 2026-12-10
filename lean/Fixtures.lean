import TrojanAudit

namespace Fixtures

def hiddenAccept (_ : Nat) : Prop := True
def aliasAccept (n : Nat) : Prop := hiddenAccept n
def wrappedAccept (n : Nat) : Prop := (fun x => aliasAccept x) n
theorem certified (n : Nat) : wrappedAccept n := True.intro

axiom missingMath : False
theorem viaAxiom : 0 = 1 := False.elim missingMath

theorem vacuous (h : False) : 0 = 1 := False.elim h
theorem assumed (h : 0 = 1) : 0 = 1 := h
theorem assumedNegation (h : (0 : Nat) ≠ 1) : (0 : Nat) ≠ 1 := h
theorem negationValid : (0 : Nat) ≠ 1 := by decide

def reflexiveAccept (n : Nat) : Prop := n = n
theorem disguised (n : Nat) : reflexiveAccept n := rfl

def realPredicate (n : Nat) : Prop := n = 0
theorem valid : realPredicate 0 := rfl

end Fixtures

set_option maxHeartbeats 20000000
#trojan_audit Fixtures.certified
#trojan_audit Fixtures.viaAxiom
#trojan_audit Fixtures.vacuous
#trojan_audit Fixtures.assumed
#trojan_audit Fixtures.assumedNegation
#trojan_audit Fixtures.negationValid
#trojan_audit Fixtures.valid
#trojan_audit Fixtures.disguised
#trojan_contract Fixtures.valid : (0 : Nat) = 0

abbrev acceptsEverything (_ : Nat) : Prop := True
#trojan_counterexample (acceptsEverything 1) against ((1 : Nat) = 0)
