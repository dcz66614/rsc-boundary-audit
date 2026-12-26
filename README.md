# RscBoundaryAudit

Screen shipped npm React packages for a possible missing React Server
Components boundary signal: React API bindings reachable from the entry, with no
`"use client"` directive and no `react-server` export condition.

## Use

    python3 src/cli.py <package-directory|tarball.tgz|npm-package-name>

Exit 0 = clean or protected, 1 = A1 found, 2 = error.

## Finding (P117, 2026-12-26)

Fixed-pilot full-frame A1 screening rate 39.5% (CI 34.8% to 44.3%); main raw 252/640.

A1 is a static screening signal only; not a defect or runtime crash rate.
See BRIEF.md, SPEC_FREEZE.md, RESULTS_SUMMARY.md, NOVELTY_REVIEW.md.
