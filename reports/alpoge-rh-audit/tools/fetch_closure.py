"""Fetch and unpack only the cached modules in the import closure of given roots.
Every archive is checked against the pinned, hash-verified manifest before use."""
import sys, os, re, gzip, json, hashlib, urllib.request, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root, manifest, cache = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
targets = sys.argv[4:]
# ONLY=1: fetch exactly the named modules (no import closure)
only = os.environ.get("ONLY") == "1"
assert hashlib.sha256(manifest.read_bytes()).hexdigest() == "292caa386a620d935cfc736b56fcceaab9fe7073086693b62e899c1ee4725f04"
rows = {r[0]: r for r in map(json.loads, gzip.decompress(manifest.read_bytes()).splitlines()[1:])}
imp = re.compile(r'^import\s+(.+)$', re.M)
src = root / "src"
def p(m): return src.joinpath(*m.split('.')).with_suffix('.lean')
seen, todo = set(), list(targets)
while todo:
    m = todo.pop()
    if m in seen or not p(m).exists(): continue
    seen.add(m)
    if only: continue
    for line in imp.findall(p(m).read_text(encoding='utf-8')): todo += line.split()
missing = [m for m in seen if m not in rows]
print(f"closure {len(seen)} modules; not in manifest: {len(missing)}", flush=True)
(cache / "artifacts").mkdir(parents=True, exist_ok=True)
def get(m):
    _, h, art, digest = rows[m]
    f = cache / "artifacts" / art
    for attempt in range(5):
        if f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() == digest: return 0
        req = urllib.request.Request("https://rh-cache.taucetiproject.org/artifacts/leanprover-community/riemann-hypothesis/" + art[:-5] + ".art",
                                     headers={"User-Agent": "RiemannHypothesisCache/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r: f.write_bytes(r.read())
        except Exception as e:
            err = e
    raise RuntimeError(f"failed {m}: {err}")
with ThreadPoolExecutor(32) as ex:
    for i, _ in enumerate(ex.map(get, sorted(seen))):
        if i % 2000 == 0: print(f"  fetched {i}", flush=True)
jobs = []
for m in sorted(seen):
    _, h, art, digest = rows[m]
    mod = Path(*m.split('.'))
    bases = [str(root / ".lake/build/lib/lean" / mod.parent), str(root / ".lake/build/ir" / mod.parent)]
    for b in bases: Path(b).mkdir(parents=True, exist_ok=True)
    jobs.append({"file": str(cache / "artifacts" / art), "hash": h, "base": bases})
leantar = Path(subprocess.check_output(["elan", "which", "lean"], cwd=root, text=True).strip()).with_name("leantar")
env = dict(os.environ, RUST_MIN_STACK="8388608")
subprocess.run([str(leantar), "--jobs", "4", "-f", "-x", "-j", "-"], input=json.dumps(jobs), text=True, cwd=root, env=env, check=True)
print("unpacked", len(jobs), flush=True)
