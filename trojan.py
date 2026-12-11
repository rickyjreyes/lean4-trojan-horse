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

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--details", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if not a.root.is_dir():
        p.error("root must be a directory")
    result = check(a.root.resolve())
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
    return 2 if not result["complete"] else int(result["total"] > 0)

if __name__ == "__main__":
    raise SystemExit(main())
