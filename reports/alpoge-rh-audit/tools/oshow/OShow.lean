import Lean
open Lean
/-- oshow <module> <const>... : print kind, type and value of constants as stored in the
module's compiled .olean (raw `Expr` printer; no environment needed). -/
unsafe def go (args : List String) : IO Unit := do
  initSearchPath (← findSysroot)
  let f ← findOLean args[0]!.toName
  let (d, _r) ← readModuleData f
  IO.println s!"module {args[0]!}  file {f}  constants {d.constants.size}"
  for n in args.drop 1 do
    match d.constants.find? (·.name.toString == n) with
    | none => IO.println s!"\n== {n}: NOT IN MODULE"
    | some c =>
      let kind := match c with
        | .axiomInfo _ => "axiom" | .defnInfo _ => "def" | .thmInfo _ => "theorem"
        | .opaqueInfo _ => "opaque" | .quotInfo _ => "quot" | .inductInfo _ => "inductive"
        | .ctorInfo _ => "ctor" | .recInfo _ => "rec"
      IO.println s!"\n== {n} [{kind}] unsafe={c.isUnsafe}\n-- type:\n{c.type.dbgToString}"
      if let some v := c.value? (allowOpaque := true) then
        let s := v.dbgToString
        IO.println s!"-- value ({s.length} chars):\n{if s.length > 3000 then (s.take 3000).toString ++ " …" else s}"
@[implemented_by go] opaque go' : List String → IO Unit
def main (args : List String) : IO Unit := go' args
