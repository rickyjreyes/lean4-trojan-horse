# RH numerical bottlenecks: preliminary investigation notes

Status: **unverified research notes**, not a refutation or a fresh kernel replay.
Target original revision: homeowmorphism/riemann-hypothesis-original@dfb571ff830b527224f1af09b00c7cccfc3b7ab3.
These notes preserve the hypotheses and reported observations from the conversation. Exact source locations, graph membership and numerical witnesses below require independent reproduction; no new execution receipt accompanies this document. Claude's audit is excluded as evidence.

## Geometry contracts
- Inhabited.lean:241–306 and HeightShare.lean:299–310: investigate symmetry, nef positivity and asymptotic Riemann–Roch. Candidate witnesses: inter(lambda,0,0)=6 vs inter(0,lambda,0)=0; negative intersection for weights (0,1); constant section dimension versus positive-degree growth. Verify actual parameter types and all premises before accepting.
- Trace empty surface carriers through x0, reQ, divXFl, graft, exists_divT and divEx_prov. Test HasTrueSurf against the original reference surface type. See existing value-chain audit and proposed SurfaceContractWitness.
- Test PointsLemma against zero pn only for an admissible nonempty instance.
- Reported graph observation: stronger geoOf, HasTrueSurf, PointsLemma, AsymptoticRiemannRoch and GloballyGeneratedNef not reached; reproduce against pinned graph before relying on absence. A missing stronger contract is not an invalid inference.

## Spectral zero-map candidate
ExistsSStageLoc.lean:57 reportedly supplies a provisional zero map. If the final projection P_u were zero and dimension d_u positive, the diagonal kernel K_uu would vanish, and the Hilbert–Schmidt squared distance from identity would equal d_u. A bound <= e0*d_u with e0<1 would then be impossible.
Reported corrective route: satOfDiscreteSeries -> SPack.toNew -> sOf -> puC -> puL -> PoincareSetting.Pu. Verify direct value edges and actual operator identity. Do not infer that the provisional zero map survives replacement.

## Additional candidate checks
- PoincareInHH.lean:185–216: test integrability guard on zero fallback.
- IdBlocks.lean:761–818: verify identity-cell uniqueness, phase cancellation and positivity of Haar volumes and representation dimension before cancellation in c0=V_K*V_N*V_H/dim.
- FamCore.lean:76–82: reported Win_unb and Ix_win conditions exclude empty families at all sufficiently large scales; verify witness construction exists_famP_of_kits and its actual use.
- Reconstruct core_gm and windowInequality_of_artinInputs, then trace the quantitative bound to allChi and rhOfAll.

## Acceptance criteria
Pin exact source blobs; reproduce graph paths with direct value edges; compile witnesses against original declarations; check all premises; distinguish repaired provisional models from actual final inputs. Record negative results and blocked tests. No consequential invalidity of the terminal RH theorem has been established.
