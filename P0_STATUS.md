# P0 implementation status

- #3: optional node budget, explicit truncation receipt, process timeout/retry and
  hashed streaming-to-disk logs. Whole process timeout is not a per-expression
  heartbeat guarantee. Incomplete coverage stays unknown.
- #4: synthetic Lean fixtures and taxonomy matrix. E08/E09 require independent
  contracts; E11–E13 require external provenance/history. E04/E07/E10 use
  proxy signals, not exhaustive detection.
- #5: score hits, misses and unknowns; legitimate tautologies/conditional
  statements serve as controls. These are development fixtures, not a held-out
  benchmark or a measured external false-negative rate.
- #6: existing pinned external audits and candidate adjudication remain the
  baseline. No new external replay performed here.
- #7: root-bound synthetic distinguishing certificate; existing K3 local source
  witness remains separate. No new external headline defect is claimed.

Run python -m unittest discover -s tests -v and the P0 semantic benchmark CI.
All five issues remain open pending the outstanding independent acceptance gates.
