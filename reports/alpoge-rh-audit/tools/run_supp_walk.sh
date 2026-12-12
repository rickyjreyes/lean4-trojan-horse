#!/bin/bash
export S=${S:?} R=${R:?}
export PATH=$S/lean-4.33.1-linux/bin:$PATH
export LEAN_PATH="$(cd $S/witness && /root/.elan/bin/lake env printenv LEAN_PATH):$S/rh-original/.lake/build/lib/lean"
export OWALK_KNOWN=$S/walk/cone.tsv OWALK_ROOTS=$S/walk2/roots.txt OWALK_GRAPH=$S/walk2/graph_supp.tsv
cd $S/walk2; date -u
time $R/tools/owalk/.lake/build/bin/owalk $S/walk2 $S/rh-original/.lake/build/lib/lean Main riemannHypothesis \
  python3 -I $R/tools/fetch_daemon.py $S/rh-original $S/rhcache/modules.jsonl.gz $S/rhcache $S/lean-4.33.1-linux/bin/leantar -- \
  Formalism.L2.Geo.geoDegenerate Formalism.L2.Geo.padDegenerate Formalism.L2.Geo.algDegenerate Formalism.BasicNotions.DV.Geo.inter GlobalTheory.Mem.Top.Bl.anyGeometry \
  UpperTheory.Lit.nonempty_hyps_definite_side_of_closed_bound GlobalTheory.Mem.Top.DivRec.geoOver_stages
echo exit=$?; date -u
