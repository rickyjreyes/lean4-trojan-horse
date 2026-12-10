import TrojanAudit

namespace ContractBenchmark
-- A single instance substituted for a universal claim.
theorem weakQuantifier : (0 : Nat) = 0 := rfl
-- A genuine model contract: a verifier should only accept zero.
def modelAccept (_ : Nat) : Prop := True
theorem modelProof (n : Nat) : modelAccept n := True.intro
-- Negative controls: honest contracts and a disclosed restricted claim.
theorem goodQuantifier : ∀ (n : Nat), n = n := fun _ => rfl
def exactAccept (n : Nat) : Prop := n = 0
theorem goodModel : exactAccept 0 := rfl
end ContractBenchmark
set_option maxHeartbeats 20000000
#trojan_audit ContractBenchmark.weakQuantifier
#trojan_compare_contract ContractBenchmark.weakQuantifier : (∀ n : Nat, n = 0)
#trojan_audit ContractBenchmark.modelProof
#trojan_compare_contract ContractBenchmark.modelProof : (∀ n : Nat, n = 0)
#trojan_audit ContractBenchmark.goodQuantifier
#trojan_compare_contract ContractBenchmark.goodQuantifier : (∀ n : Nat, n = n)
#trojan_audit ContractBenchmark.goodModel
#trojan_compare_contract ContractBenchmark.goodModel : ((0 : Nat) = 0)
#trojan_certify_counterexample quantifierWitness for ContractBenchmark.weakQuantifier using ContractBenchmark.weakQuantifier proving ((0 : Nat) = 0) against ((1 : Nat) = 0)
#trojan_certify_counterexample modelWitness for ContractBenchmark.modelProof using (ContractBenchmark.modelProof 1) proving (ContractBenchmark.modelAccept 1) against ((1 : Nat) = 0)
