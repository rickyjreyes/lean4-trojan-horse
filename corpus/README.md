# External source census

The 11 repositories from the paper are pinned in pinned.json. inventory-batch-1.json and inventory-batch-2.json are GitHub tree metadata receipts: six responses are truncated and are lower bounds. Metadata is not source inspection.

The independent source-audit workflow retrieves each pinned Git object graph without checking out or executing upstream code. corpus_scan.py uses git ls-tree -r rather than the truncated API, checks each regular Lean blob's Git hash, records SHA-256, path, source lines, byte counts, candidate ranges and errors. It emits compressed per-file and per-hit receipts, plus a summary. Shared blobs are counted by tracked path with unique per-repository blob counts separately. Cross-repository deduplication and full historical revision discovery are outstanding.

The scanner implements selected lexical signatures from the paper. S07–S09, alpha-equivalence, hidden aliases, elaborated dependency closure and headline correspondence require additional structural verification. Workflow artifacts are not confirmed available until the jobs actually finish. No external code is executed by this source-only workflow.
