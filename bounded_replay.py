"""Host-controlled bounded replay of a trusted audit command.

Only invoke inside an independently isolated, credential-free environment.
This is resource accounting, not a security sandbox or independent kernel.
"""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time
from semantic_report import analyze


def replay(argv, directory, budgets=(30, 120), cwd=None, expected_roots=None):
    if expected_roots is not None and (not expected_roots or len(set(expected_roots)) != len(expected_roots)):
        raise ValueError("expected roots must be nonempty and unique")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    attempts = []
    for index, seconds in enumerate(budgets):
        if seconds <= 0:
            raise ValueError("positive timeout required")
        log = directory / f"attempt-{index}.log"
        start = time.monotonic()
        with log.open("wb") as out:
            p = subprocess.Popen(argv, cwd=cwd, stdout=out,
                                 stderr=subprocess.STDOUT, start_new_session=True)
            timed_out = False
            try:
                code = p.wait(timeout=seconds)
            except subprocess.TimeoutExpired:
                timed_out = True
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                code = p.wait()
        digest = hashlib.sha256()
        with log.open("rb") as f:
            for block in iter(lambda: f.read(65536), b""):
                digest.update(block)
        attempt = dict(seconds=seconds, elapsed=time.monotonic()-start,
                       exit_code=code, timed_out=timed_out, log=log.name,
                       sha256=digest.hexdigest(), status="unknown")
        if code == 0 and not timed_out:
            try:
                with log.open(encoding="utf-8") as f:
                    report = analyze(f)
                roots = [r["root"] for r in report["reports"]]
                if expected_roots is not None and (len(roots) != len(set(roots)) or set(roots) != set(expected_roots)):
                    raise ValueError("unexpected audit roots")
                if roots and all(r["analysis_complete"] for r in report["reports"]):
                    attempt["status"] = "complete_structural_review_required"
                (directory / f"report-{index}.json").write_text(json.dumps(report))
            except (ValueError, KeyError, TypeError, UnicodeError) as e:
                attempt["parse_error"] = str(e)
        attempts.append(attempt)
        if attempt["status"] != "unknown":
            break
    receipt = {"argv": list(argv), "cwd": str(Path(cwd or ".").resolve()),
               "expected_roots": list(expected_roots) if expected_roots is not None else None,
               "attempts": attempts, "status": attempts[-1]["status"] if attempts else "unknown",
               "mathematical_correspondence": "not_established"}
    (directory / "receipt.json").write_text(json.dumps(receipt, indent=2))
    return receipt

if __name__ == "__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    p.add_argument("--root",action="append",required=True)
    p.add_argument("--budget",action="append",type=float,default=[])
    p.add_argument("command",nargs="+")
    a=p.parse_args()
    result=replay(a.command,a.directory,tuple(a.budget or [30,120]),expected_roots=a.root)
    print(json.dumps(result))
    raise SystemExit(0 if result["status"]=="complete_structural_review_required" else 2)

