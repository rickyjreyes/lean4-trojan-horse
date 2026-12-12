"""Forward trace, source level: every file that mentions each audited construction
(outside its defining file), with line numbers.
usage: python3 -I consumers.py <checkout>/src"""
import sys, re, os
from pathlib import Path
src = Path(sys.argv[1])
targets = {
  "geoDegenerate": "Formalism/LocalToGlobal/LatticeGeometry/Inhabited.lean",
  "geoDegenerateNoTau": "Formalism/LocalToGlobal/LatticeGeometry/Inhabited.lean",
  "divXFl": "Formalism/LocalToGlobal/LatticeGeometry/Inhabited.lean",
  "famFlJ": "Formalism/LocalToGlobal/LatticeGeometry/GeoTiedP.lean",
  "graft": "Development/AbelianVarietyTheory/Definitions/AutomorphicMembership/GeoTiedPGraft.lean",
  "geoOver_stages": "Development/AbelianVarietyTheory/Proofs/IwasawaDecomposition/TupPinsOfMuIsW.lean",
  "exists_divT": "Development/AbelianVarietyTheory/Proofs/IwasawaDecomposition/TupPinsOfMuIsW.lean",
  "divEx_prov": "Development/AbelianVarietyTheory/Proofs/IwasawaDecomposition/TupPinsOfMuIsW.lean",
  "divEx_of_ox": "Development/AbelianVarietyTheory/Proofs/IwasawaDecomposition/TupPinsOfMuIsW.lean",
  "anyGeometry": "Development/AbelianVarietyTheory/Definitions/AutomorphicMembership/OverIx.lean",
}
pats = {t: re.compile(r'(?<![\w.])(?:[\w.]*\.)?' + re.escape(t) + r'(?![\w\'₀-₉])') for t in targets}
hits = {t: [] for t in targets}
for dp, _, fs in os.walk(src):
    for fn in fs:
        if not fn.endswith(".lean") or fn == "Challenge.lean": continue
        p = Path(dp) / fn
        rel = str(p.relative_to(src))
        try: txt = p.read_text(encoding="utf-8")
        except Exception: continue
        if not any(t in txt for t in targets): continue
        for i, line in enumerate(txt.splitlines(), 1):
            for t, pat in pats.items():
                if t in line and pat.search(line) and rel != targets[t]:
                    hits[t].append((rel, i, line.strip()[:200]))
for t, hs in hits.items():
    files = sorted({h[0] for h in hs})
    print(f"\n== {t}: {len(hs)} lines in {len(files)} files (excluding its defining file)")
    for rel, i, l in hs: print(f"  {rel}:{i}: {l}")
