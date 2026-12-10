#!/usr/bin/env python3
"""Validate theorem-rooted Lean audit streams and construct evidence paths."""
import argparse
from collections import Counter, deque
import json
from pathlib import Path

STANDARD = {"propext", "Classical.choice", "Quot.sound"}
PREFIX = "TROJAN_JSON "
EDGE_KEYS = ("type_dependencies", "value_dependencies", "metadata_dependencies")


def analyze(lines, approved=STANDARD):
    reports = []
    contracts = []
    counterexamples = []
    root_counterexamples = []
    certificates = []
    active = None
    for raw in lines:
        if not raw.startswith(PREFIX):
            continue
        row = json.loads(raw[len(PREFIX):])
        event = row["event"]
        if event in ("certified_counterexample","certified_bridge"):
            certificates.append(row)
            continue
        if event == "root_counterexample":
            root_counterexamples.append(row)
            continue
        if event == "counterexample":
            counterexamples.append(row)
            continue
        if event == "contract":
            contracts.append(row)
            continue
        if event == "start":
            if active is not None:
                raise ValueError("unfinished preceding audit")
            active = dict(root=row["root"], statement=row.get("statement"), nodes={}, findings=[], issues=[])
            continue
        if active is None:
            raise ValueError("event outside audit")
        if event == "node":
            name = row["declaration"]
            if name in active["nodes"]:
                raise ValueError("duplicate node")
            active["nodes"][name] = row
        elif event == "finding":
            active["findings"].append(row)
        elif event in ("missing", "analysis_error"):
            active["issues"].append(row)
        elif event == "end":
            if row["root"] != active["root"]:
                raise ValueError("root mismatch")
            active["receipt"] = row
            reports.append(finish(active, approved))
            active = None
        else:
            raise ValueError("unknown event")
    if active is not None or not reports:
        raise ValueError("missing completed audit")
    certificate_evidence=[]
    for c in certificates:
        matches=[r for r in reports if r["root"]==c["certificate"]]
        if len(matches)!=1:raise ValueError("missing or nonunique certificate audit")
        r=matches[0]
        root_reachable=c["root"] in r["nodes"] and c["root"]!=c["certificate"]
        if c["event"]=="certified_bridge":
            root_reachable=root_reachable and c["bridge"] in r["nodes"]
        trust_flags=[n for n,v in r["nodes"].items() if v.get("unsafe") or v.get("partial")]
        certificate_evidence.append({**c,"root_reachable":root_reachable,
                                     "trust_flags":trust_flags,
                                     "analysis_complete":r["analysis_complete"],
                                     "unapproved_axioms":r["unapproved_axioms"],
                                     "verdict":"certificate_dependency_policy_pass" if root_reachable
                                     and r["analysis_complete"] and not r["unapproved_axioms"] and not trust_flags
                                     else "certificate_review_required",
                                     "independent_semantic_correspondence":"not_established"})
    return {"reports": reports, "contracts": contracts, "counterexamples": counterexamples,
            "root_counterexamples": root_counterexamples,
            "certificates":certificate_evidence,
            "independent_kernel_replay": "not_performed",
            "mathematical_correspondence": "not_established"}


def finish(report, approved):
    root, nodes = report["root"], report["nodes"]
    if root not in nodes:
        raise ValueError("root missing")
    parent = {root: None}
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node not in nodes:
            continue
        for kind in EDGE_KEYS:
            for dep in nodes[node][kind]:
                if dep not in parent:
                    parent[dep] = (node, kind)
                    queue.append(dep)

    def path(n):
        if n not in parent:
            raise ValueError("unreachable finding")
        steps = []
        while parent[n] is not None:
            p, kind = parent[n]
            steps.append({"from": p, "to": n, "edge": kind})
            n = p
        return list(reversed(steps))

    for f in report["findings"]:
        f["dependency_path"] = path(f["declaration"])
    missing = sorted(set(parent) - set(nodes))
    extra = sorted(set(nodes) - set(parent))
    axioms = sorted(n for n in nodes if nodes[n]["kind"] == "axiom")
    unapproved = sorted(set(axioms) - set(approved))
    receipt = report["receipt"]
    complete = (not receipt.get("truncated", False) and not missing and not extra and not report["issues"]
                and receipt["visited"] == len(parent)
                and receipt["analysis_errors"] == 0)
    return dict(report, graph_complete=not receipt.get("truncated", False) and not missing and not extra and receipt["visited"] == len(parent),
                analysis_complete=complete, missing_nodes=missing, unreachable_nodes=extra,
                axiom_dependencies=axioms, unapproved_axioms=unapproved,
                unapproved_axiom_paths={n: path(n) for n in unapproved},
                candidate_counts=dict(Counter(f["rule"] for f in report["findings"])),
                axiom_policy="pass" if complete and not unapproved else "fail" if unapproved else "unknown",
                confirmed_headline_defects=None,
                verdict="review_required" if complete else "incomplete")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("log", type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--allow-axiom", action="append", default=[])
    a = p.parse_args()
    with a.log.open(encoding="utf-8") as f:
        r = analyze(f, STANDARD | set(a.allow_axiom))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if all(x["analysis_complete"] for x in r["reports"]) else 2

if __name__ == "__main__":
    raise SystemExit(main())
