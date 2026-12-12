"""Verify pinned source witnesses and value-edge paths, not Lean soundness."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

SPEC = Path(__file__).parent / "evidence/riemann/value-chain-spec.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify_edges(paths, rows):
    """Require direct value edges, not import/type reachability."""
    required = {(a, b) for path in paths for a, b in zip(path, path[1:])}
    missing = required.copy()
    scanned = 0
    for row in rows:
        scanned += 1
        if row["via"] == "value":
            missing.discard((row["src"], row["dst"]))
    require(not missing, f"Missing direct value edges: {sorted(missing)}")
    return {"distinct_value_edges": len(required), "graph_rows_scanned": scanned}


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def verify_source(root, commit, block):
    blob = git(root, "rev-parse", f"{commit}:{block['path']}").decode().strip()
    require(blob == block["blob"], f"Source blob mismatch: {block['path']}")
    lines = git(root, "show", f"{commit}:{block['path']}").decode().splitlines()
    require(lines[block["first"] - 1:block["last"]] == block["lines"],
            f"Source line mismatch: {block['path']}:{block['first']}")


def verify(spec, original, graph):
    for file, sha in spec["sha256"].items():
        require(digest(graph / file) == sha, f"Checksum mismatch: {file}")
    commit = spec["original_commit"]
    require(git(original, "rev-parse", f"{commit}^{{commit}}").decode().strip() == commit,
            "Original commit mismatch")
    paths = [f["path"] for f in spec["findings"]]
    for f in spec["findings"]:
        require(f["path"][:2] == ["riemannHypothesis", "rhOfAll"] and
                f["path"][-1] == f["target"], f"Incorrect path endpoints: {f['id']}")
        for block in f["source"]:
            verify_source(original, commit, block)
    with gzip.open(graph / "decl_edges.csv.gz", "rt", encoding="utf-8") as handle:
        edges = verify_edges(paths, csv.DictReader(handle))
    names = set().union(*map(set, paths))
    records = {}
    with gzip.open(graph / "constants.csv.gz", "rt", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["name"] in names:
                records[row["name"]] = int(row["thm_mask"])
    require(set(records) == names, f"Missing constant records: {sorted(names - records.keys())}")
    # The graph release assigns bit 0 to riemannHypothesis.
    require(all(mask & 1 for mask in records.values()), "RH mask missing")
    return {
        "status": "verified_source_and_published_value_dependency_paths",
        "original_commit": commit,
        "graph_release": spec["graph_release"],
        "sha256": spec["sha256"],
        **edges,
        "constant_masks": dict(sorted(records.items())),
        "findings": [{"id": f["id"], "target": f["target"],
                      "value_edges": len(f["path"]) - 1,
                      "source_blocks": len(f["source"]),
                      "target_theorem_mask": records[f["target"]]}
                     for f in spec["findings"]],
        "independent_kernel_replay": False,
        "headline_invalidity_established": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="Git clone or bare original repo")
    parser.add_argument("graph", type=Path, help="Directory of pinned release CSV.gz files")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = verify(json.loads(SPEC.read_text()), args.original, args.graph)
    receipt = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(receipt)
    print(receipt, end="")


if __name__ == "__main__":
    main()
