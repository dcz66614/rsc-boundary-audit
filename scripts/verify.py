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
