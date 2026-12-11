# Controlled mathematical ablation

Reuse a successful baseline build receipt only for the exact source commit, pinned toolchain, dependency lock and build configuration. Work in an isolated disposable checkout without credentials. Freeze independent intended contracts before edits.

For each candidate, preserve the original source, record a minimal patch and its SHA-256, and rebuild the affected project including downstream targets. Record actual logs, environment fingerprints, theorem contracts, elaborated dependency closures and transitive axiom audits. Distinguish compiler errors from infrastructure failures (unknown). Do not automatically delete flagged declarations or weaken claims.

Run `python ablation.py receipts.json` on independently checked receipts. Each receipt includes id, baseline_commit, baseline_build, patch_sha256, environment_match, post_build, contract, dependency_audit, trust_audit. Pass/fail/unknown values describe evidence, not guesses. The classifier does not itself execute or authenticate the receipts.

Build-sensitive does not establish mathematical necessity; removal_verified means the supplied checks passed, not that AI authored the original or that all defects were removed. Compare proof-only changes separately from statement repairs. Preserve negative results.

For accuracy measurement, freeze labeled defective and legitimate cases independently of detector output, including held-out real examples and deliberate mutations that compile. Report TP, FP, FN, TN and unknowns per mechanism; do not use ablation outcomes alone as ground truth.

Next implementation gate: isolated replay runner, scanner candidate-to-patch mapping, authenticated receipt generation, and held-out end-to-end Lean fixtures. No automatic source remediation or external builds are performed by this initial classifier.
