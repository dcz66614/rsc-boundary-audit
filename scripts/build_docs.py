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
