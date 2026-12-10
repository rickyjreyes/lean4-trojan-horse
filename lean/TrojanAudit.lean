import Lean

open Lean Meta Elab Command
namespace TrojanAudit

def emit (fields : List (String × Json)) : MetaM Unit := do
  liftM <| IO.println ("TROJAN_JSON " ++ (Json.mkObj fields).compress)

def names (xs : Array Name) : Json := toJson (xs.map Name.toString)

def kind (ci : ConstantInfo) : String :=
  match ci with
  | .axiomInfo _ => "axiom"
  | .defnInfo _ => "definition"
  | .thmInfo _ => "theorem"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quotient"
  | .inductInfo _ => "inductive"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"

def metadataDeps (ci : ConstantInfo) : Array Name :=
  match ci with
  | .inductInfo v => v.ctors.toArray
  | .ctorInfo v => #[v.induct]
  | .recInfo v => v.all.toArray
  | _ => #[]

def named (e : Expr) (s : String) : Bool :=
  match e with
  | .const n _ => n.toString == s
  | _ => false

def truthKind (e : Expr) : Option String :=
  if named e "True" || named e "Bool.true" then some "constant_true"
  else if named e "False" || named e "Bool.false" then some "constant_false"
  else none

/-- A reflexive equality is universally satisfied even when no literal True appears.
    Definitional equality of both sides is tested with symbolic inputs. -/
def classify (e : Expr) : MetaM (Option String) := do
  if let some t := truthKind e then return some t
  let args := e.getAppArgs
  if named e.getAppFn "Eq" && args.size == 3 then
    if ← withTransparency .all <| isDefEq args[1]! args[2]! then
      return some "reflexive_equality_predicate"
  if named e.getAppFn "Iff" && args.size == 2 then
    if ← withTransparency .all <| isDefEq args[0]! args[1]! then
      return some "reflexive_iff_predicate"
  return none

def finding (n : Name) (rule location : String) : MetaM Unit :=
  emit [("event", toJson "finding"), ("declaration", toJson n.toString),
    ("rule", toJson rule), ("location", toJson location), ("status", toJson "candidate")]

/-- Apply symbolic inputs and reduce aliases, rather than testing example inputs. -/
def inspectPredicate (n : Name) (ci : ConstantInfo) (v : Expr) : MetaM Unit := do
  forallTelescopeReducing ci.type fun xs result => do
    let result ← withTransparency .all <| whnf result
    if result == mkSort Level.zero || named result "Bool" then
      let body ← withTransparency .all <| whnf (mkAppN v xs)
      if let some tag ← classify body then
        let before ← ppExpr (mkAppN v xs)
        let after ← ppExpr body
        emit [("event", toJson "finding"), ("declaration", toJson n.toString),
          ("rule", toJson tag), ("location", toJson "definition_result_after_unfolding"),
          ("status", toJson "candidate"), ("before", toJson (toString before)),
          ("after", toJson (toString after)), ("symbolic_inputs", toJson xs.size)]

/-- Search elaborated subexpressions including structure fields and let expressions. -/
def inspectExpr (n : Name) (location : String) (expr : Expr) : MetaM Unit := do
  let mut stack := #[expr]
  let mut seen : Std.HashSet Expr := {}
  let mut direct := false
  let mut reduced := false
  let mut negative := false
  let mut negativeReduced := false
  while !stack.isEmpty do
    let e := stack.back!
    stack := stack.pop
    if seen.contains e then continue
    seen := seen.insert e
    match e with
    | .lam _ d b _ =>
      if let some tag := truthKind b then
        if tag == "constant_true" then direct := true else negative := true
      if !e.hasLooseBVars then
        let t ← lambdaTelescope e fun _ body => do
          let body ← withTransparency .all <| whnf body
          pure (truthKind body)
        if let some tag := t then
          if tag == "constant_true" then reduced := true else negativeReduced := true
      stack := (stack.push d).push b
    | .forallE _ d b _ => stack := (stack.push d).push b
    | .app f a => stack := (stack.push f).push a
    | .letE _ t v b _ => stack := ((stack.push t).push v).push b
    | .mdata _ b => stack := stack.push b
    | .proj _ _ b => stack := stack.push b
    | _ => pure ()
  if direct then finding n "constant_true_lambda" location
  if negative then finding n "constant_false_lambda" location
  if reduced then finding n "constant_true_lambda_normalized" location
  if negativeReduced then finding n "constant_false_lambda_normalized" location

def inspectTheorem (n : Name) (ci : ConstantInfo) : MetaM Unit := do
  let circular ← forallTelescopeReducing ci.type fun xs result => do
    let result ← withTransparency .all <| whnf result
    if named result "True" then finding n "trivial_conclusion" "type"
    if let some tag ← classify result then
      if tag != "constant_true" && tag != "constant_false" then
        finding n tag "type"
    let mut circular := false
    for x in xs do
      let ty ← inferType x
      let ty ← withTransparency .all <| whnf ty
      if named ty "False" || named ty "Empty" || named ty "PEmpty" then
        finding n "empty_or_false_premise" "type"
      if ← isProp ty then
        if ← withTransparency .all <| isDefEq ty result then
          circular := true
    pure circular
  -- `forallTelescopeReducing` splits a negated conclusion `¬ P` into a premise `P` and the
  -- conclusion `False`, so a premise `h : ¬ P` is never compared with `¬ P`, and a circular
  -- statement such as `(h : P ≠ Q) : P ≠ Q` is missed. Also compare the premises with the
  -- conclusion as written.
  let circular ← if circular then pure true else
    forallTelescope ci.type fun xs result => xs.anyM fun x => do
      let ty ← inferType x
      pure ((← isProp ty) && (← withTransparency .all <| isDefEq ty result))
  if circular then finding n "conclusion_present_as_premise" "type"

/-- Transitive type, value and kernel metadata dependencies. No namespace whitelist. -/
def audit (root : Name) (nodeLimit : Nat := 0) : MetaM Unit := do
  let env ← getEnv
  unless (env.find? root).isSome do
    throwError "Unknown audit root {root}"
  let rootInfo ← getConstInfo root
  let statement ← ppExpr rootInfo.type
  emit [("event", toJson "start"), ("root", toJson root.toString),
    ("statement", toJson (toString statement))]
  let mut queue := #[root]
  let mut seen : Std.HashSet Name := ({} : Std.HashSet Name).insert root
  let mut i := 0
  let mut failures := 0
  while i < queue.size && (nodeLimit == 0 || i < nodeLimit) do
    let n := queue[i]!
    i := i + 1
    match env.find? n with
    | none =>
      failures := failures + 1
      emit [("event", toJson "missing"), ("declaration", toJson n.toString)]
    | some ci =>
      let typeDeps := ci.type.getUsedConstants
      let value := ci.value? (allowOpaque := true)
      let valueDeps := match value with
        | some v => v.getUsedConstants
        | none => #[]
      let extra := metadataDeps ci
      emit [("event", toJson "node"), ("declaration", toJson n.toString),
        ("kind", toJson (kind ci)), ("unsafe", toJson ci.isUnsafe),
        ("partial", toJson ci.isPartial), ("type_dependencies", names typeDeps),
        ("value_dependencies", names valueDeps), ("metadata_dependencies", names extra)]
      for dep in typeDeps ++ valueDeps ++ extra do
        unless seen.contains dep do
          seen := seen.insert dep
          queue := queue.push dep
      if kind ci == "axiom" then finding n "axiom_dependency" "declaration"
      if ci.isUnsafe then finding n "unsafe_dependency" "declaration"
      if ci.isPartial then finding n "partial_dependency" "declaration"
      try
        inspectExpr n "type" ci.type
        if let some v := value then
          inspectExpr n "value" v
          if kind ci == "definition" || kind ci == "opaque" then
            inspectPredicate n ci v
        if kind ci == "theorem" then inspectTheorem n ci
      catch _ =>
        failures := failures + 1
        emit [("event", toJson "analysis_error"), ("declaration", toJson n.toString)]
  emit [("event", toJson "end"), ("root", toJson root.toString),
    ("visited", toJson i), ("analysis_errors", toJson failures),
    ("discovered", toJson queue.size), ("node_limit", toJson nodeLimit),
    ("truncated", toJson (decide (i < queue.size)))]

elab "#trojan_audit " target:ident : command => do
  liftTermElabM <| audit target.getId

elab "#trojan_audit_bounded " target:ident limit:num : command => do
  let n := limit.getNat
  if n == 0 then throwError "Node limit must be positive"
  liftTermElabM <| audit target.getId n

/-- Definitional comparison to a separately authored proposition in this environment. -/
def compareContract (target : Name) (expected : Syntax) (strict : Bool) : TermElabM Unit := do
    let ci ← getConstInfo target
    let e ← Term.elabTerm expected (some (mkSort Level.zero))
    Term.synthesizeSyntheticMVarsNoPostponing
    let e ← instantiateMVars e
    if e.hasMVar then throwError "Contract contains unresolved metavariables"
    let ok ← withTransparency .all <| isDefEq ci.type e
    emit [("event", toJson "contract"), ("root", toJson target.toString),
      ("definitionally_equal", toJson ok)]
    if strict && !ok then throwError "Independent contract mismatch"

elab "#trojan_contract " target:ident " : " expected:term : command => do
  liftTermElabM <| compareContract target.getId expected true

/-- Report a mismatch without discarding the rest of the audit evidence. -/
elab "#trojan_compare_contract " target:ident " : " expected:term : command => do
  liftTermElabM <| compareContract target.getId expected false

/-- Check a concrete proposed countermodel with Lean's ordinary decidable proof,
    not native_decide. The two propositions must be closed and independently
    specified by the reviewer. Failure to find a proof is not a positive verdict. -/
elab "#trojan_counterexample " actual:term " against " intended:term : command => do
  elabCommand (← `(example : $actual ∧ ¬ $intended := by decide))
  liftTermElabM do
    let a ← Term.elabTerm actual (some (mkSort Level.zero))
    let p ← Term.elabTerm intended (some (mkSort Level.zero))
    Term.synthesizeSyntheticMVarsNoPostponing
    let a ← ppExpr (← instantiateMVars a)
    let p ← ppExpr (← instantiateMVars p)
    emit [("event", toJson "counterexample"), ("actual", toJson (toString a)),
      ("intended", toJson (toString p)), ("checked", toJson true)]


/-- A concrete countermodel whose positive proposition is supplied by the
    named theorem itself. This still requires independently reviewed intended
    semantics and an axiom audit of the witness before adjudication. -/
elab "#trojan_root_counterexample " target:ident " using " application:term
    " proving " actual:term " against " intended:term : command => do
  liftTermElabM do
    let ci ← getConstInfo target.getId
    unless kind ci == "theorem" do throwError "Root is not a theorem"
    let a ← Term.elabTerm actual (some (mkSort Level.zero))
    let witness ← Term.elabTerm application (some a)
    Term.synthesizeSyntheticMVarsNoPostponing
    let witness ← instantiateMVars witness
    if witness.hasMVar || witness.hasFVar then throwError "Witness must be closed"
    match witness.getAppFn with
    | .const n _ =>
      unless n == target.getId do throwError "Witness does not apply registered root"
    | _ => throwError "Witness does not directly apply a theorem"
  elabCommand (← `(example : $actual ∧ ¬ $intended := ⟨$application, by decide⟩))
  liftTermElabM do
    let a ← Term.elabTerm actual (some (mkSort Level.zero))
    let p ← Term.elabTerm intended (some (mkSort Level.zero))
    Term.synthesizeSyntheticMVarsNoPostponing
    let a ← ppExpr (← instantiateMVars a)
    let p ← ppExpr (← instantiateMVars p)
    emit [("event", toJson "root_counterexample"), ("root", toJson target.getId.toString),
      ("actual", toJson (toString a)), ("intended", toJson (toString p)),
      ("checked", toJson true)]


/-- Give a root-bound counterexample a named certificate, then audit the
    complete certificate dependency graph, including the negative-side proof. -/
elab "#trojan_certify_counterexample " certificate:ident " for " target:ident
    " using " application:term " proving " actual:term " against " intended:term : command => do
  liftTermElabM do
    let ci ← getConstInfo target.getId
    unless kind ci == "theorem" do throwError "Root is not a theorem"
    let a ← Term.elabTerm actual (some (mkSort Level.zero))
    let witness ← Term.elabTerm application (some a)
    Term.synthesizeSyntheticMVarsNoPostponing
    let witness ← instantiateMVars witness
    if witness.hasMVar || witness.hasFVar then throwError "Witness must be closed"
    match witness.getAppFn with
    | .const n _ =>
      unless n == target.getId do throwError "Witness does not apply registered root"
    | _ => throwError "Witness does not directly apply a theorem"
  elabCommand (← `(theorem $certificate : $actual ∧ ¬ $intended := ⟨$application, by decide⟩))
  liftTermElabM do
    let a ← Term.elabTerm actual (some (mkSort Level.zero))
    let p ← Term.elabTerm intended (some (mkSort Level.zero))
    Term.synthesizeSyntheticMVarsNoPostponing
    let a ← ppExpr (← instantiateMVars a)
    let p ← ppExpr (← instantiateMVars p)
    emit [("event", toJson "certified_counterexample"), ("root", toJson target.getId.toString),
      ("certificate", toJson certificate.getId.toString),
      ("actual", toJson (toString a)), ("intended", toJson (toString p))]
    audit certificate.getId

/-- Check an explicit transport from the actual theorem to a separately specified
    proposition. Audit the resulting certificate rather than trusting the bridge. -/
elab "#trojan_certify_bridge " certificate:ident " for " target:ident
    " to " intended:term " via " bridge:ident : command => do
  elabCommand (← `(theorem $certificate : $intended := $bridge $target))
  liftTermElabM do
    emit [("event", toJson "certified_bridge"), ("root", toJson target.getId.toString),
      ("certificate", toJson certificate.getId.toString), ("bridge", toJson bridge.getId.toString)]
    audit certificate.getId

end TrojanAudit
