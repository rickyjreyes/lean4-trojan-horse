#!/bin/bash
# Supplementary walks: owalk from each constant that the main walk referenced but could not
# locate (index gap). usage: S=... R=... run_supp.sh roots.tsv outdir
# roots.tsv: <const>\t<candidate module>[;<candidate module>...]
export PATH=${S:?}/lean-4.33.1-linux/bin:$PATH
export LEAN_PATH="$(cd $S/witness && /root/.elan/bin/lake env printenv LEAN_PATH):$S/rh-original/.lake/build/lib/lean"
out=${2:?}; mkdir -p $out
W="Formalism.L2.Geo.geoDegenerate Formalism.L2.Geo.padDegenerate Formalism.L2.Geo.divXFl Formalism.L2.Geo.famFlJ GlobalTheory.GeoGraft.graft GlobalTheory.Mem.Top.Bl.anyGeometry GlobalTheory.Mem.Top.Bl.geoCl GlobalTheory.Mem.Top.Closing.divEx_geoCl Formalism.BasicNotions.DV.Geo.inter Formalism.L2.Geo.algDegenerate GlobalTheory.Mem.SStageInhab.exists_sStage GlobalTheory.Mem.SpectralModel.exists_sStage GlobalTheory.provisionalDivX GlobalTheory.CountConst.emptyPairs GlobalTheory.PrescribedPoints.provWithPoints UpperTheory.Lit.nonempty_hyps_definite_side_of_closed_bound"
n=0
while IFS=$'\t' read -r c mods; do
  n=$((n+1)); ok=0
  for m in ${mods//;/ }; do
    OWALK_GRAPH=$out/g$n.tsv ${R:?}/tools/owalk/.lake/build/bin/owalk $S/walk2 $S/rh-original/.lake/build/lib/lean "$m" "$c" \
      python3 -I $R/tools/fetch_daemon.py $S/rh-original $S/rhcache/modules.jsonl.gz $S/rhcache $S/lean-4.33.1-linux/bin/leantar -- $W \
      > $out/r$n.out 2> $out/r$n.log
    if grep -q "^cone: " $out/r$n.out && ! grep -q "^cone: 0 " $out/r$n.out; then ok=1; echo "$n	$c	$m	ok" >> $out/index.tsv; break; fi
  done
  [ $ok = 1 ] || echo "$n	$c	${mods}	FAILED" >> $out/index.tsv
done < ${1:?}
