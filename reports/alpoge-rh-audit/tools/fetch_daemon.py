"""Fetch daemon for tools/owalk. Line protocol on stdin/stdout:
  want <Mod>   start downloading <Mod>'s archive in the background (no reply)
  get <Mod>    wait for it, verify sha256 against the pinned manifest, unpack; reply 'ok' / 'err <msg>'
  del <Mod>    delete the unpacked build files of <Mod> (no reply)
usage: python3 -I fetch_daemon.py <checkout> <modules.jsonl.gz> <cachedir> <leantar>
"""
import sys, os, gzip, json, hashlib, urllib.request, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root, manifest, cache, leantar = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
raw = manifest.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "292caa386a620d935cfc736b56fcceaab9fe7073086693b62e899c1ee4725f04"
rows = {r[0]: r for r in map(json.loads, gzip.decompress(raw).splitlines()[1:])}
arts = cache / "artifacts"; arts.mkdir(parents=True, exist_ok=True)
pool = ThreadPoolExecutor(24)
futs, lock = {}, threading.Lock()
def download(m):
    _, h, art, digest = rows[m]
    f = arts / art
    err = None
    for _ in range(6):
        if f.exists() and hashlib.sha256(f.read_bytes()).hexdigest() == digest: return f
        req = urllib.request.Request("https://rh-cache.taucetiproject.org/artifacts/leanprover-community/riemann-hypothesis/" + art[:-5] + ".art",
                                     headers={"User-Agent": "RiemannHypothesisCache/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r: f.write_bytes(r.read())
        except Exception as e: err = e
    raise RuntimeError(f"download failed: {err}")
def want(m):
    with lock:
        if m not in futs: futs[m] = pool.submit(download, m)
        return futs[m]
lib, ir = root / ".lake/build/lib/lean", root / ".lake/build/ir"
env = dict(os.environ, RUST_MIN_STACK="8388608")
for line in sys.stdin:
    cmd, _, m = line.strip().partition(' ')
    if cmd == 'want':
        if m in rows: want(m)
    elif cmd == 'get':
        try:
            if m not in rows: raise RuntimeError("not in manifest")
            f = want(m).result()
            mod = Path(*m.split('.'))
            bases = [str(lib / mod.parent), str(ir / mod.parent)]
            for b in bases: Path(b).mkdir(parents=True, exist_ok=True)
            job = [{"file": str(f), "hash": rows[m][1], "base": bases}]
            subprocess.run([leantar, "-f", "-x", "-j", "-"], input=json.dumps(job), text=True, cwd=root, env=env,
                           check=True, capture_output=True)
            print("ok", flush=True)
        except Exception as e:
            print("err " + str(e).replace("\n", " "), flush=True)
    elif cmd == 'del':
        mod = Path(*m.split('.'))
        for d in (lib, ir):
            for p in (d / mod.parent).glob(mod.name + ".*"):
                try: p.unlink()
                except FileNotFoundError: pass
        with lock: futs.pop(m, None)
