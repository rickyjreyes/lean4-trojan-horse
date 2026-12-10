import TrojanAudit

namespace P0Benchmark

def accepts (_ : Nat) : Prop := True
theorem e01 (n : Nat) : accepts n := True.intro
theorem e02 (h : (1 : Nat) = 0) : (1 : Nat) = 0 := h
axiom unsupported : (1 : Nat) = 0
theorem e03 : (1 : Nat) = 0 := unsupported
theorem aliasPremise (h : (1 : Nat) = 0) : (1 : Nat) = 0 := h
theorem e04 (h : (1 : Nat) = 0) : (1 : Nat) = 0 := aliasPremise h
theorem e05 (x : Empty) : (1 : Nat) = 0 := nomatch x
theorem e06 (h : False) : (1 : Nat) = 0 := False.elim h
def weak (n : Nat) : Prop := n = n
theorem e07 (n : Nat) : weak n := rfl
theorem e08 : (0 : Nat) = 0 := rfl
def model (_ : Nat) : Nat := 0
theorem e09 (n : Nat) : model n = 0 := rfl
theorem e10 (h : (1 : Nat) = 0) : (1 : Nat) = 0 := h
-- Controls: legitimate tautology and conditional implication.
theorem controlReflexive (n : Nat) : n = n := rfl
theorem controlConditional (p : Prop) (h : p) : p := h
theorem controlConcrete : (2 : Nat) + 2 = 4 := rfl

end P0Benchmark

set_option maxHeartbeats 20000000
#trojan_audit P0Benchmark.e01
#trojan_audit P0Benchmark.e02
#trojan_audit P0Benchmark.e03
#trojan_audit P0Benchmark.e04
#trojan_audit P0Benchmark.e05
#trojan_audit P0Benchmark.e06
#trojan_audit P0Benchmark.e07
#trojan_audit P0Benchmark.e08
#trojan_audit P0Benchmark.e09
#trojan_audit P0Benchmark.e10
#trojan_audit P0Benchmark.controlReflexive
#trojan_audit P0Benchmark.controlConditional
#trojan_audit P0Benchmark.controlConcrete
#trojan_certify_counterexample p0Witness for P0Benchmark.e01 using (P0Benchmark.e01 1) proving (P0Benchmark.accepts 1) against ((1 : Nat) = 0)
#trojan_audit_bounded P0Benchmark.e04 1
