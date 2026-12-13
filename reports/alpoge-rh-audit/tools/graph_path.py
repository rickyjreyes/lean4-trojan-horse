#!/usr/bin/env python3
"""Shortest compiled proof-dependency path from riemannHypothesis to each target.
usage: python3 -I graph_path.py <target,target,...> graph.tsv [more graph files]"""
import sys, array, collections
targets = sys.argv[1].split(','); ids, names, adj = {}, [], []
def iid(n):
    i = ids.get(n)
    if i is None: i = ids[n] = len(names); names.append(n); adj.append(None)
    return i
for path in sys.argv[2:]:
    with open(path, encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if p[0] == "N": adj[iid(p[1])] = array.array("i", (iid(x) for x in p[4:]))
root = ids["riemannHypothesis"]; par = {root: -1}; dq = collections.deque([root])
while dq:
    u = dq.popleft()
    for v in (adj[u] or ()):
        if v not in par: par[v] = u; dq.append(v)
for t in targets:
    if t not in ids or ids[t] not in par: print(f"== {t}: NOT REACHABLE"); continue
    out, x = [], ids[t]
    while x != -1: out.append(names[x]); x = par[x]
    print(f"== {t} ({len(out)-1} edges)"); [print("   ", n) for n in reversed(out)]
