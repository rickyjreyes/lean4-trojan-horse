import Lean
/-!
# Statement audit: axioms + definition cone against a module allowlist

`#audit thm` reports, for theorem `thm`:
1. its axioms, and whether they are within `propext`, `Classical.choice`, `Quot.sound`;
2. every constant in the transitive cone of its **statement** (type, then the
   bodies of definitions it reaches) whose defining module is not in the trusted
   allowlist (`Init`, `Std`, `Lean`; a real audit would pin Mathlib too).

Unlike `#cone` in `Cat3_DefinitionPoisoning`, this does not trust a definition just
because it was imported.
-/

open Lean Elab Command

namespace StatementAudit

def trustedRoots : List Name := [`Init, `Std, `Lean]

def isTrusted (env : Environment) (c : Name) : Bool :=
  match env.getModuleIdxFor? c with
  | none => false
  | some idx =>
    let mod := env.header.moduleNames[idx.toNat]!
    trustedRoots.contains mod.getRoot

/-- Untrusted constants reachable from `e`, following untrusted definitions,
    instances, inductive types and structure projections. -/
def untrustedCone (env : Environment) (e : Expr) : Array Name := Id.run do
  let mut todo := e.getUsedConstants.toList
  let mut seen : NameSet := {}
  let mut out : Array Name := #[]
  while !todo.isEmpty do
    let c := todo.head!
    todo := todo.tail!
    if seen.contains c || isTrusted env c then continue
    seen := seen.insert c
    out := out.push c
    if let some d := env.find? c then
      let mut next := d.type.getUsedConstants.toList
      if let some v := d.value? (allowOpaque := true) then next := next ++ v.getUsedConstants.toList
      if let .inductInfo iv := d then next := next ++ iv.ctors
      todo := next ++ todo
  return out

elab "#audit " id:ident : command => do
  let env ← getEnv
  let n ← liftCoreM <| realizeGlobalConstNoOverload id
  let some ci := env.find? n | throwError "unknown constant {n}"
  let axs ← liftCoreM <| collectAxioms n
  let std := #[``propext, ``Classical.choice, ``Quot.sound]
  let badAx := axs.filter (!std.contains ·)
  let cone := untrustedCone env ci.type
  let axMsg := if badAx.isEmpty then m!"axioms OK {axs}" else m!"NON-STANDARD AXIOMS {badAx}"
  if cone.isEmpty && badAx.isEmpty then
    logInfo m!"AUDIT PASS {n}: {axMsg}; statement cone fully trusted"
  else
    logWarning m!"AUDIT FAIL {n}: {axMsg}; statement uses {cone.size} untrusted constants {cone}"

end StatementAudit
