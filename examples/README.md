# Examples

Teaching examples, kept apart from the audit tooling and the evidence base.

| Folder | What it is |
|---|---|
| [`false-proofs/`](false-proofs/README.md) | **Deliberately false or misleading Lean proofs, for illustration only.** Shows the four routes to a "false proof" (axioms/`sorry`, compiler escape hatches, definition poisoning, kernel bugs, of which the last is *not* demonstrated), which check catches each, and seven poisoned "Millennium Prize" statements that pass `lake build`, lean4checker and `#print axioms`. Also shows the poison hidden from the statement audit itself (`Hidden/`, `Gap/`). None of it proves anything. |
