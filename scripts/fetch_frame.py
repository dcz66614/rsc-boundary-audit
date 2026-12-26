import urllib.request, gzip, json, hashlib, os, concurrent.futures, time
BASE = os.path.join(os.path.dirname(__file__), "..")
URL = ("https://packages.ecosyste.ms/api/v1/registries/npmjs.org/packages/react/"
       "dependent_packages?per_page=1000&page={}&sort=downloads&order=desc")

def fetch(page):
    import urllib.error
    cache = os.path.join(BASE, "data", f"frame_page{page}.json")
    if os.path.exists(cache):
        return page, json.load(open(cache))
    for attempt in range(6):
        try:
            req = urllib.request.Request(URL.format(page), headers={
                "User-Agent": "P117-RscBoundaryAudit/1.0", "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=180) as r:
                if r.status == 429:
                    raise SystemExit("429 hard stop")
                data = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    data = gzip.decompress(data)
            rows = [slim(x, 0) for x in json.loads(data)]
            json.dump(rows, open(cache, "w"))
            return page, rows
        except urllib.error.HTTPError as e:
            if e.code == 429:
                raise SystemExit("429 hard stop")
            print("page", page, "HTTP", e.code, "attempt", attempt, flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"page {page} failed")

def slim(x, rank):
    repo = x.get("repo_metadata") or {}
    maint = x.get("maintainers") or []
    return {
        "rank": rank, "name": x["name"], "downloads": x.get("downloads"),
        "latest_release_number": x.get("latest_release_number"),
        "latest_release_published_at": x.get("latest_release_published_at"),
        "repository_url": x.get("repository_url"),
        "repo_owner": repo.get("owner"),
        "maintainers": [m.get("login") or m.get("name") for m in maint if isinstance(m, dict)][:3],
        "status": x.get("status"),
    }

def main():
    pages = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for page, data in ex.map(fetch, range(1, 16)):
            pages[page] = data
            print("page", page, len(data), flush=True)
    rows, seen = [], set()
    for page in range(1, 16):
        for x in pages[page]:
            if x["name"] in seen:
                continue
            seen.add(x["name"])
            x = dict(x); x["rank"] = len(rows) + 1; rows.append(x)
            if len(rows) >= 15000:
                break
    assert len(rows) == 15000, len(rows)
    dls = [r["downloads"] or 0 for r in rows]
    inversions = sum(1 for a, b in zip(dls, dls[1:]) if b > a)
    path = os.path.join(BASE, "data", "frame.jsonl")
    with open(path, "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    meta = {"frame_n": len(rows), "frame_sha256": sha,
            "downloads_inversions": inversions,
            "top": rows[0], "rank200": rows[199], "rank1500": rows[1499],
            "rank5000": rows[4999], "last": rows[-1],
            "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(meta, open(os.path.join(BASE, "data", "frame_meta.json"), "w"), indent=1)
    print(json.dumps(meta, indent=1))

if __name__ == "__main__":
    main()
