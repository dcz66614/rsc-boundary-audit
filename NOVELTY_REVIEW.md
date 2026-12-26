# P117 RscBoundaryAudit — Novelty / Prior-Art Review

Read date for all web sources below: **2026-12-26**. Each entry states whether the
page itself was opened and read, or only a search-result snippet was seen. Snippet-only
claims are labelled as such and are not treated as verified reads.

## Proposed measurement (as briefed)

Static audit of **shipped npm tarballs** from a stratified sample of the top-15,000
`react` dependents by downloads, measuring packages that use client-only React APIs
(hooks, `createContext`, class `Component`) but ship neither a `"use client"` boundary
nor a `react-server` conditional export.

## Verdict

**No direct duplicate measurement was found** in the searches run on 2026-12-26
(queries listed at the end). The neighbouring prior art falls into four mechanism
classes, none of which measures prevalence in shipped artifacts:

1. **Authoring-time lint** (ESLint plugin) — prevents the defect in one's own source.
2. **Build-time preservation** (Rollup plugins) — stops a bundler stripping a directive
   that was authored.
3. **App-level performance audits** (WebAudits.pro) — the *opposite* defect
   (directive placed too high) in deployed applications, not missing directives in libraries.
4. **Normative documentation** (React / Next.js) — establishes that the boundary is
   expected, and explicitly notes many npm components still lack it, but gives no count.

The defensible novelty claim is therefore narrow and should be worded as such:
*an ecosystem prevalence measurement over shipped tarballs, with a downloads-stratified
denominator, jointly checking client-only API use against both escape hatches
(`"use client"` boundary and `react-server` export fork).* It is **not** novel to
detect a missing directive in a single codebase, nor to state that the problem exists.

## Prior art, item by item

### 1. roginfarrer / eslint-plugin-react-server-components — snippet only

- Source: https://www.rogin.dev/work (search snippet, read 2026-12-26; the GitHub
  repository itself was **not** opened — searches did not return it directly).
- Snippet describes it as an "Experiment in making an ESLint rule for enforcing
  'use client' in client components (and warning if it's not needed)."
- Mechanism distinction: this is a per-file lint over **source the author controls**,
  run before publish. It has no population, no denominator, and cannot see the failure
  mode P117 targets — a directive that exists in source but is stripped by
  bundling/minification, or was never added because the library predates RSC.
  It also flags the inverse defect (unnecessary directive), which P117 does not measure.
- Limit: rule internals, maintenance status, and adoption were not verified; do not
  cite details beyond the one-line description above without opening the repo.

### 2. Directive-preservation Rollup plugins — name correction + partial read

The brief conflates two similarly named plugins; they are different projects:

- **huozhi/rollup-preserve-directives** (no "-plugin-"): GitHub page opened and read
  2026-12-26 — https://github.com/huozhi/rollup-preserve-directives . README (read in
  full on that page): "A rollup plugin helps preserving shebang and string directives
  in your code"; requires Rollup 4 or 5; exposes directive info to other plugins via
  `this.getModuleInfo` / `moduleParsed`. Created 2023-07-08 per page metadata.
- **rollup-plugin-preserve-directives** (Ephem): seen only via search snippets
  (npm.io mirror https://npm.io/package/rollup-plugin-preserve-directives and a blog
  post https://www.misha.wtf/blog/rollup-server-components , both snippet-only).
  Snippets say it preserves directives only with `preserveModules: true`, because
  Rollup otherwise removes module-level directives such as `'use client'`, and that
  its motivator was libraries wanting to ship both Server and Client Components
  without separate entrypoints.

- Mechanism distinction (both): these are **remediation tooling for one build step**.
  They assume the directive was authored and only stop Rollup discarding it. They do
  not detect packages that never authored a directive, do not inspect published
  tarballs, and produce no prevalence number. Their existence is, however, evidence
  for a P117 design point: source-level presence ≠ shipped presence, which is exactly
  why auditing tarballs rather than repositories is the right unit.

### 3. WebAudits.pro Next.js report — page read in full

- Source: https://webaudits.pro/audit/nextjs (opened and read 2026-12-26).
- What it claims: 180 production Next.js 14/15 applications tested; "68% suffered
  from prolonged client hydration latency exceeding 400ms due to misplaced
  'use client' directives and un-split client dependencies," attributed to a
  "Web Audits Laboratory Dataset (Modern React Architecture Report 2026)".
  Its flaw #1 is "Monolithic Client Component Trees" — directive at root layouts.
- Mechanism distinction: opposite direction and different unit. It measures
  **over-marking** (boundary too high → excess client JS / hydration cost) in
  **deployed applications**; P117 measures **under-marking** (no boundary at all)
  in **published libraries**, where the consequence is an import-time/render error
  in a Server Component, not latency. No npm packages, tarballs, or export
  conditions are examined.
- Honest limit: the page as read contains no methodology, sampling frame, dataset,
  or per-site data behind the 180 / 68% figures; it is a marketing/audit-sales page.
  Cite it only as "a commercial audit page asserts…", never as a verified measurement,
  and do not use its numbers as a baseline for P117.

### 4. arXiv:2504.03884 — abstract only

- Source: http://arxiv.science/abs/2504.03884 (abstract page opened and read
  2026-12-26; full text **not** read). Kaitao Chen, 2025-04-04, "Improving Front-end
  Performance through Modular Rendering and Adaptive Hydration (MRAH) in React
  Applications."
- Abstract proposes an islands-inspired modular rendering + adaptive hydration
  pattern for React/Next.js apps, compares against progressive/partial hydration and
  RSC, and states "Evaluation of the approach is left for future work."
- Mechanism distinction: an application architecture proposal about *when to hydrate*,
  with no empirical evaluation per its own abstract, and nothing about npm library
  packaging, missing directives, or export conditions. It is background on hydration
  cost only; it does not anticipate P117's measurement.

### 5. React documentation on `'use client'` — page read in full

- Source: https://react.dev/reference/rsc/use-client (opened and read 2026-12-26).
- Establishes the normative rule P117 operationalises:
  - `'use client'` at the very top of a file (single/double quotes, not backticks)
    marks the module **and its transitive dependencies** as client code; the boundary
    is in the module dependency tree, not the render tree.
  - Server Components "cannot use most Hooks" and cannot support event handlers.
  - "Using third-party libraries": components using `createContext`; `react` /
    `react-dom` Hooks **excluding `use` and `useId`**; `forwardRef`; `memo`;
    `startTransition`; or client APIs "must run on the client". RSC-compatible
    libraries "will already include `'use client'` markers of their own"; otherwise
    the consumer must add their own Client Component wrapper.
- Design implications for P117 (from this read, not from snippets):
  - The client-only API set is wider than the brief's hooks/`createContext`/class
    `Component` (add `forwardRef`, `memo`, `startTransition`), and `use`/`useId`
    must be excluded from the hook set or they will generate false positives.
  - A missing directive is only a defect for modules **reachable as an entry from
    server code**; a hook-using internal module behind a marked entry is fine.
    Tarball audit must therefore resolve entry points / export map reachability,
    not flag any file in the tarball that merely contains a hook.

### 6. Next.js documentation — official pages read (R3 verified)

- Official page opened and read 2026-12-26:
  https://nextjs.org/docs/messages/class-component-in-server-component — states
  `React.Component` and `React.PureComponent` "only works in Client Components" and
  gives adding `'use client'` as a fix. This grounds including class components
  (incl. `PureComponent`) in P117's client-only set.
- The third-party-packages guidance is on the official page
  https://nextjs.org/docs/app/getting-started/server-and-client-components
  (read in full 2026-12-26 (R3 verification); page lastUpdated 2026-11-25).
  Its "Third-party components" section says a component using client-only
  features without the directive works inside a Client Component, errors
  when used directly in a Server Component, and can be fixed by a
  consumer-side wrapper; its library-author advice is to add the directive
  to entry points that rely on client-only features, noting some bundlers
  strip it. The page gives no prevalence count. The older mirror snippet
  wording ("many components from npm packages...") was not found on the
  current official page and is not relied on.
- Mechanism distinction: documentation describes the gap and the wrapper fix with no
  denominator. Quantifying the screening signal over a defined population is
  P117's contribution.

### 7. `react-server` conditional export — RFC snippet only

- Source: React RFC #0227 "server-module-conventions," seen as search snippets
  (https://react.dossie.rs/0227 and https://react.dossie.rs/0227/pr/247 , snippet-only;
  RFC full text not read).
- Snippets: package.json conditional exports let an import fork implementation
  between server and client; the `"react-server"` condition "applies only [in] React
  Server Component environments"; it also underpins poisoned imports
  (`server-only` / `client-only` packages).
- Design implication: presence of a `react-server` key is not by itself proof of
  RSC safety — it may resolve to a server-safe implementation, to the same client
  code, or to an error stub (`client-only` pattern). P117 should classify the
  resolved target, not just the key's presence, and report the three cases separately.
- Limit: current framework support/semantics of the condition were not verified
  against primary framework docs in this review beyond the snippets above.

### 8. Ecosystem-wide measurement search — none found

Searches on 2026-12-26 for an existing prevalence measurement returned only:
single-package anecdotes (maintainers discovering their own package shipped without
the directive, e.g. search snippets from hashnode/dev.to-style posts), single-repo
guard scripts (e.g. a `check-use-client.mjs` in one component library, snippet-only),
app-level audit marketing (item 3), and unrelated npm ecosystem studies (security /
dependency-graph work with no RSC content). No study was found that samples npm React
libraries and reports the share lacking a client boundary. This is absence of evidence
from the queries below, not proof of absence — the claim must stay "no direct duplicate
found in searches on 2026-12-26," not "first ever."

## Mechanism-level distinction summary

| Prior art | Unit | Artifact | Direction | Population / denominator |
|---|---|---|---|---|
| ESLint plugin (roginfarrer) | file | own source, pre-publish | missing + unnecessary | none |
| Rollup preserve-directives (huozhi; Ephem) | module/bundle | build output of one package | stripping of authored directive | none |
| WebAudits.pro | deployed app | production sites (claimed n=180) | misplaced/too-high boundary → hydration cost | claimed, method undisclosed |
| arXiv:2504.03884 | app architecture | proposal, no evaluation | hydration scheduling | none |
| React / Next.js docs | module / package | normative guidance | missing boundary → error | qualitative, no count |
| **P117** | **package entry** | **shipped tarball** | **missing boundary + no `react-server` fork, despite client-only APIs** | **stratified top-15k react dependents by downloads** |

## Risks to the novelty claim / validity notes for the design

1. **Wrapper-only libraries**: some packages intentionally require a consumer wrapper
   (documented as such). Counting them as defects without checking README/docs
   overstates the gap; at minimum report them as a separate class if detectable.
2. **Reachability**: flag only client-only API use reachable from a published entry
   that a Server Component could import; internal modules behind a marked boundary,
   test/story files in the tarball, and non-entry chunks must not count.
3. **API-set precision**: exclude `use`/`useId`; include `forwardRef`/`memo`/
   `startTransition`/`PureComponent` per docs read above — or explicitly scope them
   out and say so, since the docs define the defect more broadly than the brief.
4. **`react-server` target classification**: key presence ≠ safety (see item 7).
5. **Directive placement validity**: a `"use client"` string not at the top of the
   entry module (or in backticks, or after imports) is not a boundary; conversely a
   banner-injected directive in the shipped entry is valid even if source lacked it —
   another reason the tarball is the right artifact.
6. **Downloads stratification**: downloads weight CI/mirror traffic; state the
   sampling frame and date, and report both package-share and download-weighted share
   if the headline number is download-weighted.

## Searches run (2026-12-26)

- `roginfarrer eslint-plugin-react-server-components use client`
- `"eslint-plugin-react-server-components" github use-client rule`
- `"roginfarrer" eslint react server components github`
- `huozhi rollup-plugin-preserve-directives use client`
- `WebAudits.pro Next.js report use client`
- `arXiv 2504.03884 React Server Components`
- `React docs use client directive react-server export condition library`
- `"react-server" condition package.json exports React Server Components docs`
- `Next.js docs third-party libraries use client directive npm package`
- `site:nextjs.org docs server client components third-party packages use client`
- `npm packages missing use client directive measurement survey React libraries percent`
- `"use client" npm libraries audit ecosystem how many packages`

Pages opened and read in full: react.dev `'use client'` reference; huozhi
rollup-preserve-directives GitHub README; webaudits.pro/audit/nextjs;
arxiv.science abstract for 2504.03884; nextjs.org class-component error page.
Everything else above is search-snippet level and labelled as such.

## R2 claim narrowing (2026-12-26)
Novelty claim is only: no direct duplicate found for this frozen
screening-signal measurement over shipped tarballs in the stated frame.
A1 is not a defect/incompatibility prevalence; wording above about
"missing boundary" describes the screening pattern, not proven failure.
