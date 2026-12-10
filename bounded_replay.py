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


def replay(argv, directory, budgets=(30, 120), cwd=None):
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
        if code == 0:
            try:
                with log.open(encoding="utf-8") as f:
                    report = analyze(f)
                if all(r["analysis_complete"] for r in report["reports"]):
                    attempt["status"] = "complete_structural_review_required"
                (directory / f"report-{index}.json").write_text(json.dumps(report))
            except (ValueError, KeyError, TypeError) as e:
                attempt["parse_error"] = str(e)
        attempts.append(attempt)
        if attempt["status"] != "unknown":
            break
    receipt = {"attempts": attempts, "status": attempts[-1]["status"] if attempts else "unknown",
               "mathematical_correspondence": "not_established"}
    (directory / "receipt.json").write_text(json.dumps(receipt, indent=2))
    return receipt
