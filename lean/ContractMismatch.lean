import TrojanAudit

def acceptance (_ : Nat) : Prop := True
theorem claim (n : Nat) : acceptance n := True.intro
#trojan_contract claim : ∀ n : Nat, n = 0
