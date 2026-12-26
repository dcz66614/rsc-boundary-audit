#!/usr/bin/env python3
"""rsc-boundary-audit: audit a package directory, tarball, or npm name.
Exit 0 = clean/protected, 1 = A1 found, 2 = error."""
import sys, os, json, io, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import classify_package

def load_dir(path):
    pkg = json.load(open(os.path.join(path, "package.json")))
    files = {}
    for root, dirs, names in os.walk(path):
        dirs[:] = [d for d in dirs if d not in ("node_modules", ".git")]
        for n in names:
            if n.endswith((".js", ".mjs", ".cjs", ".jsx")):
                p = os.path.relpath(os.path.join(root, n), path)
                try:
                    files[p] = open(os.path.join(root, n), encoding="utf-8").read()
                except (UnicodeDecodeError, OSError):
                    pass
    return pkg, files

def load_tarball(path):
    data = open(path, "rb").read()
    tf = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
    pkg, files = None, {}
    for m in tf.getmembers():
        if not m.isfile():
            continue
        p = m.name[len("package/"):] if m.name.startswith("package/") else m.name
        if p == "package.json":
            pkg = json.loads(tf.extractfile(m).read())
        elif p.endswith((".js", ".mjs", ".cjs", ".jsx")) and m.size <= (4 << 20):
            try:
                files[p] = tf.extractfile(m).read().decode("utf-8")
            except UnicodeDecodeError:
                pass
    return pkg, files

def main(argv):
    if len(argv) != 2:
        print(__doc__); return 2
    target = argv[1]
    try:
        if os.path.isdir(target):
            pkg, files = load_dir(target)
        elif os.path.isfile(target):
            pkg, files = load_tarball(target)
        else:
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
            from collect import collect_one
            row = collect_one({"name": target, "rank": 0, "stratum": 4,
                               "stratum_N": 10000, "downloads": None,
                               "latest_release_published_at": None,
                               "repo_owner": None, "maintainers": []})
            print(json.dumps(row, indent=1, default=str))
            return 1 if row.get("class") == "A1" else (0 if row["bucket"] == "eligible" else 2)
    except Exception as e:
        print(f"error: {type(e).__name__}: {e}", file=sys.stderr); return 2
    if pkg is None:
        print("error: no package.json", file=sys.stderr); return 2
    res = classify_package(pkg, files)
    print(json.dumps(res, indent=1, default=str))
    return 1 if res.get("class") == "A1" else (0 if res["bucket"] == "eligible" else 2)

if __name__ == "__main__":
    sys.exit(main(sys.argv))
