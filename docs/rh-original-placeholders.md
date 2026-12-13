# Original RH: empty comparison certificates

**Finding:** two actual comparison obligations in the pinned original archive
are vacuous. This is a proof of local vacuity, not a proof of a false terminal
inference. The condensed rewrite is not covered by this witness.

Run `python rh_placeholder_witness.py --git original.git` to reproduce from
the pinned commit, or point `--snapshot` at an independently obtained tree.
The checker verifies Git blob identities and explicit source-reference paths,
not elaborated kernel dependencies. An optional exact-import Lean witness is
in `examples/rh-original-placeholders/Witness.lean`; it has not been replayed.

## Proof of vacuity

At original commit [dfb571f](https://github.com/homeowmorphism/riemann-hypothesis-original/tree/dfb571ff830b527224f1af09b00c7cccfc3b7ab3):

- `TiedGal.lean:17` declares `LPTiedPlaceholder D` with no fields.
- `LiftToGlobalDescentData.lean:10` declares `NTiedGPlaceholder D` with no
  fields. Its descent constructor ignores its sole input.
- `RingSpecNormalisedCharacterEq.lean:73–80` declares `LpCmpAlt` and
  `CgCmpAlt` whose consequents are respectively nonemptiness of these types.
  The third field of the combined record, `pht : PhtCmp`, is different.
- Each fieldless structure is inhabited by its empty constructor. Thus the
  two quantified implications hold without any comparison hypothesis:
  `fun _ _ => ⟨⟨⟩⟩` and `fun _ _ _ => ⟨⟨⟩⟩`.
- `ArchimedeanLocalLanglandsCompatibility.lean:13–18` uses precisely these
  terms. Its introduced hypotheses `hLoc` and `hAut` do not occur in
  its proof body; the actual `PhtCmp` result is supplied separately.

The result is even stronger than a suspicious name or a successful build:
the two certificates cannot encode distinguishing information about the
inputs because each type has exactly one constructor and no fields.

## Downstream propagation

The manifest records three explicit source-reference chains from
`riemannHypothesis` to the comparison producer and each first consumer.
The bundle builder passes the actual local Langlands hypothesis into the
base-lattice construction, then passes `hA.lp` and `hA.cg` through
`nonempty_allL_of_archCmp` and `nAllC_withLoc_alt`.

- `GalTiedWithLoc.lean:18–38`: introduces `hLp`, never uses it, creates
  a fresh empty certificate. Hecke data and row compatibility are established
  from other objects, so this does not establish that those fields are false.
- `NTiedLocTiedOfBuilt.lean:15–18`: introduces `hcg` and `b`, never
  uses them, creates a fresh empty certificate and invokes `locTied_any`.
  The latter obtains genuine local relations from fields already in `D'`.
- The combined construction fills other fields with separately supplied data.
  Showing those fields are unsupported would require another counterexample.

An external [published proof-export dependency report](https://github.com/ArtificialZeng/Riemann-hypothesis-Auditing/blob/031e422e9d525df83ec160142e9d8fba51159b9f/evidence/depgraph/query/depquery_report.txt)
reports 3,856 dependents of `LPTiedPlaceholder` and 3,828 of
`NTiedGPlaceholder`, including the terminal theorem. These counts have not
been independently reproduced here. Even proof-term reachability alone is
not mathematical indispensability.

**Required next evidence for invalidity:** a concrete nonvacuous obligation
needed by the final inequality for which an actual consumer extracts
unsupported information from the empty certificates or another defective
construction. The verified consumers instead discard the empty arguments.
Neither failure of an intended stronger comparison contract nor an empty
certificate by itself proves that Mathlib's RH proposition was derived
invalidly.
