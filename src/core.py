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
