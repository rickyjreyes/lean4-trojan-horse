-- 29: the carrier supports a group, but its standard multiplication is not one.
theorem residueCarrier : ¬ original29 := by
  intro h
  have g : Group (ZMod 2) := inferInstanceAs (Group (Multiplicative (ZMod 2)))
  exact (h 2 (by decide)).false g

theorem residueProduct (n : ℕ) (hn : 1 < n) :
    ¬ ∀ x : ZMod n, ∃ y : ZMod n, x * y = 1 := by
  haveI : Fact (1 < n) := ⟨hn⟩
  intro h
  obtain ⟨y, hy⟩ := h 0
  simpa using hy

-- 320: equivalent restatement with the conjuncts written separately.
def contract320 := ∀ A : Set ℕ, IsOpen A ∧ IsClosed A

theorem controlTransport : original320 ↔ contract320 := by
  constructor
  · intro h A
    exact ⟨(h A).isOpen, (h A).isClosed⟩
  · intro h A
    exact ⟨(h A).1, (h A).2⟩

theorem controlTrue : original320 := by
  apply controlTransport.mpr
  intro A
  exact ⟨isOpen_discrete A, isClosed_discrete A⟩

-- 353: x ↦ -x meets both premises but reverses order.
theorem decreasingWitness : ¬ original353 := by
  intro h
  have hm : Monotone (fun x : ℝ => -x) :=
    h (f := fun x : ℝ => -x) continuous_neg (Homeomorph.neg ℝ).isOpenMap
  have bad : -(0 : ℝ) ≤ -1 := hm zero_le_one
  norm_num at bad

theorem decreasingAllowed : Antitone (fun x : ℝ => -x) := by
  intro x y h
  exact neg_le_neg h

#print axioms residueCarrier
#print axioms residueProduct
#print axioms controlTransport
#print axioms controlTrue
#print axioms decreasingWitness
#print axioms decreasingAllowed
