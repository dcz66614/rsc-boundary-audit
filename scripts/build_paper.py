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
