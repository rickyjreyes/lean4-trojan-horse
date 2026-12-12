import Development.AbelianVarietyTheory.Definitions.AutomorphicMembership.GeoTiedPGraft
/-! W2: trust-boundary inventory over every constant of every submission module loaded here
    (the 611 project modules of the GeoTiedPGraft closure; larger closures exceed
    vm.max_map_count, see tools/oscan), read from the compiled environment. -/
open Lean

def projectRoots : List Name := [`BuildAid, `CompanionTheory, `Development, `Formalism, `GroundTheory,
  `GroundTheoryFields, `Lemmata, `PositivityTheory, `ReciprocityTheory, `Supplements, `Statements, `Main]
def bad : List Name := [``sorryAx, ``Lean.ofReduceBool, ``Lean.ofReduceNat, ``Lean.trustCompiler]

#eval show CoreM Unit from do
  let env ← getEnv
  let mut mods : NameSet := {}
  let mut nConst := 0
  let mut axs : Array Name := #[]
  let mut unsafes : Array Name := #[]
  let mut partials : Array Name := #[]
  let mut implBy : Array Name := #[]
  let mut externs : Array Name := #[]
  let mut badUse : Array Name := #[]
  let mut noRangeThm : Array Name := #[]
  for (n, ci) in env.constants.map₁.toList do
    let some idx := env.getModuleIdxFor? n | continue
    let mod := env.header.moduleNames[idx.toNat]!
    unless projectRoots.contains mod.getRoot do continue
    mods := mods.insert mod
    nConst := nConst + 1
    if let .axiomInfo _ := ci then axs := axs.push n
    if ci.isUnsafe then unsafes := unsafes.push n
    if ci.isPartial then partials := partials.push n
    if (Compiler.implementedByAttr.getParam? env n).isSome then implBy := implBy.push n
    if isExtern env n then externs := externs.push n
    let used := ci.type.getUsedConstants ++ ((ci.value? (allowOpaque := true)).map (·.getUsedConstants) |>.getD #[])
    if used.any bad.contains then badUse := badUse.push n
    if ci.isThm && !n.isInternalDetail then
      if (← findDeclarationRanges? n).isNone then noRangeThm := noRangeThm.push n
  IO.println s!"project modules loaded: {mods.toList.length}; project constants: {nConst}"
  IO.println s!"axiom declarations: {axs.size} {axs.toList.take 10}"
  IO.println s!"unsafe constants: {unsafes.size} {unsafes.toList.take 10}"
  IO.println s!"partial constants: {partials.size} {partials.toList.take 10}"
  IO.println s!"implemented_by: {implBy.size} {implBy.toList.take 10}"
  IO.println s!"extern: {externs.size} {externs.toList.take 10}"
  IO.println s!"direct uses of sorryAx/ofReduceBool/ofReduceNat/trustCompiler: {badUse.size} {badUse.toList.take 10}"
  IO.println s!"theorems without a source declaration range: {noRangeThm.size}"
  IO.println s!"  sample: {noRangeThm.toList.take 8}"

-- Axiom sets of the audited constructions and the loaded statement-chain theorems.
