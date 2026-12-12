#!/bin/bash
export PATH=${S:?set S to the work dir}/lean-4.33.1-linux/bin:$PATH
export LEAN_PATH="$(cd ${S:?set S to the work dir}/witness && /root/.elan/bin/lake env printenv LEAN_PATH):${S:?set S to the work dir}/rh-original/.lake/build/lib/lean"
cd ${S:?set S to the work dir}/walk
date -u
time ${R:?set R to reports/alpoge-rh-audit}/tools/owalk/.lake/build/bin/owalk ${S:?set S to the work dir}/walk ${S:?set S to the work dir}/rh-original/.lake/build/lib/lean Main riemannHypothesis \
  python3 -I ${R:?set R to reports/alpoge-rh-audit}/tools/fetch_daemon.py ${S:?set S to the work dir}/rh-original ${S:?set S to the work dir}/rhcache/modules.jsonl.gz ${S:?set S to the work dir}/rhcache ${S:?set S to the work dir}/lean-4.33.1-linux/bin/leantar -- \
  Formalism.L2.Geo.geoDegenerate Formalism.L2.Geo.geoDegenerateNoTau Formalism.L2.Geo.divXFl Formalism.L2.Geo.famFlJ \
  GlobalTheory.GeoGraft.graft GlobalTheory.Mem.Top.DivRec.geoOver_stages GlobalTheory.Mem.Top.DivRec.exists_divT \
  GlobalTheory.Mem.Top.DivRec.divEx_prov GlobalTheory.Mem.Top.DivRec.divEx_of_ox GlobalTheory.Mem.Top.Bl.anyGeometry \
  GlobalTheory.Mem.Top.Bl.OX GlobalTheory.Mem.Top.Bl.geoCl GlobalTheory.Mem.Top.Bl.geoOf GlobalTheory.Mem.Top.Bl.DivEx \
  GlobalTheory.Mem.Top.Closing.divEx_geoCl GlobalTheory.Mem.Top.Closing.memberE_closing \
  UpperTheory.FinalTheorems.everyCharacter Formalism.L2.Geo.geoFl_inter Formalism.L2.Geo.geoTiedP_satisfiable \
  Formalism.BasicNotions.DV.Geo.inter Formalism.L2.Geo.padDegenerate GlobalTheory.Mem.SStageInhab.exists_sStage GlobalTheory.Mem.SpectralModel.exists_sStage \
  GlobalTheory.provisionalDivX GlobalTheory.CountConst.emptyPairs GlobalTheory.PrescribedPoints.provWithPoints
echo "exit=$?"
date -u
