#!/usr/bin/env python3
"""Read-only working-tree Lean checker. Findings are candidates, not verdicts."""
import argparse
import json
import hashlib
from pathlib import Path
from integrity_lint import inspect

def check(root):
    files, errors = [], []
    for path in sorted(root.rglob("*.lean")):
        rel = path.relative_to(root)
        if any(p in (".git", ".lake") for p in rel.parts):
            continue
        if any(p.is_symlink() for p in [path, *path.parents] if p != root and root in p.parents):
            errors.append({"file": str(rel), "error": "symlink excluded"})
            continue
        try:
            raw = path.read_bytes()
            hits = inspect(raw.decode("utf-8"))
            files.append({"file": rel.as_posix(), "sha256": hashlib.sha256(raw).hexdigest(),
                          "count": len(hits), "triggers": hits})
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append({"file": str(rel), "error": str(exc)})
    files.sort(key=lambda f: (-f["count"], f["file"]))
    return {"files": files, "errors": errors, "total": sum(f["count"] for f in files),
            "analysis": "source structural candidates; load-bearing status unverified",
            "complete": bool(files) and not errors}


def remediate(root, timeout=600):
    """Conservative experimental ablation of single-line unused local lets.
    Never change theorem headers. Test in a disposable project copy.
    """
    import re
    import shutil
    import subprocess
    import tempfile
    from scan import mask
    events = []
    def build(work):
        try:
            p = subprocess.run(["lake", "build"], cwd=work, capture_output=True,
                               text=True, timeout=timeout)
            return ("pass" if p.returncode == 0 else "build_failed",
                    (p.stdout + p.stderr)[-4000:])
        except (OSError, subprocess.TimeoutExpired) as exc:
            return "unknown", str(exc)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "project"
        shutil.copytree(root, work, symlinks=True, ignore=shutil.ignore_patterns(".git", ".lake"))
        if any(p.is_symlink() for p in work.rglob("*")):
            return [{"status": "unknown", "reason": "project contains symlinks"}]
        status, log = build(work)
        if status != "pass":
            return [{"status": "unknown", "reason": "baseline build unavailable", "log": log}]
        for f in check(work)["files"]:
            path = work / f["file"]
            original = path.read_bytes()
            source = original.decode("utf-8")
            clean = mask(source)
            # Only simple literal local lets in tactic blocks; no arbitrary
            # declaration deletion or theorem weakening.
            pattern = re.compile(r"(?m)^([ \t]+)let ([A-Za-z_][A-Za-z_0-9]*) : Nat := [0-9]+[ \t]*\n")
            for m in reversed(list(pattern.finditer(clean))):
                if len(re.findall(r"(?<![\w'])"+re.escape(m[2])+r"(?![\w'])", clean)) != 1:
                    continue
                if source[m.start():m.end()] != clean[m.start():m.end()]:
                    continue
                candidate = source[:m.start()] + source[m.end():]
                path.write_bytes(candidate.encode("utf-8"))
                status, log = build(work)
                event = {"file": f["file"], "line": source.count("\n",0,m.start())+1,
                         "status": status, "log": log}
                if status == "pass":
                    target = root / f["file"]
                    if target.read_bytes() != source.encode("utf-8"):
                        event["status"] = "unknown"
                        event["reason"] = "source changed concurrently"
                        path.write_bytes(source.encode("utf-8"))
                    else:
                        target.write_bytes(candidate.encode("utf-8"))
                        source = candidate
                        event["status"] = "removed_build_verified"
                else:
                    path.write_bytes(source.encode("utf-8"))
                events.append(event)
    return events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--remediate", action="store_true", help="experimental verified local cleanup; runs lake build")
    p.add_argument("--details", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if not a.root.is_dir():
        p.error("root must be a directory")
    events = remediate(a.root.resolve()) if a.remediate else []
    result = check(a.root.resolve())
    result['ablation'] = events
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("FILE\tTRIGGERS")
        for f in result["files"]:
            print(f'{f["file"]}\t{f["count"]}')
            if a.details:
                for h in sorted(f["triggers"], key=lambda h: (h["line"], h["column"])):
                    print(f'  {h["line"]}:{h["column"]} {h["signature"]} [{h["priority"]}] {h["declaration"] or ""}')
        for e in result["errors"]:
            print("ERROR", e["file"], e["error"])
        print(f'{len(result["files"])} files; {result["total"]} triggers; complete={result["complete"]}')
        print(result["analysis"])
        for event in events:
            print("ABLATION", json.dumps(event))
    return 2 if not result["complete"] else int(result["total"] > 0)

if __name__ == "__main__":
    raise SystemExit(main())
