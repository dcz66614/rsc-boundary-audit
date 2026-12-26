# ===== src/core.py =====
"""P117 RscBoundaryAudit core classifier. Shared by collect/analyze/CLI/tests."""
import re

CLIENT_APIS = {
    "useState","useEffect","useLayoutEffect","useInsertionEffect","useReducer",
    "useRef","useMemo","useCallback","useContext","useTransition",
    "useDeferredValue","useSyncExternalStore","useImperativeHandle",
    "useActionState","useOptimistic","createContext","Component",
    "PureComponent","startTransition",
}
HOOKS = {a for a in CLIENT_APIS if a.startswith("use")}
# Diagnostic only (excluded from A1 by frozen spec): also client-only per React docs.
DIAG_APIS = {"forwardRef","memo"}

TOOLING_PATTERNS = [
    r"^@types/", r"eslint", r"^@babel/", r"(^|[-/])babel[-/]", r"webpack",
    r"rollup-plugin-", r"vite-plugin-", r"^jest[-/]", r"^@jest/",
    r"^@testing-library/", r"react-native", r"^@react-native",
    r"^@expo/", r"storybook", r"^@storybook/",
]
_TOOLING = [re.compile(p) for p in TOOLING_PATTERNS]

def is_tooling(name):
    return any(p.search(name) for p in _TOOLING)

def blank_comments_strings(src):
    """Blank comments and string/template contents, preserving offsets/newlines.
    Template interpolations ${...} are kept (code inside counts)."""
    out = list(src)
    i, n = 0, len(src)
    state = None  # None, 'line','block', quote char, 'template'
    brace_stack = []
    while i < n:
        c = src[i]; nxt = src[i+1] if i+1 < n else ""
        if state is None:
            if c == "/" and nxt == "/":
                state = "line"; out[i] = out[i+1] = " "; i += 2; continue
            if c == "/" and nxt == "*":
                state = "block"; out[i] = out[i+1] = " "; i += 2; continue
            if c in "'\"":
                state = c; out[i] = " "; i += 1; continue
            if c == "`":
                state = "template"; out[i] = " "; i += 1; continue
            if c == "}" and brace_stack and brace_stack[-1] == 0:
                brace_stack.pop(); state = "template"; out[i] = " "; i += 1; continue
            if brace_stack:
                if c == "{": brace_stack[-1] += 1
                elif c == "}": brace_stack[-1] -= 1
            i += 1; continue
        if state == "line":
            if c == "\n": state = None
            else: out[i] = " "
            i += 1; continue
        if state == "block":
            if c == "*" and nxt == "/":
                out[i] = out[i+1] = " "; i += 2; state = None; continue
            if c != "\n": out[i] = " "
            i += 1; continue
        if state in "'\"":
            if c == "\\":
                out[i] = " "
                if i+1 < n and src[i+1] != "\n": out[i+1] = " "
                i += 2; continue
            if c == state or c == "\n":
                out[i] = " " if c != "\n" else "\n"; state = None; i += 1; continue
            out[i] = " "; i += 1; continue
        if state == "template":
            if c == "\\":
                out[i] = " "
                if i+1 < n and src[i+1] != "\n": out[i+1] = " "
                i += 2; continue
            if c == "$" and nxt == "{":
                out[i] = out[i+1] = " "; brace_stack.append(0); state = None; i += 2; continue
            if c == "`":
                out[i] = " "; state = None; i += 1; continue
            if c != "\n": out[i] = " "
            i += 1; continue
    return "".join(out)

_DIRECTIVE_RE = re.compile(r"""^\s*(?:/\*.*?\*/\s*|//[^\n]*\n\s*)*((?:['"][^'"]*['"]\s*;?\s*)+)""", re.S)

def directive_prologue(src):
    """Return list of directive strings in the prologue, or []."""
    m = _DIRECTIVE_RE.match(src)
    if not m: return []
    return re.findall(r"""['"]([^'"]*)['"]""", m.group(1))

def has_misplaced_use_client(src):
    if "use client" in directive_prologue(src):
        return False
    return bool(re.search(r"""['"]use client['"]""", src))

_IMPORT_RE = re.compile(
    r"""import\s+(?:type\s+)?(?P<clause>[^;'"]+?)\s+from\s*['"](?P<mod>[^'"]+)['"]""")
_SIDE_IMPORT_RE = re.compile(r"""import\s*['"](?P<mod>[^'"]+)['"]""")
_EXPORT_FROM_RE = re.compile(
    r"""export\s+(?:\*|\{[^}]*\})\s+from\s*['"](?P<mod>[^'"]+)['"]""")
_REQUIRE_RE = re.compile(
    r"""(?:const|let|var)\s+(?P<lhs>[^=;]+?)\s*=\s*require\(\s*['"](?P<mod>[^'"]+)['"]\s*\)""")
_DYNAMIC_IMPORT_RE = re.compile(r"""import\(\s*['"](?P<mod>[^'"]+)['"]\s*\)""")

def parse_imports(src):
    """Return list of (module, clause_or_None)."""
    out = []
    for m in _IMPORT_RE.finditer(src):
        out.append((m.group("mod"), m.group("clause").strip()))
    for m in _SIDE_IMPORT_RE.finditer(src):
        out.append((m.group("mod"), None))
    for m in _EXPORT_FROM_RE.finditer(src):
        out.append((m.group("mod"), None))
    for m in _REQUIRE_RE.finditer(src):
        out.append((m.group("mod"), "require:" + m.group("lhs").strip()))
    for m in _DYNAMIC_IMPORT_RE.finditer(src):
        out.append((m.group("mod"), None))
    return out

def react_bindings(src):
    """Return (named: dict local->api, namespaces: set of local names bound to react module)."""
    named, ns = {}, set()
    for mod, clause in parse_imports(src):
        if mod != "react" or clause is None:
            continue
        if clause.startswith("require:"):
            lhs = clause[len("require:"):]
            if lhs.startswith("{"):
                for part in lhs.strip("{}").split(","):
                    part = part.strip()
                    if not part: continue
                    if ":" in part:
                        api, local = [x.strip() for x in part.split(":", 1)]
                    else:
                        api = local = part
                    named[local] = api
            elif re.fullmatch(r"[A-Za-z_$][\w$]*", lhs):
                ns.add(lhs)
            continue
        # ESM clause: Default, {a, b as c}, * as NS, combos
        clause = clause.strip()
        m = re.search(r"\*\s+as\s+([A-Za-z_$][\w$]*)", clause)
        if m: ns.add(m.group(1))
        m = re.search(r"\{([^}]*)\}", clause)
        if m:
            for part in m.group(1).split(","):
                part = part.strip().removeprefix("type ").strip()
                if not part: continue
                if " as " in part:
                    api, local = [x.strip() for x in part.split(" as ", 1)]
                else:
                    api = local = part
                named[local] = api
        head = clause.split(",")[0].strip()
        if re.fullmatch(r"[A-Za-z_$][\w$]*", head):
            ns.add(head)
    return named, ns

_JSX_RUNTIME_RE = re.compile(r"""from\s*['"]react/jsx-(?:dev-)?runtime['"]|require\(\s*['"]react/jsx-(?:dev-)?runtime['"]""")
_CREATE_ELEMENT_RE = re.compile(r"\bcreateElement\s*\(")
_JSX_TAG_RE = re.compile(r"<[A-Z][\w.]*[\s>/]")

def analyse_file(src):
    """Analyse one JS file. Returns dict of evidence."""
    prologue = directive_prologue(src)
    blanked = blank_comments_strings(src)
    named, ns = react_bindings(src)
    apis_used, diag_used = set(), set()
    for local, api in named.items():
        if re.search(r"(?<![\w$.])" + re.escape(local) + r"\b", blanked):
            if api in CLIENT_APIS: apis_used.add(api)
            elif api in DIAG_APIS: diag_used.add(api)
    for name in ns:
        for m in re.finditer(r"(?<![\w$.])" + re.escape(name) + r"\.([A-Za-z_$][\w$]*)", blanked):
            api = m.group(1)
            if api in CLIENT_APIS: apis_used.add(api)
            elif api in DIAG_APIS: diag_used.add(api)
    # class extends Component/PureComponent (named or namespace)
    class_component = False
    for local, api in named.items():
        if api in ("Component", "PureComponent") and re.search(
                r"\bextends\s+(?:\(\s*)?" + re.escape(local) + r"\b", blanked):
            class_component = True
    for name in ns:
        if re.search(r"\bextends\s+(?:\(\s*)?" + re.escape(name) + r"\.(?:Pure)?Component\b", blanked):
            class_component = True
    create_context = "createContext" in apis_used and bool(
        re.search(r"\bcreateContext\s*\(", blanked) or
        any(re.search(r"\." + "createContext" + r"\s*\(", blanked) for _ in [1]))
    component_evidence = bool(
        _JSX_RUNTIME_RE.search(src) or _CREATE_ELEMENT_RE.search(blanked)
        or _JSX_TAG_RE.search(blanked))
    return {
        "prologue": prologue,
        "use_client": "use client" in prologue,
        "use_server": "use server" in prologue,
        "misplaced_use_client": has_misplaced_use_client(src),
        "apis": sorted(apis_used),
        "diag_apis": sorted(diag_used),
        "class_component": class_component,
        "create_context": create_context,
        "component_evidence": component_evidence,
        "imports": [m for m, _ in parse_imports(src)],
    }

def resolve_entry(pkg):
    """Return (entry_path_or_None, has_react_server, react_server_target)."""
    exports = pkg.get("exports")
    has_rs, rs_target = False, None
    def find_rs(node):
        nonlocal has_rs, rs_target
        if isinstance(node, dict):
            for k, v in node.items():
                if k == "react-server":
                    has_rs = True
                    if isinstance(v, str): rs_target = v
                    elif isinstance(v, dict):
                        for kk in ("import", "default", "require"):
                            if isinstance(v.get(kk), str): rs_target = v[kk]; break
                else:
                    find_rs(v)
    if exports is not None:
        find_rs(exports)
    entry = None
    if isinstance(exports, str):
        entry = exports
    elif isinstance(exports, dict):
        dot = exports.get(".", exports)
        if isinstance(dot, str):
            entry = dot
        elif isinstance(dot, dict):
            for cond in ("import", "default", "require", "module", "main"):
                v = dot.get(cond)
                if isinstance(v, str):
                    entry = v; break
                if isinstance(v, dict):
                    for cond2 in ("import", "default", "require"):
                        if isinstance(v.get(cond2), str):
                            entry = v[cond2]; break
                    if entry: break
    if not entry:
        entry = pkg.get("module") or pkg.get("main") or "index.js"
    if entry:
        entry = entry.lstrip("./")
    if rs_target:
        rs_target = rs_target.lstrip("./")
    return entry, has_rs, rs_target

def classify_package(pkg, files):
    """pkg: package.json dict. files: dict path->str (JS text) inside package root.
    Returns classification dict. Caller handles eligibility buckets that need
    network/metadata; this handles entry/BFS/class."""
    entry, has_rs, rs_target = resolve_entry(pkg)
    result = {"entry": entry, "has_react_server": has_rs,
              "react_server_target": rs_target,
              "react_server_same_as_entry": bool(rs_target and entry and rs_target == entry)}
    if not entry or entry not in files:
        # try common fallbacks
        for cand in ([entry + ".js", entry + ".mjs", entry + ".cjs",
                      entry + "/index.js"] if entry else []):
            if cand in files:
                entry = cand; result["entry"] = entry; break
        else:
            result.update({"bucket": "no_js_entry", "class": None})
            return result
    # BFS
    import posixpath
    visited, queue = [], [entry]
    seen = set()
    evidence = []
    entry_info = None
    while queue and len(visited) < 128:
        path = queue.pop(0)
        if path in seen or path not in files:
            continue
        seen.add(path)
        info = analyse_file(files[path])
        info["path"] = path
        if path == entry:
            entry_info = info
        visited.append(path)
        if info["use_client"] or info["use_server"]:
            evidence.append(info)  # boundary file itself: record, don't descend/count APIs
            continue
        evidence.append(info)
        base = posixpath.dirname(path)
        for mod in info["imports"]:
            if mod.startswith("."):
                target = posixpath.normpath(posixpath.join(base, mod))
                for cand in (target, target + ".js", target + ".mjs",
                             target + ".cjs", target + ".jsx",
                             target + "/index.js", target + "/index.mjs"):
                    if cand in files and cand not in seen:
                        queue.append(cand); break
    unprotected = [e for e in evidence if not e["use_client"] and not e["use_server"]]
    apis = sorted({a for e in unprotected for a in e["apis"]})
    diag = sorted({a for e in unprotected for a in e["diag_apis"]})
    class_comp = any(e["class_component"] for e in unprotected)
    create_ctx = any(e["create_context"] for e in unprotected)
    comp_ev = any(e["component_evidence"] for e in unprotected)
    misplaced = any(e["misplaced_use_client"] for e in evidence)
    entry_boundary = bool(entry_info and entry_info["use_client"])
    # react-server pointing at same file as entry is not protection
    rs_protects = has_rs and not result["react_server_same_as_entry"]
    protected = entry_boundary or rs_protects
    a1_trigger = create_ctx or class_comp or (comp_ev and bool(apis))
    if protected:
        cls = "B1" if entry_boundary else "B2"
    elif a1_trigger:
        cls = "A1"
    elif apis:
        cls = "A2"
    else:
        cls = "negative"
    result.update({
        "bucket": "eligible", "class": cls, "apis": apis, "diag_apis": diag,
        "class_component": class_comp, "create_context": create_ctx,
        "component_evidence": comp_ev, "entry_use_client": entry_boundary,
        "misplaced_use_client": misplaced, "files_visited": len(visited),
        "visited": visited,
        "evidence_files": [e["path"] for e in unprotected if e["apis"] or e["class_component"]],
    })
    return result

# ===== src/cli.py =====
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

# ===== scripts/collect.py =====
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

# ===== scripts/analyze.py =====
"""Stratified HT domain-ratio estimator + gates. Single source: summary.json."""
import json, os, math, sys
from collections import Counter, defaultdict
BASE = os.path.join(os.path.dirname(__file__), "..")
STRATA_N = {1: 200, 2: 1300, 3: 3500, 4: 10000}

def load(stage):
    p = os.path.join(BASE, "data", f"{stage}_rows.jsonl")
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []

def cluster(r):
    name = r["name"]
    if name.startswith("@"):
        return name.split("/")[0]
    return r.get("repo_owner") or (r.get("maintainers") or [name])[0] or name

def ht_ratio(rows, pred, domain, sample_n=None, strata_n=None):
    """Domain ratio R = Y/X with stratified Taylor SE + FPC.
    pred/domain: row->bool. Returns dict or None."""
    by = defaultdict(list)
    for r in rows:
        by[r["stratum"]].append(r)
    Y = X = 0.0
    parts = {}
    for h, rs in by.items():
        N = (strata_n or STRATA_N)[h]
        n = (sample_n or {}).get(h, len(rs))
        w = N / n
        yh = sum(1 for r in rs if pred(r)); xh = sum(1 for r in rs if domain(r))
        parts[h] = (N, n, w, yh, xh)
        Y += w * yh; X += w * xh
    if X == 0:
        return None
    R = Y / X
    var = 0.0
    for h, (N, n, w, yh, xh) in parts.items():
        rs = by[h]
        e = [(1.0 if pred(r) else 0.0) - R * (1.0 if domain(r) else 0.0) for r in rs]
        mean_e = sum(e) / n
        s2 = sum((v - mean_e) ** 2 for v in e) / (n - 1) if n > 1 else 0.0
        var += (N ** 2) * (1 - n / N) * s2 / n
    se = math.sqrt(var) / X
    return {"rate": R, "se": se, "ci95": [max(0.0, R - 1.96 * se), min(1.0, R + 1.96 * se)],
            "Y_hat": Y, "X_hat": X}


def fixed_pilot_ratio(pilot, main_rows, pred, domain):
    """Full-frame ratio: pilot counts fixed/known, main expands remaining
    frame (N_h-120) per stratum. Variance from main expansion only."""
    Y = X = 0.0
    for h, N in STRATA_N.items():
        nm = sum(1 for r in main_rows if r["stratum"] == h)
        w = (N - 120) / nm
        Y += sum(1 for r in pilot if r["stratum"] == h and pred(r)) + w * sum(1 for r in main_rows if r["stratum"] == h and pred(r))
        X += sum(1 for r in pilot if r["stratum"] == h and domain(r)) + w * sum(1 for r in main_rows if r["stratum"] == h and domain(r))
    if X == 0: return None
    R = Y / X; var = 0.0
    for h, N in STRATA_N.items():
        rs = [r for r in main_rows if r["stratum"] == h]; n = len(rs); Nr = N - 120
        if Nr <= n: continue
        e = [(1.0 if pred(r) else 0.0) - R * (1.0 if domain(r) else 0.0) for r in rs]
        me = sum(e) / n; s2 = sum((v - me) ** 2 for v in e) / (n - 1)
        var += Nr ** 2 * (1 - n / Nr) * s2 / n
    se = math.sqrt(var) / X
    return {"rate": R, "se": se, "ci95": [max(0.0, R-1.96*se), min(1.0, R+1.96*se)], "Y_hat": Y, "X_hat": X}

def diagnostics(pilot, main_rows):
    elig = [r for r in main_rows if r["bucket"] == "eligible"]
    memo = [r for r in elig if r["class"] == "A1" and set(r.get("apis", [])) <= {"useMemo", "useCallback"}]
    bfs = [r for r in elig if (r.get("files_visited") or 0) >= 128]
    mism = [r for r in elig if r.get("version") != r.get("latest_release_number")]
    frame = [json.loads(l) for l in open(os.path.join(BASE, "data", "frame.jsonl"))]
    def strat(rank): return 1 if rank <= 200 else 2 if rank <= 1500 else 3 if rank <= 5000 else 4
    cross = sum(1 for i, r in enumerate(sorted(frame, key=lambda r: -r["downloads"]), 1) if strat(i) != strat(r["rank"]))
    return {
        "memo_callback_only_a1_main": len(memo), "memo_callback_only_a1_pilot": sum(1 for r in pilot if r["bucket"]=="eligible" and r["class"]=="A1" and set(r.get("apis",[])) <= {"useMemo","useCallback"}),
        "memo_callback_only_names_main": [r["name"] for r in memo],
        "bfs128_main_eligible": len(bfs), "bfs128_main_classes": dict(Counter(r["class"] for r in bfs)),
        "version_mismatch_main_eligible": len(mism), "version_mismatch_main_a1": sum(1 for r in mism if r["class"]=="A1"),
        "frame_resort_cross_stratum": cross,
        "unknown_by_stratum_main": {str(h): sum(1 for r in main_rows if r["stratum"]==h and r["bucket"] in ("fetch_error","oversize","parse_error")) for h in STRATA_N},
        "unknown_pilot": sum(1 for r in pilot if r["bucket"] in ("fetch_error","oversize","parse_error")),
        "unknown_main": sum(1 for r in main_rows if r["bucket"] in ("fetch_error","oversize","parse_error")),
        "unknown_total": sum(1 for r in pilot+main_rows if r["bucket"] in ("fetch_error","oversize","parse_error")),
    }

def stage_stats(rows):
    elig = [r for r in rows if r["bucket"] == "eligible"]
    a1 = [r for r in elig if r["class"] == "A1"]
    est = ht_ratio(rows, lambda r: r["bucket"] == "eligible" and r["class"] == "A1",
                   lambda r: r["bucket"] == "eligible")
    a2 = ht_ratio(rows, lambda r: r["bucket"] == "eligible" and r["class"] == "A2",
                  lambda r: r["bucket"] == "eligible")
    recent_rows = [r for r in rows if (r.get("latest_release_published_at") or "") >= "2025-01-01"]
    sample_n = {h: sum(1 for r in rows if r["stratum"] == h) for h in STRATA_N}
    recent = ht_ratio(recent_rows,
                      lambda r: r["bucket"] == "eligible" and r["class"] == "A1",
                      lambda r: r["bucket"] == "eligible", sample_n=sample_n)
    # LOO over all A1 clusters, retaining all rows (cluster positives -> negative)
    clusters = sorted({cluster(r) for r in a1})
    loo_min, loo_worst = None, None
    for c in clusters:
        e = ht_ratio(rows,
                     lambda r, c=c: r["bucket"] == "eligible" and r["class"] == "A1" and cluster(r) != c,
                     lambda r: r["bucket"] == "eligible")
        if e and (loo_min is None or e["rate"] < loo_min):
            loo_min, loo_worst = e["rate"], c
    unknown = [r for r in rows if r["bucket"] in ("fetch_error", "oversize", "parse_error")]
    manski = None
    if elig:
        manski = [len(a1) / (len(elig) + len(unknown)),
                  (len(a1) + len(unknown)) / (len(elig) + len(unknown))]
    return {
        "n": len(rows), "buckets": dict(Counter(r["bucket"] for r in rows)),
        "eligible": len(elig),
        "classes": dict(Counter(r["class"] for r in elig)),
        "a1_raw": len(a1), "a1_raw_rate": len(a1) / len(elig) if elig else None,
        "a1_ht": est, "a2_ht": a2,
        "a1_clusters": len(clusters),
        "loo_min": loo_min, "loo_worst_cluster": loo_worst,
        "recent_n": len(recent_rows),
        "recent_eligible": sum(1 for r in recent_rows if r["bucket"] == "eligible"),
        "recent_a1_raw": sum(1 for r in recent_rows if r["bucket"] == "eligible" and r["class"] == "A1"),
        "recent_ht": recent,
        "unknown": len(unknown), "manski_raw": manski,
        "misplaced": sum(1 for r in elig if r.get("misplaced_use_client")),
        "diag_forwardref_memo_only": sum(1 for r in elig if r.get("diag_apis") and r["class"] in ("negative", "A2")),
        "api_counts": dict(Counter(a for r in a1 for a in r.get("apis", []))),
        "stratum_eligible": {str(h): sum(1 for r in elig if r["stratum"] == h) for h in STRATA_N},
        "stratum_a1": {str(h): sum(1 for r in a1 if r["stratum"] == h) for h in STRATA_N},
        "stratum_n": {str(h): sum(1 for r in rows if r["stratum"] == h) for h in STRATA_N},
    }

def main():
    pilot = load("pilot"); main_rows = load("main")
    ps = stage_stats(pilot) if pilot else None
    gates = {}
    if ps:
        gates = {
            "eligible_240_400": 240 <= ps["eligible"] <= 400,
            "a1_ht_ge_15": bool(ps["a1_ht"] and ps["a1_ht"]["rate"] >= 0.15),
            "ci_lower_ge_10": bool(ps["a1_ht"] and ps["a1_ht"]["ci95"][0] >= 0.10),
            "clusters_ge_40": ps["a1_clusters"] >= 40,
            "loo_ge_12": bool(ps["loo_min"] is not None and ps["loo_min"] >= 0.12),
            "recent_ge_12": bool(ps["recent_ht"] and ps["recent_ht"]["rate"] >= 0.12),
        }
    summary = {"project": "P117 RscBoundaryAudit",
               "frame": json.load(open(os.path.join(BASE, "data", "frame_meta.json"))),
               "pilot": ps, "pilot_gates": gates,
               "pilot_pass": bool(gates) and all(gates.values())}
    if main_rows:
        summary["main"] = stage_stats(main_rows)
        summary["pooled_descriptive"] = stage_stats(pilot + main_rows)
        # R2 (dot logic review): conditional / fixed-pilot inference + sensitivities
        a1 = lambda r: r["bucket"] == "eligible" and r["class"] == "A1"
        elig = lambda r: r["bucket"] == "eligible"
        unk = lambda r: r["bucket"] in ("fetch_error", "oversize", "parse_error")
        rem = {h: N - 120 for h, N in STRATA_N.items()}
        memo_names = {r["name"] for r in main_rows if a1(r) and set(r.get("apis", [])) <= {"useMemo", "useCallback"}}
        summary["revised_r2"] = {
            "estimand": "fixed-pilot full-frame: pilot counts fixed, main expands remaining frame N_h-120; conditional remaining-frame as sensitivity",
            "main_conditional_remaining_frame": ht_ratio(main_rows, a1, elig, strata_n=rem),
            "headline_fixed_pilot_full_frame": fixed_pilot_ratio(pilot, main_rows, a1, elig),
            "manski_weighted_fixed_pilot": [
                fixed_pilot_ratio(pilot, main_rows, a1, lambda r: elig(r) or unk(r))["rate"],
                fixed_pilot_ratio(pilot, main_rows, lambda r: a1(r) or unk(r), lambda r: elig(r) or unk(r))["rate"]],
            "memo_callback_only_sensitivity_original_weights": ht_ratio(main_rows, lambda r: a1(r) and r["name"] not in memo_names, elig),
            "memo_callback_only_sensitivity_conditional": ht_ratio(main_rows, lambda r: a1(r) and r["name"] not in memo_names, elig, strata_n=rem),
            "recent_fixed_pilot_index_proxy": fixed_pilot_ratio(pilot, main_rows,
                lambda r: a1(r) and (r.get("latest_release_published_at") or "") >= "2025-01-01",
                lambda r: elig(r) and (r.get("latest_release_published_at") or "") >= "2025-01-01"),
            "diagnostics": diagnostics(pilot, main_rows),
        }
    json.dump(summary, open(os.path.join(BASE, "summary.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1)[:6000])

if __name__ == "__main__":
    main()

# ===== scripts/audit.py =====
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

# ===== scripts/verify.py =====
"""Fail-closed verification against summary.json and raw rows."""
import json, os, sys, hashlib, zipfile
BASE = os.path.join(os.path.dirname(__file__), "..")
fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails.append(name)

S = json.load(open(os.path.join(BASE, "summary.json")))
frame = [json.loads(l) for l in open(os.path.join(BASE, "data", "frame.jsonl"))]
check("frame 15000 unique", len(frame) == 15000 and len({r['name'] for r in frame}) == 15000)
sha = hashlib.sha256(open(os.path.join(BASE, "data", "frame.jsonl"), "rb").read()).hexdigest()
check("frame sha matches summary", sha == S["frame"]["frame_sha256"])
for stage in ("pilot", "main"):
    p = os.path.join(BASE, "data", f"{stage}_rows.jsonl")
    if not os.path.exists(p): continue
    rows = [json.loads(l) for l in open(p)]
    s = S[stage]
    check(f"{stage} n", len(rows) == s["n"])
    check(f"{stage} eligible recount",
          sum(1 for r in rows if r["bucket"] == "eligible") == s["eligible"])
    check(f"{stage} A1 recount",
          sum(1 for r in rows if r["bucket"] == "eligible" and r["class"] == "A1") == s["a1_raw"])
    check(f"{stage} bucket closure", sum(s["buckets"].values()) == s["n"])
    check(f"{stage} class closure", sum(s["classes"].values()) == s["eligible"])
pilot = [json.loads(l) for l in open(os.path.join(BASE, "data", "pilot_rows.jsonl"))]
mp = os.path.join(BASE, "data", "main_rows.jsonl")
if os.path.exists(mp):
    main = [json.loads(l) for l in open(mp)]
    check("pilot/main disjoint", not ({r['name'] for r in pilot} & {r['name'] for r in main}))
    check("main allocation 80/307/307/306",
          [sum(1 for r in main if r['stratum'] == h) for h in (1,2,3,4)] == [80,307,307,306])
check("pilot gates all true", all(S["pilot_gates"].values()) and S["pilot_pass"])
for kind in ("pilot20", "pooled80", "excluded32"):
    p = os.path.join(BASE, "manual_audit", f"audit_{kind}.json")
    if os.path.exists(p):
        a = json.load(open(p))
        check(f"audit {kind} full agreement", a["agree"] == a["n"] and a["n"] > 0)
        check(f"audit {kind} notes present", all(c.get("note") for c in a["cases"]))
for doc in ("BRIEF.md", "RESULTS_SUMMARY.md", "RECORDS_DIGEST.md",
            "AUDIT_EVIDENCE.md", "README.md", "SPEC_FREEZE.md", "NOVELTY_REVIEW.md"):
    check(f"doc {doc}", os.path.exists(os.path.join(BASE, doc)))
brief = open(os.path.join(BASE, "BRIEF.md")).read()
if S.get("main"):
    check("brief headline rate", f"{100*S['revised_r2']['headline_fixed_pilot_full_frame']['rate']:.1f}%" in brief)
tex_p = os.path.join(BASE, "paper", "paper.tex")
if os.path.exists(tex_p):
    tex = open(tex_p).read()
    check("paper no bare >=", ">=" not in tex)
    check("paper headline", f"{100*S['revised_r2']['headline_fixed_pilot_full_frame']['rate']:.2f}" in tex if S.get("main") else True)
    check("paper conditional", f"{100*S['revised_r2']['main_conditional_remaining_frame']['rate']:.2f}" in tex)
    check("paper screening not defect", "screening signal" in tex and "ecosystem has largely chosen" not in tex and "The defect is silent" not in tex)
    check("paper manski weighted", f"{100*S['revised_r2']['manski_weighted_fixed_pilot'][0]:.1f}" in tex)
    check("paper pdf exists", os.path.exists(os.path.join(BASE, "paper", "paper.pdf")))
handoff = os.path.join(BASE, "handoff", "final-review-r3")
if os.path.isdir(handoff):
    files = sorted(os.listdir(handoff))
    check("handoff exactly 10 flat files", len(files) == 10 and
          all(os.path.isfile(os.path.join(handoff, f)) for f in files))
zips = [f for f in os.listdir(os.path.join(BASE, "release")) if f.endswith(".zip")]
if zips:
    z = zipfile.ZipFile(os.path.join(BASE, "release", zips[0]))
    check("zip readable, no egg-info", z.testzip() is None and
          not any("egg-info" in n for n in z.namelist()))
if S.get("revised_r2"):
    r=S["revised_r2"]; d=r["diagnostics"]
    check("r2 headline 39.52", abs(r["headline_fixed_pilot_full_frame"]["rate"]-0.3951669)<1e-6)
    check("r2 conditional 39.64", abs(r["main_conditional_remaining_frame"]["rate"]-0.3963906)<1e-6)
    check("r2 manski weighted", abs(r["manski_weighted_fixed_pilot"][0]-0.3733586)<1e-6 and abs(r["manski_weighted_fixed_pilot"][1]-0.4285462)<1e-6)
    check("r2 diagnostics", d["bfs128_main_eligible"]==32 and d["version_mismatch_main_eligible"]==64 and d["memo_callback_only_a1_main"]==6 and d["frame_resort_cross_stratum"]==22)
    res=open(os.path.join(BASE,"RESULTS_SUMMARY.md")).read()
    check("results screening/counterexamples", "screening signal" in res and "unused import" in res and "priority leaf" in res)
    check("r3 manski 26 unknowns", d["unknown_pilot"]==9 and d["unknown_main"]==17 and d["unknown_total"]==26 and "26 unknowns" in res)
    readme=open(os.path.join(BASE,"README.md")).read()
    check("r3 readme no fstring fragment", 'f"' not in readme and "if m else" not in readme and "39.5%" in readme)
    tex=open(os.path.join(BASE,"paper","paper.tex")).read()
    check("r3 paper labels", "26 unknown" in tex and "9 pilot and 17 main" in tex and "excluding \\texttt{use}" in tex and "main-only" in tex and "original $N_h$ weights" in tex and "fixed-pilot" in tex and "behavior" in tex and "behaviour" not in tex)
    nov=open(os.path.join(BASE,"NOVELTY_REVIEW.md")).read()
    check("r3 next citation verified", "server-and-client-components" in nov and "read in full 2026-12-26 (R3" in nov)
print(f"\n{len(fails)} failures")
sys.exit(1 if fails else 0)

# ===== scripts/build_docs.py =====
import json, os
BASE = os.path.join(os.path.dirname(__file__), "..")
S = json.load(open(os.path.join(BASE, "summary.json")))
def pct(x, d=1): return f"{100*x:.{d}f}%" if x is not None else "n/a"
def audit(kind):
    p = os.path.join(BASE, "manual_audit", f"audit_{kind}.json")
    return json.load(open(p)) if os.path.exists(p) else {"agree": 0, "n": 0, "cases": []}
p, m = S["pilot"], S.get("main")
pool = S.get("pooled_descriptive")
R = S.get("revised_r2", {})
D = R.get("diagnostics", {})
a20, a80, a32 = audit("pilot20"), audit("pooled80"), audit("excluded32")
verdict = "PASS" if S["pilot_pass"] and m else "NO-GO"

def stage_line(name, s):
    ht = s["a1_ht"]
    return (f"{name}: n={s['n']}, eligible {s['eligible']}, A1 raw {s['a1_raw']} "
            f"({pct(s['a1_raw_rate'])}), stratified HT {pct(ht['rate'])} "
            f"(95% CI {pct(ht['ci95'][0])} to {pct(ht['ci95'][1])}), "
            f"classes {s['classes']}, buckets {s['buckets']}.")

results = f"""# P117 RscBoundaryAudit — Results

Verdict (pilot gates): {'PASS' if S['pilot_pass'] else 'NO-GO'}.
Frame: ecosyste.ms API-return-order snapshot of 15,000 react dependents
(requested sort=downloads; 435 adjacent inversions; resorting by recorded
downloads would move 22 entries across strata),
SHA-256 {S['frame']['frame_sha256']}.

{stage_line('Pilot', p)}
Pilot gates: {S['pilot_gates']}; A1 clusters {p['a1_clusters']},
cluster-zeroing sensitivity minimum (positives of one cluster set to zero, all rows/denominator retained; not cluster removal) {pct(p['loo_min'])},
recent HT {pct(p['recent_ht']['rate'])} (recent eligible {p['recent_eligible']}).
"""
if m:
    results += f"""
{stage_line('Main', m)}
Main A1 clusters {m['a1_clusters']} (main-only count), cluster-zeroing minimum {pct(m['loo_min'])} (original N_h weights),
index-proxy recent (ecosyste.ms latest_release_published_at >=2025-01-01,
not necessarily the audited tarball version) fixed-pilot HT
{pct(R['recent_fixed_pilot_index_proxy']['rate'])} (main raw {m['recent_a1_raw']}/{m['recent_eligible']}).
R2 headline (fixed-pilot full-frame: pilot counts fixed, main expands
remaining frame N_h-120): {pct(R['headline_fixed_pilot_full_frame']['rate'])}
(CI {pct(R['headline_fixed_pilot_full_frame']['ci95'][0])} to {pct(R['headline_fixed_pilot_full_frame']['ci95'][1])}).
Conditional remaining-frame sensitivity: {pct(R['main_conditional_remaining_frame']['rate'])}
(CI {pct(R['main_conditional_remaining_frame']['ci95'][0])} to {pct(R['main_conditional_remaining_frame']['ci95'][1])}).
Original main weights ({pct(m['a1_ht']['rate'])}) are superseded: main was drawn
from N_h-120, not N_h. Weighted Manski (fixed-pilot) bounds
[{pct(R['manski_weighted_fixed_pilot'][0])}, {pct(R['manski_weighted_fixed_pilot'][1])}]
over {D['unknown_total']} unknowns ({D['unknown_pilot']} pilot + {D['unknown_main']} main; main strata {D['unknown_by_stratum_main']}); unweighted
raw bounds [{pct(m['manski_raw'][0])}, {pct(m['manski_raw'][1])}] for reference only,
misplaced use-client {m['misplaced']}, forwardRef/memo-only diagnostic
{m['diag_forwardref_memo_only']}.
A2 HT {pct(m['a2_ht']['rate'])} (reported separately, never in gates).
API counts among main A1: {m['api_counts']}.
Stratum eligible {m['stratum_eligible']}, stratum A1 {m['stratum_a1']},
stratum n {m['stratum_n']}.

{stage_line('Pooled (descriptive only, pilot was gate-conditional)', pool)}
"""
results += f"""
Audits (script-assisted refetch + reclassification, non-blind):
pilot {a20['agree']}/{a20['n']}, pooled {a80['agree']}/{a80['n']},
excluded {a32['agree']}/{a32['n']}.

Claim boundary: A1 is a frozen lexical/structural screening signal in shipped
tarballs (entry-reachable React API bindings + component evidence, no entry
"use client", no react-server condition elsewhere in exports). It is NOT a
measured defect, incompatibility, or runtime crash rate, and does not show
every export needs a wrapper or that adding a directive guarantees
compatibility. Known classifier limits (dot counterexamples, frozen core):
unused import of e.g. useState can trigger A1 (binding presence, not a call);
a react-server condition on an unrelated subpath, or pointing at a
nonexistent file, still yields B2; '"use client" + "";' (not a directive)
yields B1; JSX and API evidence can come from different reachable files;
files over 4 MiB or undecodable are skipped. B1/B2 are mutually exclusive
priority leaf classes (B1 checked first), not marginal frequencies of each
mechanism; no ecosystem-choice claim is made. BFS cap: {D['bfs128_main_eligible']}
main eligible hit 128 files {D['bfs128_main_classes']} (search truncation not
separated). Version mismatch: {D['version_mismatch_main_eligible']}/640 main eligible
audited tarball version differs from ecosyste.ms cached version
({D['version_mismatch_main_a1']} A1), so recent is an index-date proxy only.
useMemo/useCallback-only A1: pilot {D['memo_callback_only_a1_pilot']}, main
{D['memo_callback_only_a1_main']} {D['memo_callback_only_names_main']}; React 19.2
server/Flight supports these, so removing main six gives sensitivity
{pct(R['memo_callback_only_sensitivity_original_weights']['rate'])} (original weights) /
{pct(R['memo_callback_only_sensitivity_conditional']['rate'])} (conditional) -- a
sensitivity, not a corrected incompatibility rate. Example: react-markdown
documents server vs client exports; a root-tree hit does not imply each
export needs a wrapper. No bundler runtime was tested.
"""
open(os.path.join(BASE, "RESULTS_SUMMARY.md"), "w").write(results)

brief = f"""# P117 Brief

- Question: how often do shipped npm React packages reach client-only React
  APIs from their entry with no "use client" boundary and no react-server
  export condition?
- Frame: ecosyste.ms API-return-order snapshot, 15,000 react dependents
  (sort=downloads requested; 435 inversions, 22 cross-stratum on resort), stratified
  1-200 / 201-1500 / 1501-5000 / 5001-15000, SHA-256 {S['frame']['frame_sha256']}.
- Verdict: {verdict} (pilot gates {S['pilot_gates']}).
- Pilot: eligible {p['eligible']}/480, A1 HT {pct(p['a1_ht']['rate'])}
  (CI {pct(p['a1_ht']['ci95'][0])} to {pct(p['a1_ht']['ci95'][1])}),
  clusters {p['a1_clusters']}, cluster-zeroing {pct(p['loo_min'])}, index-proxy recent {pct(p['recent_ht']['rate'])}.
"""
if m:
    brief += f"""- R2 headline A1 screening-signal rate, fixed-pilot full-frame:
  {pct(R['headline_fixed_pilot_full_frame']['rate'])}
  (CI {pct(R['headline_fixed_pilot_full_frame']['ci95'][0])} to {pct(R['headline_fixed_pilot_full_frame']['ci95'][1])});
  conditional remaining-frame {pct(R['main_conditional_remaining_frame']['rate'])}
  (CI {pct(R['main_conditional_remaining_frame']['ci95'][0])} to {pct(R['main_conditional_remaining_frame']['ci95'][1])});
  main raw {m['a1_raw']}/{m['eligible']} = {pct(m['a1_raw_rate'])}.
  Weighted Manski [{pct(R['manski_weighted_fixed_pilot'][0])}, {pct(R['manski_weighted_fixed_pilot'][1])}].
  Pooled {pct(pool['a1_ht']['rate'])} descriptive only.
- A1 is a screening signal, not a defect/crash rate (see RESULTS_SUMMARY
  classifier counterexamples). A2 {pct(m['a2_ht']['rate'])} separate;
  B1 {m['classes']['B1']} / B2 {m['classes']['B2']} are priority leaf classes,
  not marginal mechanism frequencies.
- Audits pilot {a20['agree']}/{a20['n']}, pooled {a80['agree']}/{a80['n']},
  excluded {a32['agree']}/{a32['n']} (script-assisted, non-blind).
"""
brief += """- Limits: see RESULTS_SUMMARY (unused-import, subpath/nonexistent
  react-server, non-directive string, cross-file evidence, BFS-128
  truncation, version mismatch, index-date recent proxy, audit overlap).
  Audits check reproducibility not construct validity.
- R3 after Gemini polish/REVISE + humanizer; Manski over 26 unknowns (9 pilot + 17 main).
  Builder sends nothing, pushes nothing.
"""
open(os.path.join(BASE, "BRIEF.md"), "w").write(brief)

# Records digest: examples per class from main (or pilot)
rows = []
for stage in ("main", "pilot"):
    pp = os.path.join(BASE, "data", f"{stage}_rows.jsonl")
    if os.path.exists(pp):
        rows = [json.loads(l) for l in open(pp)]; break
digest = ["# Records Digest (examples per leaf class)\n"]
for cls in ("A1", "A2", "B1", "B2", "negative"):
    ex = [r for r in rows if r["bucket"] == "eligible" and r["class"] == cls][:8]
    digest.append(f"\n## {cls} ({sum(1 for r in rows if r['bucket']=='eligible' and r['class']==cls)})\n")
    for r in ex:
        digest.append(f"- {r['name']}@{r.get('version')} rank {r['rank']} stratum {r['stratum']} "
                      f"entry {r.get('entry')} apis {r.get('apis')} evidence {(r.get('evidence_files') or [])[:2]}")
for b in sorted({r["bucket"] for r in rows if r["bucket"] != "eligible"}):
    ex = [r for r in rows if r["bucket"] == b][:5]
    digest.append(f"\n## bucket {b} ({sum(1 for r in rows if r['bucket']==b)})\n")
    for r in ex:
        digest.append(f"- {r['name']} rank {r['rank']} stratum {r['stratum']}")
open(os.path.join(BASE, "RECORDS_DIGEST.md"), "w").write("\n".join(digest) + "\n")

ae = ["# Audit Evidence\n",
      "Method: script-assisted refetch of the shipped tarball, SHA-256 compared",
      "with collection, same classifier re-applied, per-case note after reading",
      "entry/apis/evidence fields. Non-blind; agreement shows reproducibility,",
      "not construct validity. Pilot20 and pooled80 overlap in 4 names "
      "(@tamagui/focusable, @radix-ui/react-use-layout-effect, next-themes, "
      "next-sanity); excluded32 contained no fetch_error/oversize unknowns.\n"]
for kind, a in (("pilot20", a20), ("pooled80", a80), ("excluded32", a32)):
    ae.append(f"\n## {kind}: {a['agree']}/{a['n']} agree\n")
    for c in a["cases"]:
        ae.append(f"- {c['name']} {c['bucket']}/{c['class']} agree={c['agree']} "
                  f"sha_match={c['tarball_sha_match']} — {c.get('note','')}")
open(os.path.join(BASE, "AUDIT_EVIDENCE.md"), "w").write("\n".join(ae) + "\n")

finding = (f"Fixed-pilot full-frame A1 screening rate {pct(R['headline_fixed_pilot_full_frame']['rate'])} "
           f"(CI {pct(R['headline_fixed_pilot_full_frame']['ci95'][0])} to {pct(R['headline_fixed_pilot_full_frame']['ci95'][1])}); "
           f"main raw {m['a1_raw']}/{m['eligible']}." if m else stage_line('Pilot', p))
readme = f"""# RscBoundaryAudit

Screen shipped npm React packages for a possible missing React Server
Components boundary signal: React API bindings reachable from the entry, with no
`"use client"` directive and no `react-server` export condition.

## Use

    python3 src/cli.py <package-directory|tarball.tgz|npm-package-name>

Exit 0 = clean or protected, 1 = A1 found, 2 = error.

## Finding (P117, 2026-12-26)

{finding}

A1 is a static screening signal only; not a defect or runtime crash rate.
See BRIEF.md, SPEC_FREEZE.md, RESULTS_SUMMARY.md, NOVELTY_REVIEW.md.
"""
open(os.path.join(BASE, "README.md"), "w").write(readme)
print("docs built", verdict)

# ===== scripts/build_paper.py =====
import json, os
BASE = os.path.join(os.path.dirname(__file__), "..")
S = json.load(open(os.path.join(BASE, "summary.json")))
p, m, pool = S["pilot"], S["main"], S["pooled_descriptive"]
R, D = S["revised_r2"], S["revised_r2"]["diagnostics"]
H = R["headline_fixed_pilot_full_frame"]; C = R["main_conditional_remaining_frame"]
def pc(x, d=1): return f"{100*x:.{d}f}\\%"
def ci(s): return f"{pc(s['a1_ht']['ci95'][0])} to {pc(s['a1_ht']['ci95'][1])}"
def ci2(e): return f"{pc(e['ci95'][0])} to {pc(e['ci95'][1])}"
tex = r"""\documentclass[11pt]{article}
\usepackage[margin=1in]{geometry}
\usepackage{booktabs,hyperref}
\title{A Client-Boundary Screening Signal in Shipped React Packages:\\A Stratified Audit of npm Tarballs}
\author{P117 RscBoundaryAudit}
\date{26 December 2026}
\begin{document}
\maketitle
\begin{abstract}
React documentation advises that third-party components using certain
React APIs should be placed behind a \texttt{"use client"} boundary or
exposed through a \texttt{react-server} conditional export
\cite{react,next}. We audited shipped tarballs drawn from a stratified
sample of a 15,000-package ecosyste.ms snapshot of \texttt{react}
dependents, ordered as returned by the API (a downloads sort was
requested, but the order is not an exact downloads ranking). Track A1 is a
frozen lexical and structural screening signal: entry-reachable React API
bindings with component evidence, no entry directive, and no
\texttt{react-server} condition in the export map. Treating pilot counts
as fixed and expanding the main sample over the remaining frame gives an
estimated A1 screening-signal rate of __H2__ among eligible packages
(95\% CI __HCI__; main raw __RAW__). The figure measures a static pattern
in shipped files. It is not a defect, incompatibility, or crash rate.
\end{abstract}

\section{Introduction}
The \texttt{"use client"} directive marks the boundary between Server and
Client Components \cite{react}. Next.js documentation gives the
consumer-side fix for a third-party component that uses client-only
features without the directive: wrap it in a Client Component, and it
advises library authors to mark entry points that rely on such features
\cite{next}. Lint rules can enforce the directive in author-controlled
source code, and Rollup plugins can prevent bundlers from stripping it
during builds \cite{preserve}. Neither measures what actually ships to
consumers. We measure a static screening signal in that artifact, the
published npm tarball. A hit does not establish that a package fails in a
Server Component, that every export needs a client wrapper, or that
adding a directive guarantees compatibility.

\section{Method}
The frame is a 15,000-package ecosyste.ms API-return-order snapshot of
\texttt{react} dependents (downloads sort requested) \cite{ecosystems},
frozen by SHA-256, stratified by returned rank
(1--200, 201--1,500, 1,501--5,000, 5,001--15,000). A pilot of 480
(120 per stratum, seed 117202601) had to pass frozen gates before the main
sample of 1,000 (80/307/307/306 per stratum, seed 117202699, disjoint from
the pilot; the top stratum was exhausted by design). For each package we
fetched the latest-version manifest and the shipped tarball (GET only, no
code execution). The entry was resolved through the export map, with
\texttt{module}, \texttt{main}, and \texttt{index.js} as fallbacks. We
followed relative imports through at most 128 files. A directive prologue
containing \texttt{"use client"} or \texttt{"use server"} stopped the
walk at that boundary. Frozen-list APIs counted when bound from
\texttt{'react'}; binding presence was enough, and no call had to be
verified. The list covers client hooks (excluding \texttt{use} and
\texttt{useId}), \texttt{createContext}, class
\texttt{Component} and \texttt{PureComponent}, and
\texttt{startTransition}. \texttt{forwardRef} and \texttt{memo} stayed
out of the headline under the frozen spec and were counted as a
diagnostic. A package is Track A1 when it has no entry
\texttt{"use client"} boundary and no \texttt{react-server} export
condition pointing to a different target, and it meets one of three
branches: (i) component evidence (JSX, \texttt{createElement}, or
jsx-runtime) together with at least one frozen-list API binding, (ii) a
\texttt{createContext} call, or (iii) a class component. Pure-hook
packages are Track A2 and are reported separately. The headline estimator
treats pilot counts as fixed and expands the main sample over the
remaining frame ($N_h-120$ per stratum). It is a stratified
Horvitz--Thompson domain ratio with Taylor-linearized standard errors and
a finite-population correction on the expansion. A conditional
remaining-frame estimate is reported as a sensitivity. The original
main-only weights ($N_h$) are superseded, since main was drawn from the
remaining frame. Twenty synthetic calibration cases passed 20/20 before
sampling.

\section{Results}
In the pilot, """ + str(p["eligible"]) + r""" of 480 sampled packages were
eligible. The A1 rate was """ + pc(p["a1_ht"]["rate"]) + r"""
(CI """ + ci(p) + r"""), spread over """ + str(p["a1_clusters"]) + r"""
publisher clusters. Zeroing one cluster's positives at a time, with the
denominator retained, left a minimum of """ + pc(p["loo_min"]) + r""". The
index-date-proxy recent subset gave """ + pc(p["recent_ht"]["rate"]) + r""".
All frozen gates passed.

The main sample had """ + str(m["eligible"]) + r""" eligible packages out of
1,000. The classes were A1 """ + str(m["classes"]["A1"]) + r""", A2
""" + str(m["classes"]["A2"]) + r""", leaf class B1 (entry directive,
checked first) """ + str(m["classes"]["B1"]) + r""", leaf class B2
(\texttt{react-server} condition in exports)
""" + str(m["classes"]["B2"]) + r""", and negative
""" + str(m["classes"]["negative"]) + r""". Table~\ref{tab:strata} breaks
the main sample down by stratum. The headline fixed-pilot full-frame A1
screening rate is __H2__ (CI __HCI__). The conditional remaining-frame
sensitivity is __C2__ (CI __CCI__). The main sample alone covers
__CLUST__ publisher clusters; that count is main-only. Zeroing any single
main cluster's positives, with the denominator retained, leaves at least
__LOO__ under the original $N_h$ weights. The recent subset uses the
ecosyste.ms latest-release date as an index-date proxy (from 2025-01-01;
the date need not match the audited tarball version). Its fixed-pilot
full-frame rate is __RECENT__ (main raw __RECENTRAW__). A2, the pure-hook
class with no component evidence, is __A2__ under the original weights and
is reported separately. Weighted Manski bounds over the __UNK__ unknown
rows (__UNKP__ pilot and __UNKM__ main) are [__M0__, __M1__]. These bounds
are not a sampling interval. Pooling pilot and main gives __POOL__
descriptively. B1 (__B1__) and B2 (__B2__) are mutually exclusive priority
leaf classes, not marginal frequencies of each mechanism, so no
ecosystem-choice claim follows.

\begin{table}[!htbp]\centering
\begin{tabular}{lrrr}
\toprule
Stratum (rank) & $n$ & Eligible & A1 raw\\
\midrule
1--200 & """ + str(m["stratum_n"]["1"]) + " & " + str(m["stratum_eligible"]["1"]) + " & " + str(m["stratum_a1"]["1"]) + r"""\\
201--1,500 & """ + str(m["stratum_n"]["2"]) + " & " + str(m["stratum_eligible"]["2"]) + " & " + str(m["stratum_a1"]["2"]) + r"""\\
1,501--5,000 & """ + str(m["stratum_n"]["3"]) + " & " + str(m["stratum_eligible"]["3"]) + " & " + str(m["stratum_a1"]["3"]) + r"""\\
5,001--15,000 & """ + str(m["stratum_n"]["4"]) + " & " + str(m["stratum_eligible"]["4"]) + " & " + str(m["stratum_a1"]["4"]) + r"""\\
\bottomrule
\end{tabular}
\caption{Main sample by returned-rank stratum.}
\label{tab:strata}
\end{table}

\section{Discussion}
Although a screening hit stays silent in many author builds, silence is
not proof of runtime failure. Some A1 packages may only be imported from
client code,
some document separate server and client exports (for example
\texttt{react-markdown}), and no bundler runtime was tested here. The
frozen classifier has known counterexamples. An unused import of, say,
\texttt{useState} can trigger A1, because binding presence counts rather
than a call. A \texttt{react-server} condition on an unrelated subpath, or
pointing at a nonexistent file, still yields B2. The non-directive
expression \texttt{"use client" + "";} yields B1. JSX and API evidence can
come from different reachable files. Files over 4\,MiB or undecodable are
skipped, and __BFS__ main eligible packages
hit the 128-file BFS cap (__BFSA1__ A1,
__BFSNEG__ negative,
__BFSA2__ A2), so search truncation
is not separated. In __VM__ of 640 main
eligible packages the audited tarball version differs from the ecosyste.ms
cached version (__VMA1__ A1), which is why
recency is only an index-date proxy. Six main A1 packages have only
\texttt{useMemo}/\texttt{useCallback} evidence; React 19.2 server and
Flight code supports those hooks, and removing the six gives
__MEMO1__
under original weights (__MEMO2__
conditional), a sensitivity rather than a corrected incompatibility rate.
Bundled or minified output can obscure React bindings, and subpath
exports were not audited as independent entry points. Conversely, \texttt{forwardRef}/\texttt{memo}
were excluded from A1 although React documentation treats them as
client-only; the diagnostic count relying only on those is
__DIAG__ in the main sample. Audits refetched
tarballs and re-ran the same classifier (script-assisted, non-blind), so
agreement shows reproducibility, not construct validity; pilot20 and
pooled80 overlap in four names, and excluded32 contained no unknown rows.
The frame is an API-return-order snapshot (435 adjacent download
inversions; resorting would move 22 entries across strata), not all of
npm and not an exact downloads ranking.

\section{Conclusion}
Roughly two in five eligible packages in this frame trigger the frozen
A1 screening signal (__H2__, CI __HCI__). The rate describes a static
pattern in shipped tarballs. It does not establish that those packages
crash, that all their exports lack a necessary boundary, that consumers
necessarily pay a repair cost, or that one directive line guarantees
compatibility. The accompanying CLI tool exits non-zero on A1 hits.
Maintainers can use it to screen a tarball before publication, then check
the runtime behavior in their target framework.

\begin{thebibliography}{9}
\bibitem{react} React. \texttt{'use client'} directive. \url{https://react.dev/reference/rsc/use-client} (read 2026-12-26).
\bibitem{next} Next.js. Server and Client Components; third-party components. \url{https://nextjs.org/docs/app/getting-started/server-and-client-components} (read 2026-12-26).
\bibitem{preserve} huozhi. rollup-preserve-directives. \url{https://github.com/huozhi/rollup-preserve-directives} (read 2026-12-26).
\bibitem{ecosystems} ecosyste.ms Packages API. \url{https://packages.ecosyste.ms/docs} (read 2026-12-26).
\end{thebibliography}
\end{document}
"""

for _k,_v in {
 "__H2__": pc(H["rate"],2), "__HCI__": ci2(H), "__C2__": pc(C["rate"],2), "__CCI__": ci2(C),
 "__RAW__": f"{m['a1_raw']}/{m['eligible']}", "__RECENT__": pc(R["recent_fixed_pilot_index_proxy"]["rate"]),
 "__RECENTRAW__": f"{m['recent_a1_raw']}/{m['recent_eligible']}", "__A2__": pc(m["a2_ht"]["rate"]),
 "__M0__": pc(R["manski_weighted_fixed_pilot"][0]), "__M1__": pc(R["manski_weighted_fixed_pilot"][1]),
 "__POOL__": pc(pool["a1_ht"]["rate"]), "__CLUST__": str(m["a1_clusters"]), "__LOO__": pc(m["loo_min"]),
 "__B1__": str(m["classes"]["B1"]), "__B2__": str(m["classes"]["B2"]),
 "__BFS__": str(D["bfs128_main_eligible"]), "__BFSA1__": str(D["bfs128_main_classes"].get("A1",0)),
 "__BFSNEG__": str(D["bfs128_main_classes"].get("negative",0)), "__BFSA2__": str(D["bfs128_main_classes"].get("A2",0)),
 "__VM__": str(D["version_mismatch_main_eligible"]), "__VMA1__": str(D["version_mismatch_main_a1"]),
 "__MEMO1__": pc(R["memo_callback_only_sensitivity_original_weights"]["rate"]),
 "__MEMO2__": pc(R["memo_callback_only_sensitivity_conditional"]["rate"]),
 "__DIAG__": str(m["diag_forwardref_memo_only"]), "__UNK__": str(D["unknown_total"]), "__UNKP__": str(D["unknown_pilot"]), "__UNKM__": str(D["unknown_main"]),
}.items(): tex = tex.replace(_k,_v)
os.makedirs(os.path.join(BASE, "paper"), exist_ok=True)
open(os.path.join(BASE, "paper", "paper.tex"), "w").write(tex)
print("paper tex written")
