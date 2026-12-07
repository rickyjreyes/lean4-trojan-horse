"""Conservative source-level semantic screening (not a Lean elaborator)."""
import re

# These rules identify mechanisms, not mathematical invalidity.
IDENT = r"[^\W\d][\w'.₀-₉]*"
ZERO = r"(?:0|False|false|⊥|∅|PEmpty|Empty|Unit|PUnit)"
# Match named fields inside record updates, including same-line assignments.
UPDATE = re.compile(r"\{\s*("+IDENT+r")\s+with\s+([^{}]{1,3000})\}", re.S)
ASSIGN = re.compile(r"(?:^|,)\s*("+IDENT+r")\s*:=\s*(.*?)(?=,\s*"+IDENT+r"\s*:=|$)", re.S)
INTRO = re.compile(r"(?m)^\s*intro(?:s)?[ \t]+([^\n;]+)")
EXP_TARGET = re.compile(r"(?m)^[^\n]*?(?<![:<>=])=\s*(?:Real\.)?exp\s*\(")
GUARD = re.compile(r"(?m)^\s*by_cases\s+[^\n]+")
LOG_REWRITE = re.compile(r"(?m)^[ \t]*(?:[·*]\s*)?(?:rw|simp(?:_only| only)?)\s*\[[^\]\n]*\bReal\.log_exp\b[^\]\n]*\]")
WORD = re.compile(IDENT)

def top_split(tokens, operators):
    stack = []
    pairs = {"(":")", "{":"}", "[":"]", "⟨":"⟩"}
    for i,t in enumerate(tokens):
        if t in pairs: stack.append(pairs[t])
        elif stack and t == stack[-1]: stack.pop()
        elif not stack and t in operators: yield i

def relation_identity(ts, strip):
    ts = strip(ts)
    for i in top_split(ts, {"=", "↔", "≤", "≥"}):
        if i and i+1 < len(ts) and strip(ts[:i]) == strip(ts[i+1:]):
            return ts[i]
    return None

def inspect_extra(kind, name, pre, statement, body, decl_pos, body_pos, token, strip, add):
    """Called on masked declaration slices; offsets refer to original source."""
    st = statement.strip()
    if kind in ("theorem", "lemma"):
        for premise in named_premise_matches(pre, st, token, strip):
            add("V08_nested_or_grouped_conclusion_premise",decl_pos,name,
                {"premise":premise,"conclusion":st[:500]},priority="high")
        # Strip top-level universal binders, then compare any premise to final goal.
        ts = strip(token(st))
        while ts and ts[0] == "∀":
            comma = next(top_split(ts,{","}), None)
            if comma is None: break
            ts = strip(ts[comma+1:])
        arrows = list(top_split(ts, {"→"}))
        if arrows:
            pieces = [strip(ts[a+1:b]) for a,b in zip([-1]+arrows,arrows+[len(ts)])]
            if pieces[-1] and pieces[-1] in pieces[:-1] and len(pieces)>2:
                add("V01_repeated_goal_in_implication_chain",decl_pos,name,{"goal":" ".join(pieces[-1])})
        if relation_identity(ts,strip) and len(ts)>3:
            add("V02_reflexive_compound_goal",decl_pos,name,{"goal":" ".join(ts)[:500]})
        for m in INTRO.finditer(body):
            for h in WORD.finditer(m[1]):
                n=h.group()
                # Underscored names explicitly mark an introduced argument; don't
                # count occurrences in the intro itself or comments.
                if n.startswith("_") and n!="_" and not re.search(
                    r"(?<![\w'.])"+re.escape(n)+r"(?![\w'.])",body[m.end():]):
                    add("V03_discarded_intro_argument",body_pos+m.start(1)+h.start(),name,{"argument":n},priority="low")
        # Detect the branch pattern without asserting that the rewrite proves the goal.
        if GUARD.search(body):
            for m in LOG_REWRITE.finditer(body):
                add("V04_guarded_log_exp_rewrite",body_pos+m.start(),name,
                    {"mechanism":"inspect whether the scalar was assigned from the target in an absent branch"},span=body_pos+m.end())
    if kind in ("def","abbrev","opaque"):
        rhs=body.strip()
        for m in UPDATE.finditer(body):
            fields=list(ASSIGN.finditer(m[2]))
            for f in fields:
                if f[2].strip() not in ("0","False","false","⊥","∅"): continue
                # Detect a sibling field incorporating the pre-update value.
                if any(g is not f and re.search(r"\b"+re.escape(m[1]) + r"\."+re.escape(f[1])+r"(?![\w'])",g[2]) for g in fields):
                    add("V05_absorbed_then_zeroed_field",body_pos+m.start(),name,
                        {"record":m[1],"zeroed_field":f[1]},span=body_pos+m.end())
        if "→" in rhs and EXP_TARGET.search(rhs):
            for m in EXP_TARGET.finditer(body):
                add("V06_guarded_exponential_assignment",body_pos+m.start(),name,
                    {"mechanism":"compare guarded scalar assignment with later logarithmic lower bounds"},span=body_pos+m.end())
        # A universally quantified reflexive predicate, including composite terms.
        ts=strip(token(rhs))
        while ts and ts[0] in ("∀","fun"):
            sep="," if ts[0]=="∀" else "=>"
            split=next(top_split(ts,{sep}),None)
            if split is None: break
            ts=strip(ts[split+1:])
        if len(ts)>3 and relation_identity(ts,strip):
            add("V07_reflexive_compound_predicate",decl_pos,name,{"goal":" ".join(ts)[:500]})

def named_premise_matches(pre, statement, token, strip):
    """Match a whole explicit binder type, including nested terms and grouped names."""
    ts = token(pre)
    goal = strip(token(statement))
    if not goal:
        return []
    matches = []
    i = 0
    pairs = {"(":")", "{":"}", "[":"]", "⟨":"⟩"}
    while i < len(ts):
        if ts[i] not in ("(", "{"):
            i += 1
            continue
        start = i
        stack = [pairs[ts[i]]]
        colon = None
        i += 1
        while i < len(ts) and stack:
            t = ts[i]
            if t in pairs:
                stack.append(pairs[t])
            elif t == stack[-1]:
                stack.pop()
            elif t == ":" and len(stack)==1 and colon is None:
                colon = i
            i += 1
        if not stack and colon is not None:
            names = ts[start+1:colon]
            ty = ts[colon+1:i-1]
            if names and all(WORD.fullmatch(n) for n in names) and strip(ty)==goal:
                # Simple single-name binders are already handled by E02.
                if len(names)>1 or any(t in pairs for t in ty):
                    matches.extend(names)
    return matches
