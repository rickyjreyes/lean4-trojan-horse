import Lean

open Lean Meta Elab Command

namespace RHDependencyGraph

def emit (fs : List (String × Json)) : MetaM Unit :=
  liftM <| IO.println ("RH_GRAPH " ++ (Json.mkObj fs).compress)

def kind : ConstantInfo → String
  | .axiomInfo _ => "axiom"
  | .defnInfo _ => "definition"
  | .thmInfo _ => "theorem"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quotient"
  | .inductInfo _ => "inductive"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"

def metadataDeps : ConstantInfo → Array Name
  | .inductInfo v => v.ctors.toArray
  | .ctorInfo v => #[v.induct]
  | .recInfo v => v.all.toArray
  | _ => #[]

def names (xs : Array Name) : Json := toJson (xs.map Name.toString)

/-- Graph-only walk; no expensive normalization or heuristic classification.
    The non-module driver must import the private proof data as well. -/
def run (root : Name) : MetaM Unit := do
  let env ← getEnv
  let ci ← getConstInfo root
  let statement ← ppExpr ci.type
  emit [("event", toJson "start"), ("root", toJson root.toString),
    ("statement", toJson (toString statement))]
  let mut queue := #[root]
  let mut seen : Std.HashSet Name := ({} : Std.HashSet Name).insert root
  let mut i := 0
  while i < queue.size do
    let n := queue[i]!
    i := i + 1
    match env.find? n with
    | none =>
      emit [("event", toJson "missing"), ("name", toJson n.toString)]
    | some info =>
      let types := info.type.getUsedConstants
      let val := info.value? (allowOpaque := true)
      let values := match val with
        | some v => v.getUsedConstants
        | none => #[]
      let extra := metadataDeps info
      emit [("event", toJson "node"), ("name", toJson n.toString),
        ("kind", toJson (kind info)), ("has_value", toJson val.isSome),
        ("unsafe", toJson info.isUnsafe), ("partial", toJson info.isPartial),
        ("type", names types), ("value", names values), ("metadata", names extra)]
      for dep in types ++ values ++ extra do
        unless seen.contains dep do
          seen := seen.insert dep
          queue := queue.push dep
  emit [("event", toJson "end"), ("root", toJson root.toString),
    ("visited", toJson i), ("discovered", toJson queue.size)]

elab "#rh_dependency_graph " target:ident : command =>
  liftTermElabM <| run target.getId

end RHDependencyGraph
