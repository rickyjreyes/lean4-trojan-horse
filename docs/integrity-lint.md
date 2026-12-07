# Compile-independent integrity lint

The primary workflow for rapid screening is now source-only. No Lean installation, Lake build, upstream scripts or proof compilation is required. Assume upstream compilation for triage, without treating that assumption as independent certification.

Run on a bare or ordinary pinned Git repository:
```sh
python integrity_lint.py upstream.git COMMIT results --repository owner/repo
python headline_lint.py upstream.git owner/repo COMMIT results
```

The first scans every regular tracked Lean blob. The second prioritizes registered headline solution projects and emits per-group counts and textual root-declaration matches, excluding challenge stubs. Shared project scopes can overlap; do not sum per-group hits as unique findings. For condensed RH, the headline scope is the terminal statement files only, not the full proof; the full-corpus linter scans the remaining source.

Detectors examine delimiter-depth declaration headers, explicit same-conclusion premises, identity implications, direct self references, simple same-file alias cycles and aliases to constant or reflexive predicates, constant fields, false/empty premises, explicit admissions, trust mechanisms and textual non-use of premises. They are deliberately conservative syntax-based checks, not a full Lean parser, cross-file name resolver or mathematical equivalence decider. Textual non-use may be legitimate due to implicit elaboration or tactics. An alias cycle may be an artifact of namespace shadowing; ordinary recursion is not proof circularity. Findings remain candidates pending mathematical adjudication. A successful scan does not certify the proof. The separate Lean-native checker is optional for ambiguous dependency resolution; its execution is not a prerequisite for linting.

GitHub Actions: **Parallel source integrity linter** (all pinned corpora, source-only RH mirror substituted for the annotation archive), **Headline proof source linter** (14 named target groups across 3 repositories). Failures and omissions are reported, not treated as clean passes.

## Semantic-validation screening and reproducible counts

The source validator now adds eight mechanism detectors:

| Rule | Trigger | Interpretation |
|---|---|---|
| V01 | An earlier premise repeats the final goal in an implication chain | Conclusion already available |
| V02 | Compound expression on both sides of equality, equivalence or non-strict order | Syntactically reflexive goal |
| V03 | Named underscored introduced argument never subsequently mentioned | Possible discarded premise |
| V04 | Case split and a log-exp rewrite in the same declaration | Inspect whether the scalar was assigned from the desired bound |
| V05 | Record update transfers a field's previous value into another field and resets it | Possible model normalization/weakening |
| V06 | Implication in a definition and exponential equality | Possible target-derived scalar convention |
| V07 | Compound reflexive predicate, including universal or lambda binders | Possible degenerate specification |
| V08 | Nested or grouped premise exactly repeats the conclusion | Conclusion already available |

The first scan writes `validation.json` with coverage, raw rule hits, mechanism
families, and unique file/declaration-name groups (not necessarily distinct
qualified declarations). A single site may have multiple rules and families.
The report-consistency check does not authenticate source. To verify the results
against Git, replay the scan:

```sh
python validate_scan.py upstream.git COMMIT results --repository owner/repo
```

Replay recomputes inventory and finding streams from the pinned commit, compares
canonical record digests, and rejects altered evidence or missing coverage.
It uses the same detector implementation; it verifies reproducibility, not
detector correctness. A report with no candidates is `no_candidates_not_certified`,
one with candidates is `review_required`, and one with incomplete coverage or
inconsistent evidence is `incomplete`. Exit 2 means the replay did not verify
the report; exit 0 is not a proof-validity certificate.

A reflexive or assumption-repeating theorem can be entirely correct and useful
as a lemma. A model normalization can preserve a quantity exactly. To establish
a consequential defect, trace the candidate to the actual headline theorem,
write an independent intended specification, and demonstrate that the formal
statement fails to imply it (for example, via a countermodel). See the optional
Lean-native audit commands and `semantic_report.py` for dependency and contract
evidence. No source-only report asserts mathematical invalidity or absence of
defects. The report deliberately leaves confirmed-invalid-proof counts null.

## Primary cohort: documented AI-generated Lean

The default hosted source workflow uses `corpus/ai-targets.json`, not the
historical ecosystem-wide corpus. Every entry pins the upstream revision,
source directory scope, reported model and exact provenance-document blob(s).
The scanner refuses repositories/revisions outside that registry when invoked
with `--ai-only`, verifies provenance blob identities against the Git commit,
excludes challenge stubs and tooling, and reports excluded Lean path counts.

```sh
python integrity_lint.py upstream.git COMMIT results --repository owner/repo --ai-only
python validate_scan.py upstream.git COMMIT results --repository owner/repo
```

This cohort measures reported AI-generated source, not whether every individual
line was written by a model. Human/AI collaborations, human-maintained derivatives,
controls and repositories with unconfirmed Lean authorship are not pooled with
the primary cohort. The two Claude GRH editions are related and must not be
treated as independent mathematical proofs. ATLAS is autoformalization rather
than necessarily novel mathematical discovery. Keep these distinctions in
cross-repository analysis. The six targeted patterns from the original
Alpöge/Claude mirror are historical collaborative-source findings, not primary
AI-authored-cohort counts. The unfiltered scanner remains available for a
separately labeled comparison.
