#!/usr/bin/env python3
"""Run a pinned comparator target in an isolated environment; no verdict from incomplete logs."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

NAME = re.compile(r"[\w'.]+", re.UNICODE)
SHA = re.compile(r"[0-9a-f]{40}")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
AUDIT = Path("/audit")
WORK = Path("/work")
SRC = WORK / "source"
DRIVER = WORK / "inspector"
MANIFEST = AUDIT / "corpus/semantic-targets.json"


def load_target(target):
    matches = [r for r in json.loads(MANIFEST.read_text()) if r["id"] == target]
    if len(matches) != 1:
        raise ValueError("unknown target")
    r = matches[0]
    if not REPO.fullmatch(r["repository"]) or not SHA.fullmatch(r["commit"]):
        raise ValueError("invalid repository pin")
    if not r["roots"] or len(set(r["roots"])) != len(r["roots"]):
        raise ValueError("empty or duplicate root manifest")
    if not all(NAME.fullmatch(n) for n in [r["module"], *r["roots"]]):
        raise ValueError("invalid theorem/module name")
    for field in ("project", "config"):
        p = Path(r[field])
        if p.is_absolute() or ".." in p.parts:
            raise ValueError("invalid relative path")
    return r


def run(args, cwd, timeout, output=None, env=None):
    print("RUN", json.dumps(args), flush=True)
    t = time.monotonic()
    try:
        p = subprocess.run(args, cwd=cwd, env=env, timeout=timeout,
                           stdout=output, stderr=subprocess.STDOUT if output else None)
        code = p.returncode
    except subprocess.TimeoutExpired:
        code = 124
    print("EXIT", code, "SECONDS", round(time.monotonic()-t, 2), flush=True)
    return code


def require(args, cwd, timeout=600, env=None):
    code = run(args, cwd, timeout, env=env)
    if code != 0:
        raise SystemExit(code)


def checked_output(args, cwd):
    return subprocess.check_output(args, cwd=cwd, text=True, timeout=60).strip()


def verify_source(r):
    if checked_output(["git", "rev-parse", "HEAD"], SRC) != r["commit"]:
        raise ValueError("source revision mismatch")
    project = SRC / r["project"]
    if not project.resolve().is_relative_to(SRC.resolve()):
        raise ValueError("project escaped source")
    cfg = project / r["config"]
    if checked_output(["git", "hash-object", str(cfg)], SRC) != r["config_blob"]:
        raise ValueError("comparator configuration mismatch")
    c = json.loads(cfg.read_text())
    if c["solution_module"] != r["module"] or set(c["theorem_names"]) != set(r["roots"]):
        raise ValueError("manifest/config theorem mismatch")
    return project


def prepare(r):
    require(["git", "init", str(SRC)], WORK)
    require(["git", "-c", "protocol.file.allow=never", "-c", "core.hooksPath=/dev/null",
             "fetch", "--no-tags", "--depth=1", "https://github.com/"+r["repository"]+".git", r["commit"]], SRC, 1200)
    require(["git", "-c", "core.hooksPath=/dev/null", "checkout", "--detach", r["commit"]], SRC)
    project = verify_source(r)
    toolchain = (project/"lean-toolchain").read_text().strip()
    if not re.fullmatch(r"leanprover/lean4:v[0-9]+\.[0-9]+\.[0-9]+(?:-rc[0-9]+)?", toolchain):
        raise ValueError("unrecognized pinned toolchain")
    env = dict(os.environ, ELAN_TOOLCHAIN=toolchain, LEAN_ABORT_ON_PANIC="1",
               GIT_TERMINAL_PROMPT="0")
    require(["elan", "toolchain", "install", toolchain], project, 1800, env)
    require(["lean", "--version"], project, env=env)
    DRIVER.mkdir(exist_ok=True)
    shutil.copyfile(AUDIT/"lean/TrojanAudit.lean", DRIVER/"TrojanAudit.lean")
    require(["lean", "-o", "TrojanAudit.olean", "TrojanAudit.lean"], DRIVER, 300, env)
    # Cache-assisted build. This is not an independent kernel replay.
    cache = run(["lake", "exe", "mathlib/cache", "get"], project, 2400, env=env)
    if cache:
        cache = run(["lake", "exe", "cache", "get"], project, 2400, env=env)
    if cache:
        print("CACHE_UNAVAILABLE; attempting source build", flush=True)
    build = run(["lake", "build", "+"+r["module"]], project, 7200, env=env)
    if build:
        raise SystemExit(build)
    print("BUILD_COMPLETE", r["id"], flush=True)
    print("TRACKED_CHANGES", checked_output(["git", "status", "--porcelain", "--untracked-files=no"], SRC), flush=True)
    (WORK/"prepared.json").write_text(json.dumps({"target":r["id"],"commit":r["commit"],
        "toolchain":toolchain,"cache_exit":cache,"build_exit":build}))


def inspect(r, index):
    project = verify_source(r)
    prepared = json.loads((WORK/"prepared.json").read_text())
    if prepared["target"] != r["id"] or prepared["commit"] != r["commit"]:
        raise ValueError("invalid build receipt")
    if not 0 <= index < len(r["roots"]):
        raise ValueError("root index out of range")
    root = r["roots"][index]
    if checked_output(["git","status","--porcelain","--untracked-files=no"], SRC):
        raise ValueError("tracked upstream files changed during preparation")
    driver = DRIVER/"AuditDriver.lean"
    contracts = json.loads((AUDIT/"corpus/headline-contracts.json").read_text())
    matched = [c for c in contracts if (c["repository"],c["commit"],c["scope"],c["root"]) ==
               (r["repository"],r["commit"],r["project"]+"/src",root)]
    if len(matched)>1:
        raise ValueError("ambiguous independent contract")
    command = ""
    if matched:
        c = matched[0]
        for path_key,blob_key in (("root_path","root_blob"),("statement_path","statement_blob")):
            if path_key in c:
                if checked_output(["git","rev-parse",r["commit"]+":"+c[path_key]],SRC)!=c[blob_key]:
                    raise ValueError("headline contract pin mismatch")
        command = "#trojan_compare_contract "+root+" : ("+c["expected_expression"]+")\n"
        print("CONTRACT_ID",c["id"],flush=True)
    driver.write_text("import TrojanAudit\nimport "+r["module"]+
                      "\nset_option maxHeartbeats 100000000\nset_option maxRecDepth 4096\n#trojan_audit "+root+"\n"+command)
    env = dict(os.environ, ELAN_TOOLCHAIN=prepared["toolchain"], LEAN_ABORT_ON_PANIC="1")
    # Lake supplies project search path; prepend the trusted inspector directory.
    args = ["lake", "env", "bash", "-c",
            'export LEAN_PATH="/work/inspector:${LEAN_PATH:-}"; exec lean --tstack=400000 /work/inspector/AuditDriver.lean']
    return run(args, project, 1200, env=env)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("stage", choices=["prepare","inspect"])
    p.add_argument("target")
    p.add_argument("--root-index",type=int,default=0)
    a=p.parse_args()
    r=load_target(a.target)
    if a.stage=="prepare":
        prepare(r)
        return 0
    return inspect(r,a.root_index)


if __name__=="__main__":
    raise SystemExit(main())

