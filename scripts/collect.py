"""Collect one stage (pilot|main): registry manifest + tarball per sampled package."""
import urllib.request, urllib.parse, json, os, sys, io, tarfile, hashlib, time
import concurrent.futures, threading
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from core import classify_package, is_tooling

BASE = os.path.join(os.path.dirname(__file__), "..")
_lock = threading.Lock()
_last = {}

def throttle(host=""):
    with _lock:
        now = time.time()
        wait = _last.get(host, 0.0) + 0.5 - now
        if wait > 0:
            time.sleep(wait)
        _last[host] = time.time()

def get(url, cap):
    throttle(urllib.parse.urlparse(url).netloc)
    req = urllib.request.Request(url, headers={"User-Agent": "P117-RscBoundaryAudit/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        if r.status == 429:
            raise RuntimeError("HTTP429")
        data = r.read(cap + 1)
        return data

def collect_one(row):
    name = row["name"]
    out = dict(row)
    out.update({"bucket": None, "class": None})
    if name.startswith("@types/") or is_tooling(name):
        out["bucket"] = "non_runtime_or_tooling"
        return out
    try:
        raw = get("https://registry.npmjs.org/" + urllib.parse.quote(name, safe="@") + "/latest", 8 << 20)
        manifest = json.loads(raw)
    except Exception as e:
        if "429" in str(e):
            raise
        out["bucket"] = "fetch_error"; out["error"] = type(e).__name__
        return out
    out["version"] = manifest.get("version")
    if manifest.get("deprecated"):
        out["bucket"] = "deprecated_or_no_stable"
        return out
    deps = {}
    for k in ("dependencies", "peerDependencies"):
        if isinstance(manifest.get(k), dict):
            deps.update(manifest[k])
    if "react" not in deps:
        out["bucket"] = "no_react_dependency"
        return out
    tarball = (manifest.get("dist") or {}).get("tarball")
    if not tarball:
        out["bucket"] = "fetch_error"; out["error"] = "no_tarball_url"
        return out
    out["tarball_url"] = tarball
    try:
        data = get(tarball, 32 << 20)
    except Exception as e:
        if "429" in str(e):
            raise
        out["bucket"] = "fetch_error"; out["error"] = type(e).__name__
        return out
    if len(data) > (32 << 20):
        out["bucket"] = "oversize"
        return out
    out["tarball_bytes"] = len(data)
    out["tarball_sha256"] = hashlib.sha256(data).hexdigest()
    files, pkg = {}, None
    try:
        tf = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
        for m in tf.getmembers():
            if not m.isfile():
                continue
            p = m.name
            if p.startswith("package/"):
                p = p[len("package/"):]
            if p == "package.json":
                pkg = json.loads(tf.extractfile(m).read())
            elif p.endswith((".js", ".mjs", ".cjs", ".jsx")) and m.size <= (4 << 20):
                try:
                    files[p] = tf.extractfile(m).read().decode("utf-8", "strict")
                except UnicodeDecodeError:
                    pass
    except Exception as e:
        out["bucket"] = "parse_error"; out["error"] = type(e).__name__
        return out
    if pkg is None:
        out["bucket"] = "parse_error"; out["error"] = "no_package_json"
        return out
    if pkg.get("deprecated"):
        out["bucket"] = "deprecated_or_no_stable"
        return out
    res = classify_package(pkg, files)
    out.update(res)
    out.pop("visited", None)
    return out

def sample(frame, seed, per_stratum, exclude):
    import random
    strata = [(1, 200), (201, 1500), (1501, 5000), (5001, 15000)]
    rng = random.Random(seed)
    chosen = []
    for si, (lo, hi) in enumerate(strata, 1):
        pool = [r for r in frame if lo <= r["rank"] <= hi and r["name"] not in exclude]
        k = per_stratum[si-1] if isinstance(per_stratum, (list, tuple)) else per_stratum
        pick = rng.sample(pool, k)
        for r in pick:
            chosen.append(dict(r, stratum=si, stratum_N=hi - lo + 1))
    return chosen

def main():
    stage = sys.argv[1]
    frame = [json.loads(l) for l in open(os.path.join(BASE, "data", "frame.jsonl"))]
    if stage == "pilot":
        chosen = sample(frame, 117202601, 120, set())
    else:
        pilot = [json.loads(l) for l in open(os.path.join(BASE, "data", "pilot_rows.jsonl"))]
        chosen = sample(frame, 117202699, [80, 307, 307, 306], {r["name"] for r in pilot})
    with open(os.path.join(BASE, "data", f"{stage}_sample.jsonl"), "w") as f:
        for r in chosen:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for i, r in enumerate(ex.map(collect_one, chosen)):
            rows.append(r)
            if i % 100 == 0:
                print(stage, i, r["name"], r["bucket"], r.get("class"), flush=True)
    rows.sort(key=lambda r: (r["stratum"], r["rank"]))
    with open(os.path.join(BASE, "data", f"{stage}_rows.jsonl"), "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    from collections import Counter
    print(Counter(r["bucket"] for r in rows))
    print(Counter(r.get("class") for r in rows if r["bucket"] == "eligible"))

if __name__ == "__main__":
    main()
