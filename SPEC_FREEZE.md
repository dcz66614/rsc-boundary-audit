# P117 RscBoundaryAudit — Spec Freeze (2026-12-26, before pilot outcomes)

Ideation: Gemini, 2026-12-26 12:06 GMT (conversation 10617260e1cf45c4).
Question: among shipped npm React packages, how often does the published
entry reach client-only React APIs with no `"use client"` boundary and no
`react-server` export condition — the silent contract that builds and
publishes green in Vite/Rollup/tsup/Storybook/SPA use, then fails when
imported into a React Server Component (Next.js App Router / React 19)?

## Frame
- ecosyste.ms unauthenticated GET
  `packages.ecosyste.ms/api/v1/registries/npmjs.org/packages/react/dependent_packages?sort=downloads&order=desc`,
  top 15,000 unique package names, frozen with SHA-256.
- Strata by download rank: S1 1–200, S2 201–1,500, S3 1,501–5,000,
  S4 5,001–15,000. Population sizes 200 / 1,300 / 3,500 / 10,000.
- Sampled package: GET `registry.npmjs.org/<name>/latest` (version
  manifest), then shipped tarball `dist.tarball`. GET only, no login, no
  code execution, ≤2 req/s aggregate target per host pool, tarball
  ≤32 MiB, single analysed file ≤4 MiB, HTTP 429 = hard stop.

## Eligibility (100% bucket closure)
Eligible: latest version not deprecated; not `@types/*`; not pure tooling
or React-Native-only by the frozen name rules in `src/core.py`
(eslint/babel/webpack/rollup-plugin/vite-plugin/jest-*/@testing-library/
react-native patterns); `react` in dependencies or peerDependencies of the
shipped package.json; entry resolves (exports "." conditions
react-server→import→default→require, else module, else main, else
index.js) to a JS file inside the tarball; entry decodes as UTF-8.
Other buckets: deprecated_or_no_stable, non_runtime_or_tooling,
no_react_dependency, no_js_entry, oversize, fetch_error, parse_error.

## Classification (single core, collect/analyze/CLI/tests share it)
- BFS local relative imports from entry, ≤128 files; do not descend into
  a file whose directive prologue contains `"use client"` (boundary) or
  `"use server"`.
- Client-only APIs, only when bound from `'react'` (named import,
  namespace/default member, CJS require/destructure): useState, useEffect,
  useLayoutEffect, useInsertionEffect, useReducer, useRef, useMemo,
  useCallback, useContext, useTransition, useDeferredValue,
  useSyncExternalStore, useImperativeHandle, useActionState,
  useOptimistic, createContext, Component, PureComponent, startTransition.
  Excluded by design: forwardRef, memo, use, useId, lazy, Suspense.
- Track A1 (headline): no entry `"use client"` and no `react-server`
  export condition, AND (createContext call, OR class extends
  Component/PureComponent, OR (JSX / createElement / jsx-runtime evidence
  AND client-API use)) in reachable unprotected files.
- Track A2 (reported separately, never in gates): client-API use without
  component evidence, no boundary.
- Track B diagnostics: B1 entry `"use client"`; B2 `react-server` export
  condition; B3 misplaced `"use client"` (present but not in prologue).
- Negative: eligible, none of the above.
- Claim boundary: static lexical/structural evidence in shipped files.
  Not a runtime crash rate; bundlers may add boundaries downstream, and
  some A1 packages may never be imported from a Server Component.

## Calibration
20 synthetic cases (non-sample) covering A1/A2/B1/B2/B3/negative,
CJS/ESM, re-export chains, boundary stop, misplaced directive.
Must be 20/20 before pilot sampling.

## Pilot and gates (all must pass, else honest NO-GO)
- Pilot n=480: 120 per stratum, seed 117202601, without replacement.
- Eligible count in [240, 400].
- Stratified (Horvitz–Thompson domain ratio over eligible) A1 ≥ 15.0%
  and stratified FPC 95% CI lower bound ≥ 10.0%.
- ≥40 distinct publisher clusters among A1 positives (scope, else repo
  owner, else first maintainer).
- Leave-one-cluster-out (all clusters, all rows retained) weighted A1
  minimum ≥ 12.0%.
- Recent subset (latest release ≥2025-01-01) weighted A1 ≥ 12.0%.
- Manual audit 20 cases across leaf classes, 20/20 agreement
  (script-assisted refetch + per-case notes, non-blind, disclosed).
- A2 never rescues a failed gate. No re-sampling after seeing outcomes.

## Main (only if pilot passes)
- n=1,000 fresh sample, seed 117202699, 250 per stratum, disjoint from
  pilot. Headline = main-only stratified estimate; pooled pilot+main is
  descriptive only (pilot was gate-conditional).
- Manski bounds for fetch_error/oversize/parse_error unknowns.
- Audits: pilot20, pooled80, excluded32 (script-assisted, non-blind).

## Deliverables if PASS
Runnable CLI `rsc-boundary-audit` (pkg name / tarball / directory;
exit 0 clean, 1 A1 found, 2 error), paper (pdflatex, visual check),
verify script fail-closed against summary.json, release zip with
SHA256SUMS, Drive folder under `agent project auto`, FACTORY_INDEX
pull-diff-merge, handoff pack of exactly 10 flat files. No GitHub push,
no review send by builder. Paper pipeline afterwards (parent): dot
GPT-6.2 Astra logic review → Gemini polish → humanizer.

## Amendment 2026-12-26 (before any main outcome)
Main allocation corrected: stratum S1 has only 200 packages and pilot took
120, so 250 disjoint main draws from S1 are impossible. Main n=1,000 is
allocated S1=80 (census of the remainder), S2=307, S3=307, S4=306, seed
117202699, disjoint from pilot. Estimator weights use stratum population
and realised per-stratum sample sizes. Pilot gates unchanged.

## Amendment R2 2026-12-26 (dot GPT-6.2 Astra logic review REVISE)
No re-sampling, frozen classifier/counts unchanged. Inference corrected:
headline is fixed-pilot full-frame (pilot counts fixed, main expands
remaining frame N_h-120) 39.52% CI 34.8-44.3; conditional remaining-frame
39.64% CI 34.7-44.6 sensitivity; original main N_h weights superseded.
Weighted Manski [37.3%, 42.9%]. A1 renamed a frozen screening signal, not
a defect/incompatibility/crash rate. Classifier counterexamples, BFS-128
truncation (32 main eligible), version mismatch (64/640), index-date
recent proxy, useMemo/useCallback-only sensitivity (38.0% original
weights), B1/B2 priority leaf classes, cluster-zeroing (not removal),
API-return-order frame (435 inversions, 22 cross-stratum on resort), and
audit overlap (4 names; excluded32 no unknowns) disclosed in paper/results.

## Amendment R3 2026-12-26 (Gemini polish + REVISE, humanizer)
No re-sampling, frozen classifier/counts/gates unchanged. Gemini polish
sentences applied to the paper and a humanizer pass run over the prose;
numbers and claim boundaries unchanged. Corrections: weighted Manski
bounds are over 26 unknowns (9 pilot + 17 main), not 17; the Next.js
third-party guidance was verified on the official
server-and-client-components page (read in full 2026-12-26, lastUpdated
2026-11-25) and the unverified mirror "many" wording dropped; the
build_docs README f-string fragment fixed at the generator; Method now
states the A1 branches exactly (component evidence AND a frozen-list API
binding, or a createContext call, or a class component), hooks exclude
use/useId, entry fallback chain and directive-prologue rule stated;
cluster-zeroing 37.2% labelled original N_h weights, 192 clusters labelled
main-only, recent 42.8% labelled fixed-pilot index-date proxy.
