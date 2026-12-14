# Source-bound ProofNet development cases

These cases were selected **after** examining the external labels. They are regression tests for mathematical adjudication, not blind predictions or an accuracy estimate. The generator consumes only the original JSONL, verifies its SHA-256 and 367-item census, and converts three simple theorem binders and conclusions to universally quantified propositions. This is a narrow text transform, not elaborated source equivalence. No corrected JSONL, proof stub, or supplied proof is imported.

| ID | Independent mathematical obligation | What the certificate tests |
|---|---|---|
| 29 | Multiplication on residues, not arbitrary group structures | For n=2 addition supplies a group on the carrier, contradicting the submitted claim. For every n>1 the element zero has no multiplicative inverse. |
| 320 | Every subset of the naturals is open and closed in the standard topology | Bidirectional transport to the original clopen formulation, and a separate direct proof of the contract. |
| 353 | Under the two-direction reading of monotonicity, decreasing maps are allowed | Negation on the real line is a continuous open map, antitone, not order-preserving. This refutes the one-direction original, not the textbook exercise. The full corrected universal theorem is not proved here. |

Reproduce with the commit and original data path in [the pinned receipt](results/proof.json), using Mathlib at 8f9d9cff6bd728b17a24e163c9402775d9e6a365 (v4.28.0). From this repository:

    python proofnet_contracts.py /path/to/proofnet-4.28.jsonl > /path/to/mathlib4/ExternalCases.lean
    cd /path/to/mathlib4
    lake exe cache get
    lake env lean ExternalCases.lean

Inspect the generated propositions and six axiom reports. The external-contracts job saves both. A missing report or failed run is unknown, not a negative finding. Never infer a problem with Lean from a false exercise statement. The authors supplied exercises, not purported proofs.
