# P117 Brief

- Question: how often do shipped npm React packages reach client-only React
  APIs from their entry with no "use client" boundary and no react-server
  export condition?
- Frame: ecosyste.ms API-return-order snapshot, 15,000 react dependents
  (sort=downloads requested; 435 inversions, 22 cross-stratum on resort), stratified
  1-200 / 201-1500 / 1501-5000 / 5001-15000, SHA-256 01d5f40f33711f02589d090d650cc39ea1248516127eb07c4cd17f3292fe2f75.
- Verdict: PASS (pilot gates {'eligible_240_400': True, 'a1_ht_ge_15': True, 'ci_lower_ge_10': True, 'clusters_ge_40': True, 'loo_ge_12': True, 'recent_ge_12': True}).
- Pilot: eligible 321/480, A1 HT 39.1%
  (CI 31.4% to 46.8%),
  clusters 95, cluster-zeroing 36.9%, index-proxy recent 39.7%.
- R2 headline A1 screening-signal rate, fixed-pilot full-frame:
  39.5%
  (CI 34.8% to 44.3%);
  conditional remaining-frame 39.6%
  (CI 34.7% to 44.6%);
  main raw 252/640 = 39.4%.
  Weighted Manski [37.3%, 42.9%].
  Pooled 39.4% descriptive only.
- A1 is a screening signal, not a defect/crash rate (see RESULTS_SUMMARY
  classifier counterexamples). A2 5.8% separate;
  B1 74 / B2 7 are priority leaf classes,
  not marginal mechanism frequencies.
- Audits pilot 20/20, pooled 80/80,
  excluded 32/32 (script-assisted, non-blind).
- Limits: see RESULTS_SUMMARY (unused-import, subpath/nonexistent
  react-server, non-directive string, cross-file evidence, BFS-128
  truncation, version mismatch, index-date recent proxy, audit overlap).
  Audits check reproducibility not construct validity.
- R3 after Gemini polish/REVISE + humanizer; Manski over 26 unknowns (9 pilot + 17 main).
  Builder sends nothing, pushes nothing.
