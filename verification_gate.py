#!/usr/bin/env python3
"""Evidence ledger for proof assurance; no inference of theorem truth from a status."""
import argparse
import hashlib
import json
from pathlib import Path
import re

# The groups are audit-policy levels, not a new definition of formal proof.
CHECKS = {
    "compilation": ("Successful compilation", "Completed build, exact checkout and toolchain; not a skipped job or cache receipt."),
    "statement_equivalence": ("Equivalence to the independently frozen statement", "Exact terminal type compared with the authentic reference and pinned definition closure."),
    "standard_axioms": ("Standard axioms only", "Full proof-root axiom closure checked against the auditor's allowlist."),
    "independent_kernel": ("Independent kernel verification", "Successful root-bound replay by a separately implemented kernel, with identified version and input."),
    "verifier_independence": ("Verifier and reference independence", "Reviewer-controlled reference, dependencies, comparator and replay environment; candidate cannot alter the decision procedure."),
    "dependency_closure": ("Complete theorem-root dependency audit", "All reachable type, proof-value and metadata edges accounted for, with no truncated or missing nodes."),
    "adversarial_controls": ("Resistance to semantic substitutions", "Negative and positive controls run through the exact verification pipeline, including statement comparison, not a different checker."),
    "candidate_adjudication": ("Consequential candidate adjudication", "Every in-scope root-reachable candidate has a documented disposition, distinguishing local mismatch from a terminal proof defect."),
    "human_readable": ("Complete human-readable mathematical proof", "Central implications and cited results independently mapped to mathematical explanations."),
    "human_review": ("Comprehensive human review", "Documented expert review with explicit coverage and unresolved obligations."),
    "distributed_audit": ("Distributed human audit", "Independent reviewer assignments, coverage and closure of outstanding review obligations."),
}
GROUPS = {
    "formal": tuple(CHECKS)[:5],
    "adversarial": tuple(CHECKS)[:8],
    "human": tuple(CHECKS)[8:],
}
REPORTED = {"pass", "fail", "configured", "skipped", "pending", "incomplete", "unknown"}
PIN_FIELDS = ("repository", "commit", "project", "root", "toolchain", "reference_commit", "reference_statement")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate_pin(pin):
    if not isinstance(pin, dict) or set(pin) != set(PIN_FIELDS) or not all(nonempty(pin[k]) for k in PIN_FIELDS):
        raise ValueError("complete target/reference pin required")
    for k in ("commit", "reference_commit"):
        if not re.fullmatch(r"[0-9a-f]{40}", pin[k]):
            raise ValueError(f"invalid {k}")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", pin["repository"]):
        raise ValueError("invalid repository")
    if Path(pin["project"]).is_absolute() or ".." in Path(pin["project"]).parts:
        raise ValueError("invalid project path")
    return pin


def artifact_digest(directory, relative):
    if not nonempty(relative) or Path(relative).is_absolute():
        raise ValueError("relative evidence artifact required")
    directory = Path(directory).resolve()
    artifact = (directory / relative).resolve()
    if not artifact.is_relative_to(directory) or not artifact.is_file():
        raise ValueError("missing or out-of-scope evidence artifact")
    with artifact.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()



def inspect_ci_step(entry, pin, directory):
    """Extract a reported step result; a job conclusion is not a step receipt."""
    if artifact_digest(directory, entry.get("artifact")) != entry.get("sha256"):
        raise ValueError("CI evidence digest mismatch")
    job = json.loads((Path(directory) / entry["artifact"]).read_text(encoding="utf-8"))
    if job.get("head_sha") != pin["commit"] or job.get("html_url") != entry.get("source"):
        raise ValueError("CI target mismatch")
    if not job["html_url"].startswith("https://github.com/" + pin["repository"] + "/actions/"):
        raise ValueError("CI repository mismatch")
    matches = [s for s in job["steps"] if s.get("name") == entry.get("step")]
    if len(matches) != 1:
        raise ValueError("missing or ambiguous CI step")
    step = matches[0]
    outcome = ({"success": "pass", "failure": "fail", "skipped": "skipped"}.get(step.get("conclusion"), "unknown")
               if step.get("status") == "completed" else "pending")
    return {"outcome": outcome, "source": job["html_url"],
            "scope": f"Pinned job {job['id']}, step {step['number']}",
            "note": f"Job conclusion {job.get('conclusion')}; {step['name']} step {step.get('conclusion')}. "
                    + entry.get("note", "")}


def check_review(review, pin, criterion, directory):
    # The ledger is authored by trusted reviewers, not the proof candidate.
    # A hash binds bytes; it does not authenticate the reviewer or validate the
    # mathematical interpretation of those bytes.
    if review.get("pin") != pin or review.get("criterion") != criterion:
        raise ValueError("review target or criterion mismatch")
    if review.get("outcome") not in ("pass", "fail"):
        raise ValueError("review must adjudicate pass or fail")
    if not all(nonempty(review.get(k)) for k in ("reviewer", "method", "scope", "rationale")):
        raise ValueError("reviewer, method, scope and rationale required")
    if review.get("independent_of_candidate") is not True:
        raise ValueError("independent reviewer attestation required")
    if artifact_digest(directory, review.get("artifact")) != review.get("sha256"):
        raise ValueError("evidence digest mismatch")
    return review["outcome"]


def evaluate(ledger, directory):
    if ledger.get("schema_version") != 1:
        raise ValueError("unsupported evidence ledger version")
    pin = validate_pin(ledger["pin"])
    records = ledger.get("checks", {})
    if not isinstance(records, dict) or set(records) - set(CHECKS):
        raise ValueError("unknown verification criterion")
    rows = {}
    for key, (label, requirement) in CHECKS.items():
        record = records.get(key, {})
        if not isinstance(record, dict) or set(record) - {"reported", "reported_ci", "reviews", "notes"}:
            raise ValueError("invalid criterion record")
        reports = record.get("reported", [])
        reviews = record.get("reviews", [])
        ci_entries = record.get("reported_ci", [])
        if not isinstance(reports, list) or not isinstance(reviews, list) or not isinstance(ci_entries, list):
            raise ValueError("reported and reviews must be lists")
        reports = [*reports, *(inspect_ci_step(e, pin, directory) for e in ci_entries)]
        for entry in reports:
            if (entry.get("outcome") not in REPORTED or
                    not all(nonempty(entry.get(k)) for k in ("source", "scope", "note"))):
                raise ValueError("invalid reported result")
        outcomes = {check_review(r, pin, key, directory) for r in reviews}
        status = ("conflict" if len(outcomes) > 1 else next(iter(outcomes), "unknown"))
        rows[key] = {"label": label, "requirement": requirement,
                     "reported": reports, "reviewed_status": status,
                     "reviews": reviews, "notes": record.get("notes", "")}
    levels = {}
    for group, keys in GROUPS.items():
        statuses = [rows[k]["reviewed_status"] for k in keys]
        levels[group] = ("fail" if "fail" in statuses else
                         "unknown" if any(s in ("unknown", "conflict") for s in statuses) else "pass")
    return {"pin": pin, "checks": rows, "assurance_levels": levels,
            "proof_validity": "not_determined_by_ledger",
            "note": "An unknown or failed audit criterion is not a mathematical disproof. A pass is scoped to the reviewed evidence; human review is a separate assurance level."}


def safe_cell(value):
    return str(value).replace("|", r"\|").replace("\n", " ")


def render(result):
    pin = result["pin"]
    lines = [f"# Verification evidence: {pin['repository']} / {pin['root']}", "",
             f"Revision: `{pin['commit']}`; reference: `{pin['reference_statement']}` @ `{pin['reference_commit']}`.", "",
             "| Verification requirement | Reported / observed | Independently reviewed |",
             "|---|---|---|"]
    for row in result["checks"].values():
        reported = "; ".join(f"{r['outcome']}: {r['note']} ({r['source']})" for r in row["reported"]) or "not recorded"
        lines.append(f"| {row['label']} | {safe_cell(reported)} | {row['reviewed_status'].upper()} |")
    lines += ["", "## Assurance levels", ""]
    lines += [f"- {k}: **{v.upper()}**" for k, v in result["assurance_levels"].items()]
    lines += ["", result["note"], "", "## Outstanding evidence", ""]
    lines += [f"- {r['label']} ({r['reviewed_status']}): {r['requirement']} {r['notes']}"
              for r in result["checks"].values() if r["reviewed_status"] != "pass"]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--json", action="store_true", help="emit machine-readable report")
    parser.add_argument("--require", choices=tuple(GROUPS), help="fail closed for a specified assurance level")
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.ledger.read_text(encoding="utf-8")), args.ledger.parent)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2) if args.json else render(result), end="\n" if args.json else "")
    if args.require:
        return {"pass": 0, "fail": 1, "unknown": 2}[result["assurance_levels"][args.require]]
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
