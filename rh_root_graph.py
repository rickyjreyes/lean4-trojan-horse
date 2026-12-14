#!/usr/bin/env python3
"""Verify a complete elaborated closure and report suspect-declaration paths.

Not an independent kernel replay. A path records syntactic use, not falsity,
essentiality, or the failure of an intended mathematical contract.
"""
import argparse
from collections import deque
import gzip
import hashlib
import json
from pathlib import Path

ROOT = "riemannHypothesis"
PIN = "f9db1db38bef7363accb37c41074459f41900a96"
PREFIX = "RH_GRAPH "
EDGES = ("value", "type", "metadata")
STANDARD = {"propext", "Classical.choice", "Quot.sound"}
HAS_BODY = {"theorem", "definition", "opaque"}
KINDS = HAS_BODY | {"axiom", "quotient", "inductive", "constructor", "recursor"}
TARGETS = (
    "New.grh",
    "New.Data.integral_forms_long",
    "New.Data.heightLe_liftDeterminant_ratio",
    "New.Data.heightLe_chainDeterminant_one_div",
    "New.exists_isRegularFamily",
    "New.Selmer.exists_mFoldTwist_hasDenominatorsLe",
    "New.Selmer.denominatorLe_clearingBound",
    "New.Selmer.exists_mFoldTwist_hasDivisibleSelmerLengthLe",
    "New.Selmer.exists_selmerData_isTorsionLevel",
    "New.Selmer.exists_anticyclotomic_twist",
    "New.Selmer.exists_stickelbergerSystem_ellVal_ratio_le",
    "New.Selmer.HasDivisibleSelmerLengthLe",
    "New.Selmer.IsTwistedLattice",
    "New.Selmer.HasLiftTrace",
    "New.Selmer.IsMainSummand",
    "New.Patching.Isotypic.exists_attached",
    "New.Selmer.crystallineSelmerLength",
    "New.Selmer.divisibleSelmerLength",
    "New.selmerModule",
    "New.Period.crysCocycles",
    "New.Period.crysCocycles.finrank_eq",
)


def walk(nodes, root, kinds):
    parent = {root: None}
    queue = deque([root])
    while queue:
        name = queue.popleft()
        if name not in nodes:
            continue
        for edge in kinds:
            for dep in nodes[name][edge]:
                if dep not in parent:
                    parent[dep] = (name, edge)
                    queue.append(dep)
    return parent


def path(parent, name):
    if name not in parent:
        return None
    out = []
    while parent[name] is not None:
        src, edge = parent[name]
        out.append({"from": src, "edge": edge, "to": name})
        name = src
    return list(reversed(out))


def analyze(lines, root=ROOT, targets=TARGETS):
    start = end = None
    nodes = {}
    unresolved = set()
    for line in lines:
        if not line.startswith(PREFIX):
            continue
        row = json.loads(line[len(PREFIX):])
        event = row["event"]
        if end is not None:
            raise ValueError("event after end")
        if event == "start":
            if start is not None or row["root"] != root:
                raise ValueError("unexpected start")
            start = row
        elif start is None:
            raise ValueError("missing start")
        elif event in ("node", "missing"):
            name = row["name"]
            if not isinstance(name, str) or not name or name in nodes or name in unresolved:
                raise ValueError("invalid or duplicate declaration")
            if event == "missing":
                unresolved.add(name)
                continue
            if row["kind"] not in KINDS:
                raise ValueError("unknown constant kind")
            for key in ("has_value", "unsafe", "partial"):
                if type(row[key]) is not bool:
                    raise ValueError("invalid Boolean")
            for key in EDGES:
                if not isinstance(row[key], list) or any(
                    not isinstance(n, str) or not n for n in row[key]
                ):
                    raise ValueError("invalid dependency list")
            if not row["has_value"] and row["value"]:
                raise ValueError("body absent but value dependencies present")
            nodes[name] = row
        elif event == "end":
            if row["root"] != root:
                raise ValueError("unexpected end root")
            end = row
        else:
            raise ValueError("unexpected event")
    if start is None or end is None or root not in nodes:
        raise ValueError("incomplete graph stream")
    if nodes[root]["kind"] != "theorem":
        raise ValueError("root is not a theorem")

    closure = walk(nodes, root, EDGES)
    value_closure = walk(nodes, root, ("value",))
    missing = sorted(set(closure) - set(nodes))
    extra = sorted((set(nodes) | unresolved) - set(closure))
    bodyless = sorted(n for n, r in nodes.items() if r["kind"] in HAS_BODY and not r["has_value"])
    axioms = sorted(n for n, r in nodes.items() if r["kind"] == "axiom")
    unexpected = sorted(set(axioms) - STANDARD)
    unsafe = sorted(n for n, r in nodes.items() if r["unsafe"] or r["partial"])
    complete = (
        not missing and not unresolved and not extra and not bodyless
        and end["visited"] == end["discovered"] == len(closure)
    )
    return {
        "root": root, "statement": start["statement"], "nodes": len(nodes),
        "value_reachable": len(value_closure),
        "graph_complete": complete, "missing": missing, "extra": extra,
        "explicit_missing": sorted(unresolved), "bodyless": bodyless,
        "axioms": axioms, "unapproved_axioms": unexpected, "trust_flags": unsafe,
        "axiom_paths": {n: path(closure, n) for n in unexpected},
        "targets": [
            {"name": n, "status": "reachable" if n in nodes and n in closure
             else "not_reachable" if complete else "unknown",
             "any_edge_path": path(closure, n), "value_only_path": path(value_closure, n)}
            for n in targets
        ],
        "scope": "cache-assisted elaborated constant graph, not kernel replay",
        "invalid_inference": "not_established_by_graph",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    opener = gzip.open if args.graph.suffix == ".gz" else open
    with opener(args.graph, "rt", encoding="utf-8") as f:
        result = analyze(f)
    with args.graph.open("rb") as f:
        result["graph_sha256"] = hashlib.file_digest(f, "sha256").hexdigest()
    result["requested_upstream_commit"] = PIN
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "targets"}, indent=2))
    for t in result["targets"]:
        print(t["name"], t["status"], "value-only" if t["value_only_path"] is not None else "")
    return 0 if result["graph_complete"] and not result["unapproved_axioms"] and not result["trust_flags"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
