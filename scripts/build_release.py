import os, zipfile, hashlib, shutil
BASE = os.path.join(os.path.dirname(__file__), "..")
INCLUDE = [
 "BRIEF.md","SPEC_FREEZE.md","NOVELTY_REVIEW.md","RESULTS_SUMMARY.md",
 "RECORDS_DIGEST.md","AUDIT_EVIDENCE.md","README.md","summary.json",
 "src/core.py","src/cli.py","scripts/fetch_frame.py","scripts/collect.py",
 "scripts/analyze.py","scripts/audit.py","scripts/build_docs.py",
 "scripts/build_release.py","scripts/verify.py","scripts/build_paper.py","tests/test_core.py",
 "data/frame.jsonl","data/frame_meta.json","data/pilot_sample.jsonl",
 "data/pilot_rows.jsonl","data/main_sample.jsonl","data/main_rows.jsonl",
 "manual_audit/audit_pilot20.json","manual_audit/audit_pooled80.json",
 "manual_audit/audit_excluded32.json","paper/paper.tex","paper/paper.pdf",
]
# SOURCE_BUNDLE.py: concatenated source for flat review pack
bundle = []
for rel in ("src/core.py", "src/cli.py", "scripts/collect.py",
            "scripts/analyze.py", "scripts/audit.py", "scripts/verify.py",
            "scripts/build_docs.py", "scripts/build_paper.py"):
    bundle.append(f"# ===== {rel} =====\n" + open(os.path.join(BASE, rel)).read())
open(os.path.join(BASE, "SOURCE_BUNDLE.py"), "w").write("\n".join(bundle))
INCLUDE.append("SOURCE_BUNDLE.py")

sums = []
for rel in INCLUDE:
    p = os.path.join(BASE, rel)
    if os.path.exists(p):
        sums.append(f"{hashlib.sha256(open(p,'rb').read()).hexdigest()}  {rel}")
open(os.path.join(BASE, "release", "SHA256SUMS"), "w").write("\n".join(sums) + "\n")
INCLUDE.append("release/SHA256SUMS")

zpath = os.path.join(BASE, "release", "rsc-boundary-audit-p117-pass.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for rel in INCLUDE:
        p = os.path.join(BASE, rel)
        if os.path.exists(p):
            z.write(p, rel)
print(zpath, os.path.getsize(zpath),
      hashlib.sha256(open(zpath, "rb").read()).hexdigest(),
      len(zipfile.ZipFile(zpath).namelist()), "files")

# handoff r3: exactly 10 flat files
h = os.path.join(BASE, "handoff", "final-review-r3")
shutil.rmtree(h, ignore_errors=True); os.makedirs(h)
for rel in ("BRIEF.md","SPEC_FREEZE.md","summary.json","RESULTS_SUMMARY.md",
            "NOVELTY_REVIEW.md","RECORDS_DIGEST.md","AUDIT_EVIDENCE.md",
            "paper/paper.tex","paper/paper.pdf","SOURCE_BUNDLE.py"):
    shutil.copy(os.path.join(BASE, rel), os.path.join(h, os.path.basename(rel)))
print("handoff", sorted(os.listdir(h)))
