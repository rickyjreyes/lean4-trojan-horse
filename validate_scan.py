#!/usr/bin/env python3
"""Replay a source-integrity report against pinned Git blobs; never execute Lean."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
import tempfile

# These are structural mechanisms, not counts of invalid mathematical proofs.
FAMILIES = {
    "E01": "tautology_or_constant", "E02": "conclusion_as_assumption",
    "E03": "axiom_or_admission", "E04": "possible_circular_reference",
    "E05": "vacuous_premise", "E09": "degenerate_model",
    "E10": "possibly_unused_premise", "E11": "trust_mechanism",
    "V01": "conclusion_as_assumption", "V02": "reflexive_statement",
    "V03": "possibly_unused_premise", "V04": "target_derived_scalar",
    "V05": "model_field_absorption", "V06": "target_derived_scalar",
    "V07": "reflexive_predicate", "V08": "conclusion_as_assumption", "V09": "tautology_or_constant",
}


def rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def family(signature):
    return FAMILIES.get(signature.split("_", 1)[0], "other")


def summarize(directory):
    """Check report consistency and aggregate candidate sites, not proof failures."""
    directory = Path(directory)
    summary = json.loads((directory / "summary.json").read_text())
    issues = []
    paths = {}
    counts = Counter()
    families = Counter()
    sites = set()
    family_sites = set()
    scanned = []
    for row in rows(directory / "inventory.jsonl.gz"):
        path = row["path"]
        if path in paths:
            issues.append("duplicate inventory path: " + path)
        paths[path] = row
        if row["status"] == "scanned":
            scanned.append(row)
            if not re.fullmatch(r"[0-9a-f]{40}", row["blob"]) or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
                issues.append("invalid blob digest: " + path)
    for hit in rows(directory / "candidates.jsonl.gz"):
        path = hit["path"]
        record = paths.get(path)
        if (not record or record["status"] != "scanned" or record["blob"] != hit["blob"]
                or not 1 <= hit["line"] <= hit["end_line"] <= record["lines"]
                or hit["column"] < 1):
            issues.append("invalid finding provenance: " + path)
        signature = hit["signature"]
        counts[signature] += 1
        f = family(signature)
        families[f] += 1
        # Unqualified declaration names can repeat; label these as file/name groups.
        site = (path, hit.get("declaration") or ("line", hit["line"]))
        sites.add(site)
        family_sites.add((f, site))
    expected = dict(tracked_lean_paths=len(paths), scanned_paths=len(scanned),
                    unique_scanned_blobs=len({r["blob"] for r in scanned}),
                    lines=sum(r["lines"] for r in scanned), bytes=sum(r["bytes"] for r in scanned),
                    candidate_counts=dict(counts))
    for field, value in expected.items():
        if summary.get(field) != value:
            issues.append("summary mismatch: " + field)
    complete = len(scanned) == len(paths) and not summary.get("errors")
    if summary.get("complete_regular_source_scan") != complete:
        issues.append("coverage mismatch")
    if not isinstance(summary.get("repository"), str) or not summary["repository"].strip() or not re.fullmatch(r"[0-9a-f]{40}", summary.get("commit", "")):
        issues.append("missing pinned repository/commit")
    return dict(repository=summary.get("repository"), commit=summary.get("commit"),
                ai_provenance=summary.get("ai_provenance"),
                total_repository_lean_paths=summary.get("total_repository_lean_paths"),
                out_of_scope_lean_paths=summary.get("out_of_scope_lean_paths"),
                coverage=expected, candidate_hits=sum(counts.values()),
                candidate_family_counts=dict(families),
                candidate_file_name_groups=len(sites),
                candidate_family_file_name_groups=dict(Counter(f for f, _ in family_sites)),
                report_consistent=not issues, scan_complete=complete,
                issues=issues, independent_source_replay="not_performed",
                verdict="incomplete" if issues or not complete else
                "review_required" if counts else "no_candidates_not_certified",
                mathematical_validity="not_established",
                confirmed_invalid_proofs=None)


def digest_rows(path):
    # Compare canonical rows, independent of gzip timestamps/JSON whitespace.
    h = hashlib.sha256()
    for row in rows(path):
        h.update((json.dumps(row, sort_keys=True, ensure_ascii=True) + "\n").encode())
    return h.hexdigest()


def replay(root, directory, commit, repository):
    """Rescan the exact commit and compare both complete streams."""
    import corpus_scan
    import integrity_lint
    directory = Path(directory)
    report = summarize(directory)
    if (report["commit"], report["repository"]) != (commit, repository):
        report["issues"].append("requested repository/commit differs from report")
    target = None
    if report["ai_provenance"] is not None:
        from ai_scope import target_for
        target = target_for(repository, commit)
        if target != report["ai_provenance"]:
            report["issues"].append("AI provenance registry mismatch")
    if not report["issues"]:
        with tempfile.TemporaryDirectory() as temp:
            previous = corpus_scan.candidates
            try:
                corpus_scan.candidates = integrity_lint.candidates
                result = corpus_scan.run(Path(root), commit, Path(temp), repository, ai_target=target)
            finally:
                corpus_scan.candidates = previous
            replay_summary = json.loads((Path(temp) / "summary.json").read_text())
            for field in ("total_repository_lean_paths","out_of_scope_lean_paths"):
                if replay_summary.get(field) != report[field]:
                    report["issues"].append("replay mismatch: " + field)
            for filename in ("inventory.jsonl.gz", "candidates.jsonl.gz"):
                if digest_rows(directory / filename) != digest_rows(Path(temp) / filename):
                    report["issues"].append("replay mismatch: " + filename)
            if result:
                report["issues"].append("replayed scan incomplete")
    report["independent_source_replay"] = "pass" if not report["issues"] else "fail"
    if report["issues"]:
        report["verdict"] = "incomplete"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("commit")
    parser.add_argument("directory", type=Path)
    parser.add_argument("--repository", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.commit):
        parser.error("full SHA required")
    report = replay(args.root, args.directory, args.commit, args.repository)
    (args.directory / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 2 if report["verdict"] == "incomplete" else 0


if __name__ == "__main__":
    raise SystemExit(main())
