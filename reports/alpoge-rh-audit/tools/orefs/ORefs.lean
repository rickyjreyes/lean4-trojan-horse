/-
orefs <libDir> <target>... : every constant, in every .olean under <libDir>, whose
compiled type or value mentions one of the targets (one module mapped at a time).
Prints  target <TAB> referrer <TAB> kind <TAB> in-type|in-value <TAB> module
-/
import Lean
open Lean

partial def walkDir (d : System.FilePath) : IO (Array System.FilePath) := do
  let mut out := #[]
  for e in ← d.readDir do
    if ← e.path.isDir then out := out ++ (← walkDir e.path)
    else if e.path.extension == some "olean" then out := out.push e.path
  return out

unsafe def go (args : List String) : IO Unit := do
  let lib : System.FilePath := args[0]!
  let targets := (args.drop 1).map String.toName
  let files ← walkDir lib
  IO.eprintln s!"{files.size} oleans"
  for f in files do
    let (d, r) ← readModuleData f
    let rel := (f.toString.drop (lib.toString.length + 1)).toString
    let mut lines : Array String := #[]
    for c in d.constants do
      let ty := c.type.getUsedConstantsAsSet
      let va := match c.value? (allowOpaque := true) with | some v => v.getUsedConstantsAsSet | none => {}
      for t in targets do
        if ty.contains t || va.contains t then
          let kind := match c with
            | .defnInfo _ => "def" | .thmInfo _ => "thm" | .inductInfo _ => "ind" | .ctorInfo _ => "ctor"
            | .recInfo _ => "rec" | .opaqueInfo _ => "opaque" | .axiomInfo _ => "axiom" | .quotInfo _ => "quot"
          lines := lines.push s!"{t}\t{c.name}\t{kind}\t{if ty.contains t then "in-type" else "in-value"}\t{rel}"
    for l in lines do IO.println l
    r.free
@[implemented_by go] opaque go' : List String → IO Unit
def main (args : List String) : IO Unit := go' args
