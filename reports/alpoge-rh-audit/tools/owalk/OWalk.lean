/-
OWalk: backward walk of the exact compiled constant cone of a root theorem,
loading (and, if absent, fetching) only the modules the cone touches.

usage: owalk <planDir> <libDir> <rootModule> <rootConst> <daemonCmd...> -- <watched const>...
  planDir : output of tools/walk_plan.py (order.txt, ext.txt, index.tsv)
  libDir  : the submission's .lake/build/lib/lean
Project modules are visited importers-first; a module is read only if a pending
name may be declared in it (source index = candidate locations only; membership
is decided by the compiled data). External (Mathlib/core) modules are then swept
in reverse topological order. Every constant enters the cone with a parent edge,
so a dependency path root → c can be printed for every c in the cone.
Region discipline as in tools/oscan: one module's regions mapped at a time,
strings deep-copied before regions are freed.
-/
import Lean
open Lean

def cp (s : String) : String := String.ofList s.toList
def nm (n : Name) : String := n.toString (escape := true)

def usedOf (c : ConstantInfo) : Array Name :=
  let base := c.getUsedConstantsAsSet.toList.toArray
  match c with
  | .inductInfo v => base ++ v.ctors.toArray
  | .recInfo v => base ++ (v.rules.foldl (fun a r => a ++ r.rhs.getUsedConstants) #[])
  | _ => base

@[noinline] unsafe def readParts (mFile : System.FilePath) : IO (Array ModuleData × Array CompactedRegion) := do
  let (d0, r0) ← CompactedRegion.read (α := ModuleData) mFile #[]
  let mut ds := #[d0]; let mut rs := #[r0]
  if d0.isModule then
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

unsafe def withParts {α} (f : System.FilePath) (k : Array ModuleData → IO α) : IO α := do
  let (ds, rs) ← readParts f
  let r ← k ds
  freeAll rs
  return r

def finalConsts (parts : Array ModuleData) : Std.HashMap String ConstantInfo := Id.run do
  let mut t : Std.HashMap String ConstantInfo := {}
  for p in parts do
    for c in p.constants do t := t.insert (nm c.name) c
  return t

structure St where
  need : Std.HashMap String String := {}     -- name ↦ parent (first referrer)
  modOf : Std.HashMap String String := {}    -- cone constant ↦ module
  axioms : Std.HashSet String := {}
  refs : Std.HashMap String (Array String) := {}
  projCount : Nat := 0
  noCand : Nat := 0

def oleanOf (lib : System.FilePath) (m : String) : System.FilePath :=
  (m.splitOn ".").foldl (· / ·) lib |>.addExtension "olean"

unsafe def mainImpl (args : List String) : IO UInt32 := do
  initSearchPath (← findSysroot)
  let (pre, post) := args.span (· != "--")
  let watched : Array String := (post.drop 1).toArray
  let planDir : System.FilePath := pre[0]!
  let lib : System.FilePath := pre[1]!
  let rootConst := pre[3]!
  let dcmd := pre.drop 4
  let order := ((← IO.FS.readFile (planDir / "order.txt")).splitOn "\n").filter (· != "") |>.toArray
  let ext := ((← IO.FS.readFile (planDir / "ext.txt")).splitOn "\n").filter (· != "")
  let mut modId : Std.HashMap String Nat := {}
  for i in [0:order.size] do modId := modId.insert order[i]! i
  let mut idx : Std.HashMap String (Array Nat) := {}
  for line in (← IO.FS.readFile (planDir / "index.tsv")).splitOn "\n" do
    match line.splitOn "\t" with
    | [k, m] => if let some j := modId.get? m then idx := idx.insert k ((idx.getD k #[]).push j)
    | _ => pure ()
  IO.eprintln s!"plan: {order.size} project modules, {idx.size} index keys"
  let cands (s : String) : Array Nat := Id.run do
    if s.startsWith "_private." then
      let m := ((s.drop 9).toString.splitOn ".0.")[0]!
      return match modId.get? m with | some j => #[j] | none => #[]
    let cs := (s.splitOn ".").toArray
    let mut out : Array Nat := #[]
    let mut len := cs.size
    while len > 0 do
      let k := ".".intercalate (cs.extract 0 len).toList
      if let some js := idx.get? k then out := js; break
      len := len - 1
    if cs.back!.startsWith "inst" then
      out := out ++ idx.getD ("@inst:" ++ ".".intercalate (cs.pop).toList) #[]
    return out
  let child ← IO.Process.spawn { cmd := dcmd[0]!, args := (dcmd.drop 1).toArray, stdin := .piped, stdout := .piped }
  let send (s : String) : IO Unit := do child.stdin.putStrLn s; child.stdin.flush
  let st ← IO.mkRef ({ need := ({} : Std.HashMap String String).insert rootConst "" } : St)
  let pending ← IO.mkRef (order.map fun _ => (0 : Nat))
  -- Supplementary mode. OWALK_KNOWN: a cone.tsv of an earlier walk; those constants count as
  -- already walked and are not re-entered. OWALK_ROOTS: further root constants, one per line;
  -- their candidate modules are scheduled up front.
  if let some f ← IO.getEnv "OWALK_KNOWN" then
    let mut s ← st.get
    for line in (← IO.FS.readFile f).splitOn "\n" do
      match line.splitOn "\t" with
      | k :: m :: _ => s := { s with need := s.need.insert k "(known)", modOf := s.modOf.insert k m }
      | _ => pure ()
    st.set s
  if let some f ← IO.getEnv "OWALK_ROOTS" then
    for r in ((← IO.FS.readFile f).splitOn "\n").filter (· != "") do
      st.modify fun s => { s with need := s.need.insert r "(root)" }
      for j in cands r do pending.modify (·.modify j (· + 1))
  let wanted ← IO.mkRef (order.map fun _ => false)
  let mut fetchedN := 0; let mut loadedN := 0; let mut fetchErr : Array String := #[]
  -- one module: extend the cone with every needed constant it declares
  let graph? ← (← IO.getEnv "OWALK_GRAPH").mapM fun f => IO.FS.Handle.mk f .write
  let process (m : String) (i : Option Nat) (parts : Array ModuleData) : IO Unit := do
    let tbl := finalConsts parts
    let mut s ← st.get
    let mut work : Array String := #[]
    for (k, _) in tbl do
      if s.need.contains k && !s.modOf.contains k then work := work.push k
    let mut seen : Std.HashSet String := {}
    while h : work.size > 0 do
      let k := work.back; work := work.pop
      if seen.contains k then continue
      seen := seen.insert k
      let kc := cp k
      s := { s with modOf := s.modOf.insert kc (cp m) }
      if i.isSome then s := { s with projCount := s.projCount + 1 }
      let c := tbl[k]!
      if c matches .axiomInfo .. then s := { s with axioms := s.axioms.insert kc }
      if let some g := graph? then
        if i.isSome then
          let kind := match c with
            | .axiomInfo _ => "axiom" | .defnInfo _ => "def" | .thmInfo _ => "thm" | .opaqueInfo _ => "opaque"
            | .quotInfo _ => "quot" | .inductInfo _ => "ind" | .ctorInfo _ => "ctor" | .recInfo _ => "rec"
          let us := (usedOf c).map nm |>.toList.eraseDups
          g.putStrLn s!"N\t{kc}\t{kind}\t{m}\t{"\t".intercalate us}"
      for u in usedOf c do
        let us := nm u
        if watched.contains us then s := { s with refs := s.refs.insert us ((s.refs.getD us #[]).push kc) }
        if s.need.contains us then
          if tbl.contains us && !seen.contains us && !s.modOf.contains us then work := work.push us
          continue
        let uc := cp us
        s := { s with need := s.need.insert uc kc }
        if tbl.contains us then work := work.push us; continue
        if let some ii := i then
          let js := cands us
          if js.isEmpty then s := { s with noCand := s.noCand + 1 }
          for j in js do
            if j > ii then
              pending.modify (·.modify j (· + 1))
              if !(← wanted.get)[j]! then
                wanted.modify (·.set! j true)
                if !(← (oleanOf lib order[j]!).pathExists) then send s!"want {order[j]!}"
    st.set s
  for i in [0:order.size] do
    let m := order[i]!
    if i != 0 && (← pending.get)[i]! == 0 then continue
    let f := oleanOf lib m
    let mut fetched := false
    if !(← f.pathExists) then
      send s!"get {m}"
      let r ← child.stdout.getLine
      if r.trimRight != "ok" then fetchErr := fetchErr.push s!"{m}: {r.trimRight}"; continue
      fetched := true; fetchedN := fetchedN + 1
    loadedN := loadedN + 1
    withParts f (process m (some i))
    if fetched then send s!"del {m}"
    if loadedN % 500 == 0 then
      let s ← st.get
      IO.eprintln s!"  [{i}/{order.size}] loaded {loadedN} (fetched {fetchedN}); cone {s.modOf.size}, pending names {s.need.size - s.modOf.size}"
  child.stdin.putStrLn "quit"; child.stdin.flush
  -- external sweep (Mathlib, Batteries, core …): reverse topological order from ext roots
  let mut visited : Std.HashSet Name := {}
  let mut eorder : Array (Name × System.FilePath) := #[]
  let mut stack : Array (Name × Bool) := ext.reverse.toArray.map (fun e => (e.toName, false))
  while h : stack.size > 0 do
    let (m, done) := stack.back; stack := stack.pop
    if done then eorder := eorder.push (m, ← findOLean m); continue
    if visited.contains m then continue
    visited := visited.insert m
    let imps ← withParts (← findOLean m) fun parts => do
      let mut a : Array Name := Array.mkEmpty 0
      for i in parts[0]!.imports do a := a.push (cp (nm i.module)).toName
      return a
    stack := stack.push (m, true)
    for i in imps.reverse do if !visited.contains i then stack := stack.push (i, false)
  IO.eprintln s!"external sweep: {eorder.size} modules"
  for (m, f) in eorder.reverse do
    withParts f (process (nm m) none)
  -- report
  let s ← st.get
  if let some f ← IO.getEnv "OWALK_DUMP" then
    IO.FS.writeFile f ("\n".intercalate (s.modOf.toList.map (fun (k, m) => k ++ "\t" ++ m)))
  let unresolved := s.need.toArray.filter (fun (k, _) => !s.modOf.contains k)
  IO.println s!"root: {rootConst}"
  IO.println s!"project modules: {order.size}; loaded {loadedN} (fetched on demand {fetchedN}); fetch errors {fetchErr.size} {fetchErr.toList.take 10}"
  IO.println s!"cone: {s.modOf.size} constants ({s.projCount} in project modules)"
  IO.println s!"names without source candidate (expected: external): {s.noCand}"
  IO.println s!"unresolved names (referenced, never found): {unresolved.size}"
  for (k, p) in unresolved.toList.take 50 do IO.println s!"  {k}  <- {p}"
  IO.println s!"axioms in cone: {s.axioms.toArray.qsort (· < ·)}"
  for w in watched do
    IO.println s!"\n== {w}"
    match s.modOf.get? w with
    | none => IO.println "   NOT in the cone of the root"
    | some wm =>
      IO.println s!"   in cone (module {wm}); dependency path from {rootConst}:"
      let mut chain : Array String := #[w]
      let mut cur := w
      let mut guard := 0
      while guard < 100000 do
        let p := s.need.getD cur ""
        if p == "" then break
        chain := chain.push p; cur := p; guard := guard + 1
      for c in chain.reverse do IO.println s!"     {c}   [{s.modOf.getD c "?"}]"
      let rs := (s.refs.getD w #[]).toList.eraseDups
      IO.println s!"   direct referrers inside the cone: {rs.length}"
      for r in rs do IO.println s!"     {r}   [{s.modOf.getD r "?"}]"
  return 0

@[implemented_by mainImpl] opaque main' : List String → IO UInt32
def main (args : List String) : IO UInt32 := main' args
