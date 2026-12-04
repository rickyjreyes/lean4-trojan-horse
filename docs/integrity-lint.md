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
