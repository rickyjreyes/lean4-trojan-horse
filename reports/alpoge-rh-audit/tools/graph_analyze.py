#!/usr/bin/env python3
"""Analyse the owalk proof-dependency graph of `riemannHypothesis`.

Input: graph.tsv written by owalk (OWALK_GRAPH); one line per *project* constant in
the backward cone:  N <const> <kind> <module> <used constants...>
(`used` = constants occurring in the compiled type or value, i.e. proof-term edges.)

Output (stdout, plain text):
  * cone size, kinds;
  * for every target: in cone?  shortest root->target proof path; direct in-cone
    referrers (the declarations whose compiled term mentions it);
  * transitive in-cone consumers of selected targets (who depends on them, and
    which of those lie on the main spine riemannHypothesis -> ... );
  * name-pattern discovery of further degenerate / placeholder constructions.

Usage: python3 -I graph_analyze.py graph.tsv [targets-file]
"""
import sys, re, collections

ROOT = "riemannHypothesis"
DEFAULT_TARGETS = """
Formalism.BasicNotions.DV.Geo.inter
Formalism.L2.Geo.geoDegenerate
Formalism.L2.Geo.geoDegenerateNoTau
Formalism.L2.Geo.geoFl_inter
Formalism.L2.Geo.divXFl
Formalism.L2.Geo.famFlJ
Formalism.L2.Geo.padDegenerate
Formalism.L2.Geo.geoTiedP_satisfiable
GlobalTheory.GeoGraft.graft
GlobalTheory.Mem.Top.DivRec.geoOver_stages
GlobalTheory.Mem.Top.DivRec.exists_divT
GlobalTheory.Mem.Top.DivRec.divEx_prov
GlobalTheory.Mem.Top.DivRec.divEx_of_ox
GlobalTheory.Mem.Top.Bl.anyGeometry
GlobalTheory.Mem.Top.Bl.geoCl
GlobalTheory.Mem.Top.Closing.divEx_geoCl
GlobalTheory.Mem.Top.Closing.memberE_closing
GlobalTheory.Mem.Top.Closing.memberE_closing_alt_alt
GlobalTheory.Mem.SStageInhab.exists_sStage
GlobalTheory.Mem.SpectralModel.exists_sStage
GlobalTheory.provisionalDivX
GlobalTheory.CountConst.emptyPairs
GlobalTheory.CountConst.countConst_eq_unscaledConst
GlobalTheory.PrescribedPoints.provWithPoints
Formalism.MainNotions.HeightShare.AsymptoticRiemannRoch
Formalism.MainNotions.HeightShare.GloballyGeneratedNef
Formalism.MainNotions.HeightShare.KawamataViehwegVanishing
Formalism.MainNotions.HeightShare.ArithmeticHilbertSamuel
Formalism.MainNotions.HeightShare.OhsawaTakegoshiExtension
Formalism.MainNotions.HeightShare.AdmG
Formalism.MainNotions.HeightShare.ShareGeneral
Formalism.MainNotions.HeightShare.LData.del
Formalism.MainNotions.HeightShare.inter1
Formalism.MainNotions.HeightShare.hilbert_samuel_of_hypotheses
UpperTheory.FinalTheorems.everyCharacter
UpperTheory.GalStar.Row0b
UpperTheory.Gal.Int.galoisLocalGlobalStrong_recParameter
UpperTheory.LiteratureTheorems.OpenLiteratureStatements
""".split()

PATTERN = re.compile(
    r"(Degenerate|degenerate|Junk|junk|Dummy|dummy|Trivial(?!ity)|\.triv\b|anyGeometry|"
    r"emptyPairs|provisional|Provisional|provWith|Inhab)"
)


def load(path):
    nodes = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 4 or p[0] != "N":
                continue
            nodes[p[1]] = (p[2], p[3], p[4:])
    return nodes


def main():
    gpath = sys.argv[1]
    targets = DEFAULT_TARGETS
    if len(sys.argv) > 2:
        targets = [t for t in open(sys.argv[2]).read().split() if t]
    nodes = load(gpath)
    P = set(nodes)
    print(f"project constants in cone of {ROOT}: {len(P)}")
    print("kinds:", dict(collections.Counter(v[0] for v in nodes.values())))
    # forward edges restricted to project constants
    fwd = {n: [u for u in v[2] if u in P] for n, v in nodes.items()}
    rev = collections.defaultdict(list)
    for n, us in fwd.items():
        for u in us:
            rev[u].append(n)
    # BFS from root
    par = {ROOT: None}
    dq = collections.deque([ROOT])
    while dq:
        x = dq.popleft()
        for u in fwd.get(x, ()):
            if u not in par:
                par[u] = x
                dq.append(u)
    unreached = P - set(par)
    print(f"reachable from root via project edges: {len(par)}; via non-project only: {len(unreached)}")

    def path(t):
        out = []
        while t is not None:
            out.append(t)
            t = par.get(t)
        return list(reversed(out))

    def consumers(t):
        seen = {t}
        dq = collections.deque([t])
        while dq:
            x = dq.popleft()
            for r in rev.get(x, ()):
                if r not in seen:
                    seen.add(r)
                    dq.append(r)
        seen.discard(t)
        return seen

    spine = set(path("UpperTheory.FinalTheorems.everyCharacter")) if "UpperTheory.FinalTheorems.everyCharacter" in par else set()
    print("\n== targets ==")
    for t in targets:
        if t not in P:
            print(f"\n[{t}] NOT IN CONE")
            continue
        k, m, _ = nodes[t]
        print(f"\n[{t}] IN CONE  kind={k} module={m}")
        if t in par:
            pth = path(t)
            print(f"  shortest proof path ({len(pth)-1} edges):")
            for x in pth:
                print(f"    {x}   [{nodes[x][0]}]")
        dr = sorted(rev.get(t, ()))
        print(f"  direct in-cone referrers ({len(dr)}):")
        for r in dr[:60]:
            print(f"    {r}   [{nodes[r][0]}] {nodes[r][1]}")
        if len(dr) > 60:
            print(f"    ... {len(dr)-60} more")
        c = consumers(t)
        thm = sum(1 for x in c if nodes[x][0] == "thm")
        print(f"  transitive in-cone consumers: {len(c)} ({thm} theorems)")

    print("\n== name-pattern discovery (in cone) ==")
    hits = sorted(n for n in P if PATTERN.search(n) and "._" not in n and ".match_" not in n)
    print(f"{len(hits)} hits")
    for n in hits:
        print(f"  {n}   [{nodes[n][0]}] {nodes[n][1]}  direct-referrers={len(rev.get(n, ()))}")


if __name__ == "__main__":
    main()
