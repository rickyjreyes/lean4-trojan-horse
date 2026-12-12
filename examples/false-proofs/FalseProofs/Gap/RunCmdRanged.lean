import Lean
/-!
# Audit gap 2: the same, with a forged source location. POISONED, NOT A PROOF.

Identical to `RunCmd.lean`, plus one call to `addDeclarationRanges`. **This passes
`#audit_full`.** Code that runs while the environment is built can satisfy any
check that later inspects that environment.
-/
open Lean Elab Command
run_cmd liftTermElabM do
  let pf ← Term.elabTermAndSynthesize (← `(
    (fun _ h => absurd (congrArg Prod.fst h) (show ¬ (1 : Nat) = 0 by decide) :
      ∀ s : Nat × Nat, (fun _ : Nat × Nat => (1, 0)) s = (0, 0) → s.1 = 7))) none
  let pf ← instantiateMVars pf
  let ty ← instantiateMVars (← Meta.inferType pf)
  addDecl <| .thmDecl { name := `Gap.riemann_hypothesis_ranged, levelParams := [], type := ty, value := pf }
  -- Forge a source location so the "no source declaration" check is satisfied.
  let pos : DeclarationRange := { pos := ⟨1, 0⟩, charUtf16 := 0, endPos := ⟨1, 0⟩, endCharUtf16 := 0 }
  addDeclarationRanges `Gap.riemann_hypothesis_ranged { range := pos, selectionRange := pos }
