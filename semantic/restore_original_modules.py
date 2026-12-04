"""Restore the original project modules imported by a witness from the pinned cache."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import urllib.request

COMMIT = "40e56bab026552e089d7afcfeff08d2defb9c005"
HOST = "https://rh-cache.taucetiproject.org/"
MANIFEST = "bootstrap/e50d09817ad81469f737e8f637561e6ccf86c670/modules.jsonl.gz"
DIGEST = "292caa386a620d935cfc736b56fcceaab9fe7073086693b62e899c1ee4725f04"
MOD = re.compile(r"[\w']+(?:\.[\w']+)*\Z")


def imports(file):
    for line in file.read_text().splitlines():
        if line.startswith("import "):
            yield from line.split()[1:]


def run(project, witness):
    for args in [["rev-parse", "HEAD"], ["diff", "--exit-code", COMMIT, "--", "src"]]:
        result = subprocess.check_output(["git", "-C", project, *args], text=True).strip()
        if args[0] == "rev-parse" and result != COMMIT:
            raise ValueError("expected the original source commit")
    raw = urllib.request.urlopen(HOST + MANIFEST, timeout=90).read()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("manifest hash mismatch")
    header, *rows = gzip.decompress(raw).splitlines()
    expected = json.loads(header)["modules"]
    manifest = {n: (d, a, h) for n, d, a, h in map(json.loads, rows)}
    if len(manifest) != expected or expected != 175187:
        raise ValueError("incomplete manifest")
    pending = list(imports(witness))
    selected = {}
    while pending:
        name = pending.pop()
        if name in selected or name == "Mathlib" or name.startswith("Mathlib."):
            continue
        if not MOD.fullmatch(name) or name not in manifest:
            raise ValueError(f"unexpected project import {name}")
        module = Path(*name.split("."))
        source = project / "src" / module.with_suffix(".lean")
        selected[name] = module
        pending.extend(imports(source))
    with tempfile.TemporaryDirectory() as tmp:
        def fetch(name):
            dep_hash, artifact, digest = manifest[name]
            if not re.fullmatch(r"[0-9a-f]{16}\.ltar", artifact):
                raise ValueError("invalid cached filename")
            url = HOST + "artifacts/leanprover-community/riemann-hypothesis/" + artifact[:-5] + ".art"
            path = Path(tmp) / artifact
            subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "120", url, "-o", path], check=True)
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f"artifact hash mismatch for {name}")
            dirs = [(project / ".lake/build" / prefix / selected[name].parent).resolve()
                    for prefix in ["lib/lean", "ir"]]
            for directory in dirs:
                directory.mkdir(parents=True, exist_ok=True)
            return {"file": str(path), "hash": dep_hash, "base": list(map(str, dirs))}
        with ThreadPoolExecutor(max_workers=24) as pool:
            jobs = list(pool.map(fetch, sorted(selected)))
        subprocess.run(["leantar", "--jobs", "4", "-f", "-x", "-j", "-"],
                       input=json.dumps(jobs), text=True, check=True, cwd=project)
    print(f"Verified project module artifacts: {len(selected)}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("witness", type=Path)
    a = parser.parse_args()
    run(a.project.resolve(), a.witness.resolve())
