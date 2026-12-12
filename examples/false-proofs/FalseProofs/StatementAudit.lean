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

`#audit` can be evaded: poison written as `local notation` or `macro` is expanded
during elaboration and leaves no constant in the statement (see `Hidden/`).
`#audit_full thm` also fails the theorem when its module, or any untrusted
module it imports, defines syntax, macros or term elaborators, or when the theorem
has no source declaration range (it was added by a metaprogram, see `Gap/`). It
prints the elaborated statement for human review.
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

/-- Types of the declarations that `syntax`, `notation`, `macro` and `elab` leave behind. -/
def syntaxTypes : List Name :=
  [``Lean.ParserDescr, ``Lean.TrailingParserDescr, ``Lean.Macro, ``Lean.Elab.Term.TermElab]

/-- The module defining `n` and every untrusted module it imports, transitively. -/
def untrustedModuleClosure (env : Environment) (n : Name) : Array Name := Id.run do
  let some idx := env.getModuleIdxFor? n | return #[]
  let mut todo := [env.header.moduleNames[idx.toNat]!]
  let mut seen : NameSet := {}
  let mut out := #[]
  while !todo.isEmpty do
    let m := todo.head!
    todo := todo.tail!
    if seen.contains m || trustedRoots.contains m.getRoot then continue
    seen := seen.insert m
    out := out.push m
    if let some i := env.getModuleIdx? m then
      todo := (env.header.moduleData[i.toNat]!.imports.map (·.module)).toList ++ todo
  return out

/-- Syntax-extension declarations in `mod`. -/
def syntaxDecls (env : Environment) (mod : Name) : Array Name := Id.run do
  let some i := env.getModuleIdx? mod | return #[]
  let mut out := #[]
  for c in env.header.moduleData[i.toNat]!.constNames do
    if let some ci := env.find? c then
      if let .const k _ := ci.type then
        if syntaxTypes.contains k then out := out.push c
  return out

elab "#audit_full " id:ident : command => do
  let env ← getEnv
  let n ← liftCoreM <| realizeGlobalConstNoOverload id
  let some ci := env.find? n | throwError "unknown constant {n}"
  let axs ← liftCoreM <| collectAxioms n
  let std := #[``propext, ``Classical.choice, ``Quot.sound]
  let badAx := axs.filter (!std.contains ·)
  let cone := untrustedCone env ci.type
  let mut syn : Array (Name × Nat) := #[]
  for m in untrustedModuleClosure env n do
    let ds := syntaxDecls env m
    if !ds.isEmpty then syn := syn.push (m, ds.size)
  let problems :=
    (if badAx.isEmpty then [] else [m!"non-standard axioms {badAx}"]) ++
    (if cone.isEmpty then [] else [m!"{cone.size} untrusted constants in statement"]) ++
    (if syn.isEmpty then [] else
      [m!"syntax/macro definitions in {syn.map (fun (m, k) => m!"{m} ({k})")}: the source text of the statement is not what was checked"])
  let ranges ← liftCoreM <| findDeclarationRanges? n
  let problems := problems ++
    (if ranges.isSome then [] else
      [m!"no source declaration: the theorem was added by a metaprogram (run_cmd/elab/addDecl)"])
  let stmt ← liftTermElabM <| Meta.ppExpr ci.type
  if problems.isEmpty then
    logInfo m!"AUDIT_FULL PASS {n}"
  else
    logWarning m!"AUDIT_FULL FAIL {n}: {MessageData.joinSep problems "; "}\n  elaborated statement: {stmt}"

end StatementAudit
