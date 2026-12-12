"""Build the plan for the backward cone walk (tools/owalk).
usage: python3 -I walk_plan.py <checkout> <root module> <outdir>
Writes:
  order.txt     project modules in <root>'s import closure, importers first
                (reverse topological order: a constant can only be referenced
                from its own module or a later-listed importer)
  ext.txt       non-project modules imported directly by the closure
  index.tsv     key<TAB>module  -- declaration names parsed from source with
                namespace tracking (keys are candidate locations only: the walk
                verifies every name against the compiled .olean it loads)
                '@inst:<ns>' keys mark modules with anonymous/derived instances in <ns>
"""
import sys, re, os
from pathlib import Path
root, top, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
src = root / "src"
def path(m): return src.joinpath(*m.split('.')).with_suffix('.lean')
imp_re = re.compile(r'^(?:public\s+|private\s+)?(?:meta\s+)?import\s+(?:all\s+)?(.+)$', re.M)
mods, ext, imports = {}, set(), {}
todo = [top]
while todo:
    m = todo.pop()
    if m in imports: continue
    p = path(m)
    if not p.exists():
        ext.add(m); imports[m] = None; continue
    txt = p.read_text(encoding='utf-8')
    mods[m] = txt
    deps = [d for line in imp_re.findall(txt) for d in line.split()]
    imports[m] = deps
    todo += deps
proj = [m for m in imports if imports[m] is not None]
# iterative DFS postorder -> imports before importers; reverse it
order, seen = [], set()
for start in [top]:
    stack = [(start, iter(imports[start]))]; seen.add(start)
    while stack:
        m, it = stack[-1]
        nxt = next((d for d in it if imports.get(d) is not None and d not in seen), None)
        if nxt is None:
            order.append(m); stack.pop()
        else:
            seen.add(nxt); stack.append((nxt, iter(imports[nxt])))
order.reverse()
assert len(order) == len(proj), (len(order), len(proj))
out.mkdir(parents=True, exist_ok=True)
(out / "order.txt").write_text("\n".join(order) + "\n")
(out / "ext.txt").write_text("\n".join(sorted(ext)) + "\n")
# declaration index
kw = r'(?:def|theorem|lemma|abbrev|structure|inductive|class|instance|opaque|axiom|alias|irreducible_def|class\s+inductive)'
mod_ = r'(?:(?:private|protected|noncomputable|partial|unsafe|nonrec|scoped|local)\s+)*'
decl_re = re.compile(r'^\s*(?:@\[[^\]]*\]\s*)*' + mod_ + r'(' + kw + r')\b\s*(.*)$')
ns_re = re.compile(r'^\s*namespace\s+(\S+)')
sec_re = re.compile(r'^\s*(?:noncomputable\s+)?section\b\s*(\S*)')
end_re = re.compile(r'^\s*end\b\s*(\S*)\s*$')
mutual_re = re.compile(r'^\s*mutual\b')
n = 0
with open(out / "index.tsv", "w", encoding="utf-8") as f:
    for m, txt in mods.items():
        stack = []  # (kind, parts)
        inst_ns = set()
        for line in txt.splitlines():
            if (mm := ns_re.match(line)):
                stack.append(("ns", mm.group(1).split('.'))); continue
            if (mm := sec_re.match(line)) and not line.lstrip().startswith("section_"):
                stack.append(("sec", [])); continue
            if mutual_re.match(line):
                stack.append(("mut", [])); continue
            if (mm := end_re.match(line)):
                if stack: stack.pop()
                continue
            ns = [p for k, ps in stack if k == "ns" for p in ps]
            if 'deriving' in line:
                inst_ns.add('.'.join(ns))
            mm = decl_re.match(line)
            if not mm: continue
            k, rest = mm.group(1), mm.group(2)
            rest = re.sub(r'^\(priority\s*:=[^)]*\)\s*', '', rest)
            tok = re.match(r'([^\s:({\[⦃|]+)', rest)
            if k == 'instance' and (tok is None or tok.group(1) in (':=', 'where')):
                inst_ns.add('.'.join(ns)); continue
            if tok is None: continue
            name = tok.group(1).rstrip('.')  # `foo.{u}`: the token stops at `{`, leaving a trailing dot
            if name.startswith('_root_.'):
                full = name[len('_root_.'):]
            else:
                full = '.'.join(ns + [name]) if ns else name
            full = full.replace('«', '').replace('»', '')
            f.write(f"{full}\t{m}\n"); n += 1
            if k == 'instance': inst_ns.add('.'.join(ns))
        for s in inst_ns:
            f.write(f"@inst:{s}\t{m}\n")
print(f"closure: {len(order)} project modules, {len(ext)} external imports, {n} declarations indexed")
