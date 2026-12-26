# P117 RscBoundaryAudit — Results

Verdict (pilot gates): PASS.
Frame: ecosyste.ms API-return-order snapshot of 15,000 react dependents
(requested sort=downloads; 435 adjacent inversions; resorting by recorded
downloads would move 22 entries across strata),
SHA-256 01d5f40f33711f02589d090d650cc39ea1248516127eb07c4cd17f3292fe2f75.

Pilot: n=480, eligible 321, A1 raw 116 (36.1%), stratified HT 39.1% (95% CI 31.4% to 46.8%), classes {'negative': 125, 'B1': 52, 'A2': 21, 'A1': 116, 'B2': 7}, buckets {'no_react_dependency': 64, 'eligible': 321, 'non_runtime_or_tooling': 58, 'no_js_entry': 18, 'deprecated_or_no_stable': 10, 'fetch_error': 8, 'oversize': 1}.
Pilot gates: {'eligible_240_400': True, 'a1_ht_ge_15': True, 'ci_lower_ge_10': True, 'clusters_ge_40': True, 'loo_ge_12': True, 'recent_ge_12': True}; A1 clusters 95,
cluster-zeroing sensitivity minimum (positives of one cluster set to zero, all rows/denominator retained; not cluster removal) 36.9%,
recent HT 39.7% (recent eligible 273).

Main: n=1000, eligible 640, A1 raw 252 (39.4%), stratified HT 39.5% (95% CI 34.6% to 44.3%), classes {'A2': 46, 'negative': 261, 'B1': 74, 'B2': 7, 'A1': 252}, buckets {'no_react_dependency': 171, 'eligible': 640, 'non_runtime_or_tooling': 91, 'no_js_entry': 61, 'deprecated_or_no_stable': 20, 'fetch_error': 15, 'oversize': 2}.
Main A1 clusters 192 (main-only count), cluster-zeroing minimum 37.2% (original N_h weights),
index-proxy recent (ecosyste.ms latest_release_published_at >=2025-01-01,
not necessarily the audited tarball version) fixed-pilot HT
42.8% (main raw 211/507).
R2 headline (fixed-pilot full-frame: pilot counts fixed, main expands
remaining frame N_h-120): 39.5%
(CI 34.8% to 44.3%).
Conditional remaining-frame sensitivity: 39.6%
(CI 34.7% to 44.6%).
Original main weights (39.5%) are superseded: main was drawn
from N_h-120, not N_h. Weighted Manski (fixed-pilot) bounds
[37.3%, 42.9%]
over 26 unknowns (9 pilot + 17 main; main strata {'1': 0, '2': 0, '3': 1, '4': 16}); unweighted
raw bounds [38.4%, 40.9%] for reference only,
misplaced use-client 5, forwardRef/memo-only diagnostic
15.
A2 HT 5.8% (reported separately, never in gates).
API counts among main A1: {'useEffect': 180, 'useState': 173, 'Component': 56, 'createContext': 127, 'useCallback': 131, 'useContext': 123, 'useMemo': 139, 'useReducer': 29, 'useRef': 167, 'useImperativeHandle': 40, 'useSyncExternalStore': 27, 'useLayoutEffect': 73, 'PureComponent': 14, 'useInsertionEffect': 12, 'startTransition': 5, 'useDeferredValue': 1, 'useOptimistic': 1}.
Stratum eligible {'1': 54, '2': 217, '3': 185, '4': 184}, stratum A1 {'1': 9, '2': 95, '3': 77, '4': 71},
stratum n {'1': 80, '2': 307, '3': 307, '4': 306}.

Pooled (descriptive only, pilot was gate-conditional): n=1480, eligible 961, A1 raw 368 (38.3%), stratified HT 39.4% (95% CI 35.3% to 43.4%), classes {'negative': 386, 'B1': 126, 'A2': 67, 'A1': 368, 'B2': 14}, buckets {'no_react_dependency': 235, 'eligible': 961, 'non_runtime_or_tooling': 149, 'no_js_entry': 79, 'deprecated_or_no_stable': 30, 'fetch_error': 23, 'oversize': 3}.

Audits (script-assisted refetch + reclassification, non-blind):
pilot 20/20, pooled 80/80,
excluded 32/32.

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
mechanism; no ecosystem-choice claim is made. BFS cap: 32
main eligible hit 128 files {'negative': 12, 'A2': 1, 'A1': 19} (search truncation not
separated). Version mismatch: 64/640 main eligible
audited tarball version differs from ecosyste.ms cached version
(25 A1), so recent is an index-date proxy only.
useMemo/useCallback-only A1: pilot 5, main
6 ['react-to-print', '@tamagui/collapsible', '@servicetitan/log-service', '@graphysdk/theme-shiny', '@backstage-community/plugin-kafka', '@atlaskit/media-image']; React 19.2
server/Flight supports these, so removing main six gives sensitivity
38.0% (original weights) /
38.1% (conditional) -- a
sensitivity, not a corrected incompatibility rate. Example: react-markdown
documents server vs client exports; a root-tree hit does not imply each
export needs a wrapper. No bundler runtime was tested.
