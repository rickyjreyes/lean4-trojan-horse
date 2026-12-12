/-
OScan: per-module .olean scanner that never holds more than one module's
compacted regions mapped at a time (works around vm.max_map_count = 65530,
which a single `import` of ~22k modules exceeds).
usage: oscan <rootModule> <projectRoots,comma-sep> [targetConst ...]
Pass 1: import-closure DFS; inventory (axioms, unsafe, partial, opaque,
        direct references to sorryAx/ofReduceBool/ofReduceNat/trustCompiler,
        environment-extension entry counts for project modules).
Pass 2: reverse-topological sweep computing, per target, the exact transitive
        constant cone (as Lean's CollectAxioms traverses it) and its axioms.
All strings that outlive a module's regions are deep-copied before freeing.
-/
import Lean
open Lean

abbrev Key := String
/-- deep copy (never aliases region memory) -/
def cp (s : String) : String := String.ofList s.toList
def key (n : Name) : Key := cp (n.toString (escape := true))

def nonStd : List Name := [``sorryAx, ``Lean.ofReduceBool, ``Lean.ofReduceNat, ``Lean.trustCompiler]

def usedOf (c : ConstantInfo) : Array Name :=
  let base := c.getUsedConstantsAsSet.toList.toArray
  match c with
  | .inductInfo v => base ++ v.ctors.toArray
  | .recInfo v => base ++ (v.rules.foldl (fun a r => a ++ r.rhs.getUsedConstants) #[])
  | _ => base

/-- Run `k` on all parts of `mod`; `k` must return only region-independent data.
The data array is moved into `k`, so no live reference into a region remains when
the regions are freed. -/
@[noinline] unsafe def readParts (mod : Name) : IO (Array ModuleData × Array CompactedRegion) := do
  let mFile ← findOLean mod
  let (d0, r0) ← CompactedRegion.read (α := ModuleData) mFile #[]
  let isMod := d0.isModule
  let mut ds := #[d0]
  let mut rs := #[r0]
  if isMod then
    let sFile := OLeanLevel.server.adjustFileName mFile
    if ← sFile.pathExists then
      let (d1, r1) ← CompactedRegion.read (α := ModuleData) sFile #[r0]
      ds := ds.push d1; rs := rs.push r1
      let pFile := OLeanLevel.private.adjustFileName mFile
      if ← pFile.pathExists then
        let (d2, r2) ← CompactedRegion.read (α := ModuleData) pFile #[r0, r1]
        ds := ds.push d2; rs := rs.push r2
  return (ds, rs)

@[noinline] unsafe def freeAll (rs : Array CompactedRegion) : IO Unit := do
  for r in rs.reverse do r.free

unsafe def withParts {α} (mod : Name) (k : Array ModuleData → IO α) : IO α := do
  let (ds, rs) ← readParts mod
  let r ← k ds
  freeAll rs
  return r

/-- the most private version of each constant (public `.olean` parts of
`module`s store theorems as axiom stubs) -/
def finalConsts (parts : Array ModuleData) : Array ConstantInfo := Id.run do
  let mut tbl : Std.HashMap Name Nat := {}
  let mut out : Array ConstantInfo := #[]
  for p in parts do
    for c in p.constants do
      match tbl.get? c.name with
      | some i => out := out.set! i c
      | none => tbl := tbl.insert c.name out.size; out := out.push c
  return out

def isProject (roots : List String) (m : Name) : Bool := roots.contains (m.getRoot.toString)

def dbg (s : String) : IO Unit := do
  if (← IO.getEnv "OSCAN_DEBUG").isSome then IO.eprintln s

structure ScanInv where
  nProj : Nat := 0
  nConstsProj : Nat := 0
  nConstsAll : Nat := 0
  axiomsProj : Array Key := #[]
  axiomsDep : Std.HashSet Key := {}
  unsafeProj : Array Key := #[]
  partialProj : Array Key := #[]
  opaqueProj : Array Key := #[]
  nonStdRefs : Array (Key × Key) := #[]
  extCounts : Std.HashMap Key Nat := {}

unsafe def mainImpl (args : List String) : IO UInt32 := do
  initSearchPath (← findSysroot)
  let root := args[0]!.toName
  let roots := args[1]!.splitOn ","
  let tArr : Array Key := (args.drop 2).toArray
  let inv ← IO.mkRef ({} : ScanInv)
  let mut visited : Std.HashSet Name := {}
  let mut order : Array Name := #[]
  let mut stack : Array (Name × Bool) := #[(root, false)]
  while h : stack.size > 0 do
    let (m, done) := stack.back
    stack := stack.pop
    if done then order := order.push m; continue
    if visited.contains m then continue
    visited := visited.insert m
    let proj := isProject roots m
    dbg s!"enter {m}"
    let imps ← withParts m fun parts => do
      let mut imps : Array Name := Array.mkEmpty 0
      for i in parts[0]!.imports do imps := imps.push (key i.module).toName
      let mut st ← inv.get
      for c in finalConsts parts do
          st := { st with nConstsAll := st.nConstsAll + 1 }
          if proj then st := { st with nConstsProj := st.nConstsProj + 1 }
          if c matches .axiomInfo .. then
            if proj then st := { st with axiomsProj := st.axiomsProj.push (key c.name) }
            else st := { st with axiomsDep := st.axiomsDep.insert (key c.name) }
          if proj then
            if c.isUnsafe then st := { st with unsafeProj := st.unsafeProj.push (key c.name) }
            if c.isPartial then st := { st with partialProj := st.partialProj.push (key c.name) }
            if c matches .opaqueInfo .. then st := { st with opaqueProj := st.opaqueProj.push (key c.name) }
          for u in usedOf c do
            if nonStd.contains u && c.name != u then
              st := { st with nonStdRefs := st.nonStdRefs.push (cp s!"{m}:{c.name}", key u) }
      if proj then
        -- per extension: max entry count over the module's parts
        let mut mx : Std.HashMap String Nat := {}
        for p in parts do
          for (en, es) in p.entries do
            let k := en.toString (escape := true)
            if es.size > mx.getD k 0 then mx := mx.insert k es.size
        for (k, n) in mx do
          let k := cp k
          st := { st with extCounts := st.extCounts.insert k (st.extCounts.getD k 0 + n) }
      if proj then st := { st with nProj := st.nProj + 1 }
      inv.set st
      return imps
    dbg s!"done {m} imps={imps.size}"
    stack := stack.push (m, true)
    for i in imps.reverse do
      if !visited.contains i then stack := stack.push (i, false)
  let st ← inv.get
  IO.println s!"root: {root}"
  IO.println s!"modules in closure: {order.size} (project: {st.nProj}); constants: {st.nConstsAll} (project: {st.nConstsProj})"
  IO.println s!"axiom declarations in project modules: {st.axiomsProj.size} {st.axiomsProj}"
  IO.println s!"axiom declarations in dependency modules: {st.axiomsDep.toArray.qsort (· < ·)}"
  IO.println s!"unsafe project constants: {st.unsafeProj.size} {st.unsafeProj}"
  IO.println s!"partial project constants: {st.partialProj.size} {st.partialProj}"
  IO.println s!"opaque project constants: {st.opaqueProj.size} {st.opaqueProj}"
  IO.println s!"direct refs to sorryAx/ofReduceBool/ofReduceNat/trustCompiler (whole closure): {st.nonStdRefs.size}"
  for (a, b) in st.nonStdRefs do IO.println s!"  {a} -> {b}"
  IO.println "env-extension entry counts in project modules:"
  for (e, k) in (st.extCounts.toArray.qsort (fun a b => a.1 < b.1)) do IO.println s!"  {e}: {k}"
  if tArr.isEmpty then return 0
  -- pass 2
  let need ← IO.mkRef (tArr.foldl (init := (∅ : Std.HashMap Key Nat)) fun m t =>
    m.insert t (m.getD t 0 ||| (1 <<< (tArr.idxOf t))))
  let axHit ← IO.mkRef (tArr.map (fun _ => (∅ : Std.HashSet Key)))
  let coneSize ← IO.mkRef (tArr.map (fun _ => 0))
  let coneProj ← IO.mkRef (tArr.map (fun _ => 0))
  let foundT ← IO.mkRef (tArr.map (fun _ => false))
  let touched ← IO.mkRef 0
  let members ← IO.mkRef (tArr.map (fun _ => (#[] : Array Key)))
  for m in order.reverse do
    let proj := isProject roots m
    withParts m fun parts => do
      let nd ← need.get
      -- index constants of this module (keys are region-local; table dies before free)
      let mut tbl : Std.HashMap String (Array ConstantInfo) := {}
      let mut hit := false
      for c in finalConsts parts do
          let k := c.name.toString (escape := true)
          tbl := tbl.insert k ((tbl.getD k #[]).push c)
          if nd.contains k then hit := true
      if !hit then return
      touched.modify (· + 1)
      let mut loc : Std.HashMap String Nat := {}
      let mut work : Array String := #[]
      for (k, _) in tbl do
        if let some mk := nd.get? k then loc := loc.insert k mk; work := work.push k
      let mut nd := nd
      while h : work.size > 0 do
        let k := work.back; work := work.pop
        let mk := loc.getD k 0
        for c in tbl.getD k #[] do
          for u in usedOf c do
            let us := u.toString (escape := true)
            if tbl.contains us then
              let old := loc.getD us 0
              if old ||| mk != old then
                loc := loc.insert us (old ||| mk); work := work.push us
            else
              let uk := cp us
              nd := nd.insert uk (nd.getD uk 0 ||| mk)
      need.set nd
      for (k, mk) in loc do
        let isAx := (tbl.getD k #[]).any (· matches .axiomInfo ..)
        for i in [0:tArr.size] do
          if (mk >>> i) &&& 1 == 1 then
            coneSize.modify (·.modify i (· + 1))
            if proj then
              coneProj.modify (·.modify i (· + 1))
              members.modify (·.modify i (·.push (cp s!"{m}:{k}")))
            if isAx then axHit.modify (·.modify i (·.insert (cp k)))
            if k == tArr[i]! then foundT.modify (·.set! i true)
            if i == 0 then
              if let some f ← IO.getEnv "OSCAN_DUMP" then
                let h ← IO.FS.Handle.mk f .append
                h.putStrLn s!"{k}\t{m}"
  IO.println s!"pass 2 (modules touched: {← touched.get})"
  let ax ← axHit.get; let cs ← coneSize.get; let cpj ← coneProj.get; let ft ← foundT.get
  for i in [0:tArr.size] do
    IO.println s!"  {tArr[i]!}: found={ft[i]!} cone={cs[i]!} (project {cpj[i]!}) axioms={ax[i]!.toArray.qsort (· < ·)}"
    if cpj[i]! ≤ 50 then
      for mm in (← members.get)[i]! do IO.println s!"      project member: {mm}"
  return 0

@[implemented_by mainImpl] opaque main' : List String → IO UInt32
def main (args : List String) : IO UInt32 := main' args
