"""Script-assisted audit: refetch tarballs, reclassify, emit evidence snippets.
Usage: audit.py pilot20|pooled80|excluded32"""
import json, os, sys, random
sys.path.insert(0, os.path.dirname(__file__))
from collect import collect_one
BASE = os.path.join(os.path.dirname(__file__), "..")

def load(stage):
    return [json.loads(l) for l in open(os.path.join(BASE, "data", f"{stage}_rows.jsonl"))]

def pick(rows, quotas, seed, exclude_names=set()):
    rng = random.Random(seed)
    out = []
    for cls, k in quotas.items():
        pool = [r for r in rows if r["bucket"] == "eligible" and r["class"] == cls
                and r["name"] not in exclude_names]
        out += rng.sample(pool, min(k, len(pool)))
    return out

def main():
    kind = sys.argv[1]
    if kind == "pilot20":
        rows = load("pilot")
        chosen = pick(rows, {"A1": 8, "B1": 4, "A2": 3, "negative": 3, "B2": 2}, 117202610)
    elif kind == "pooled80":
        rows = load("pilot") + load("main")
        chosen = pick(rows, {"A1": 32, "B1": 16, "A2": 12, "negative": 12, "B2": 8}, 117202611)
    else:  # excluded32: non-eligible buckets
        rows = load("pilot") + load("main")
        rng = random.Random(117202612)
        pool = [r for r in rows if r["bucket"] != "eligible"]
        chosen = rng.sample(pool, min(32, len(pool)))
    results = []
    for r in chosen:
        again = collect_one({k: r[k] for k in
                             ("name", "rank", "stratum", "stratum_N", "downloads",
                              "latest_release_published_at", "repo_owner", "maintainers")
                             if k in r})
        agree = (again["bucket"] == r["bucket"] and again.get("class") == r.get("class")
                 and again.get("tarball_sha256") == r.get("tarball_sha256"))
        results.append({
            "name": r["name"], "version": r.get("version"), "stratum": r["stratum"],
            "bucket": r["bucket"], "class": r.get("class"),
            "re_bucket": again["bucket"], "re_class": again.get("class"),
            "tarball_sha_match": again.get("tarball_sha256") == r.get("tarball_sha256"),
            "agree": agree, "entry": r.get("entry"), "apis": r.get("apis"),
            "evidence_files": r.get("evidence_files"),
            "entry_use_client": r.get("entry_use_client"),
            "has_react_server": r.get("has_react_server"),
            "note": ""})
        print(r["name"], r["bucket"], r.get("class"), "agree" if agree else "DISAGREE", flush=True)
    path = os.path.join(BASE, "manual_audit", f"audit_{kind}.json")
    json.dump({"kind": kind, "n": len(results),
               "agree": sum(1 for x in results if x["agree"]),
               "method": "script-assisted refetch + reclassification, non-blind; per-case notes added after reading evidence",
               "cases": results}, open(path, "w"), indent=1)
    print(kind, sum(1 for x in results if x["agree"]), "/", len(results))

if __name__ == "__main__":
    main()
