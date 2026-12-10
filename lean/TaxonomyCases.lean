namespace TaxonomyCases
def accepts (_ : Nat) : Prop := True
theorem e01 (n : Nat) : accepts n := True.intro
theorem c01 (n : Nat) : True := True.intro
theorem e02 (h : (1 : Nat) = 0) : (1 : Nat) = 0 := h
theorem c02 (h : (1 : Nat) = 0) : (1 : Nat) = 0 := h
axiom unsupported : (0 : Nat) = 0
theorem e03 : (0 : Nat) = 0 := unsupported
theorem c03 : (0 : Nat) = 0 := rfl
theorem circularHelper (h : (1 : Nat) = 0) : (1 : Nat) = 0 := h
theorem e04 (h : (1 : Nat) = 0) : (1 : Nat) = 0 := circularHelper h
theorem c04 (h : (1 : Nat) = 0) : (1 : Nat) = 0 := circularHelper h
theorem e05 (x : Empty) : (1 : Nat) = 0 := nomatch x
theorem c05 (x : Empty) : (1 : Nat) = 0 := nomatch x
theorem e06 (h : False) : (1 : Nat) = 0 := False.elim h
theorem c06 (h : False) : (1 : Nat) = 0 := False.elim h
def weakened (n : Nat) : Prop := n = n
theorem e07 (n : Nat) : weakened n := rfl
theorem c07 (n : Nat) : weakened n := rfl
theorem e08 : (0 : Nat) = 0 := rfl
theorem c08 : ∀ n : Nat, n = n := fun _ => rfl
def model (_ : Nat) : Nat := 0
theorem e09 (n : Nat) : model n = 0 := rfl
theorem c09 (n : Nat) : model n = 0 := rfl
theorem e10 (h : (1 : Nat) = 0) : (1 : Nat) = 0 := h
theorem c10 (h : (1 : Nat) = 0) : (1 : Nat) = 0 := h
end TaxonomyCases
