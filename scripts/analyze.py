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
