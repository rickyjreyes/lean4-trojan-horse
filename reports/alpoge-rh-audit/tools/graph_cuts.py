#!/usr/bin/env python3
"""Cut analysis on the owalk proof-dependency graph (graph.tsv).

For each cut set C (a set of declarations), BFS from the root with C removed and report
which targets are still reachable. A target that becomes unreachable when C is removed
depends on the root *only through* C (C is a vertex cut / dominator set for it).

usage: python3 -I graph_cuts.py graph.tsv [more graph files: supplementary walks]
"""
import sys, array, collections
ROOT = "riemannHypothesis"
TARGETS = """Formalism.L2.Geo.geoDegenerate Formalism.L2.Geo.padDegenerate Formalism.L2.Geo.divXFl
Formalism.L2.Geo.famFlJ GlobalTheory.GeoGraft.graft GlobalTheory.Mem.Top.Bl.anyGeometry
GlobalTheory.Mem.Top.Bl.geoCl GlobalTheory.Mem.Top.Closing.divEx_geoCl GlobalTheory.Mem.Top.DivRec.divEx_prov
Formalism.BasicNotions.DV.Geo.inter GlobalTheory.Mem.SStageInhab.exists_sStage
GlobalTheory.Mem.SpectralModel.exists_sStage GlobalTheory.provisionalDivX GlobalTheory.CountConst.emptyPairs
GlobalTheory.PrescribedPoints.provWithPoints Formalism.L2.Geo.algDegenerate Formalism.L2.Geo.AlgPkg.degA_ofW
GlobalTheory.Mem.Top.Bl.WitTr.GeoDivTr.formsT._proof_3 GlobalTheory.Mem.Top.Bl.WitTr.GeoDivTr.shimUT._proof_4""".split()
CUTS = [
  ["UpperTheory.Lit.nonempty_hyps_definite_side_of_closed_bound"],
  ["GlobalTheory.Mem.Top.DivRec.geoOver_stages"],
  ["GlobalTheory.Mem.Top.Closing.divEx_geoCl"],
  ["GlobalTheory.Fc.HypsAlt"],
]
ids, names, adj = {}, [], []
def iid(n):
    i = ids.get(n)
    if i is None:
        i = ids[n] = len(names); names.append(n); adj.append(None)
    return i
import itertools
def lines():
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f: yield from f
if True:
    for line in lines():
        p = line.rstrip("\n").split("\t")
        if p[0] != "N": continue
        a = iid(p[1])
        adj[a] = array.array("i", (iid(x) for x in p[4:]))
root = ids[ROOT]
def bfs(block):
    seen = bytearray(len(names)); seen[root] = 1
    for b in block: seen[b] = 1
    dq = collections.deque([root])
    while dq:
        u = dq.popleft(); e = adj[u]
        if e is None: continue
        for v in e:
            if not seen[v]: seen[v] = 1; dq.append(v)
    for b in block: seen[b] = 0
    return seen
full = bfs([])
print(f"nodes {len(names)}; reachable from {ROOT}: {sum(full)}")
for c in CUTS:
    cid = [ids[x] for x in c if x in ids]
    s = bfs(cid)
    print(f"\n== cut {c}  (cut nodes present: {len(cid)}); reachable without cut: {sum(s)}")
    for t in TARGETS:
        if t not in ids or not full[ids[t]]: print(f"   {t}: not in cone"); continue
        print(f"   {t}: {'STILL REACHABLE' if s[ids[t]] else 'cut off (depends on root only through the cut)'}")

# Paths that avoid the main cut, for the targets that remain reachable.
def bfs_path(block, target):
    par = {root: -1}; dq = collections.deque([root]); blk = set(block)
    while dq:
        u = dq.popleft()
        if u == target: break
        e = adj[u]
        if e is None: continue
        for v in e:
            if v not in par and v not in blk: par[v] = u; dq.append(v)
    if target not in par: return None
    out = []; x = target
    while x != -1: out.append(names[x]); x = par[x]
    return out[::-1]
cut0 = [ids[CUTS[0][0]]]
for t in ["GlobalTheory.Mem.Top.Bl.anyGeometry", "GlobalTheory.Mem.Top.Bl.geoCl", "Formalism.BasicNotions.DV.Geo.inter"]:
    p = bfs_path(cut0, ids[t])
    print(f"\n== shortest path to {t} avoiding {CUTS[0][0]} ({len(p)-1} edges):")
    for n in p: print("   ", n)
    # direct referrers of t that are reachable without the cut
    s = bfs(cut0)
    refs = [names[u] for u in range(len(names)) if adj[u] is not None and s[u] and ids[t] in adj[u]]
    print(f"   referrers reachable without the cut ({len(refs)}):")
    for r in refs[:40]: print("     ", r)
