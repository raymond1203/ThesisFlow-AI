import json, re, subprocess, sys
from pathlib import Path


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


out = []
def p(s=""):
    out.append(s)

rc, head = run(["git", "rev-parse", "--short", "HEAD"])
rc, por = run(["git", "status", "--porcelain"])
p(f"$ git rev-parse --short HEAD -> {head}")
p(f"$ git status --porcelain -> {len(por.splitlines()) if por else 0} lines")

p("\n[DW6] phase at HEAD")
rc, hj = run(["git", "show", "HEAD:.claude/harness.json"])
p(f"phase = {json.loads(hj)['phase']}")
dec = Path("docs/decisions.md").read_text(encoding="utf-8")
p("D-42 row present = " + str(any(l.startswith("| D-42 |") for l in dec.splitlines())))

p("\n[DW1] problem definition")
pd = Path("docs/00-problem-definition.md").read_text(encoding="utf-8")
m = re.search(r"v1\.0[^\n]*", pd)
p("problem-definition first v1.0 mention: " + (m.group(0)[:80] if m else "NONE"))
d34 = [l for l in dec.splitlines() if l.startswith("| D-34 |")]
p("D-34 decider/status: " + (" | ".join(c.strip() for c in d34[0].split("|")[6:9]) if d34 else "NONE"))

p("\n[DW2] harness H-01~H-07")
hd = Path("docs/harness-design.md").read_text(encoding="utf-8")
h13 = [l for l in hd.splitlines() if l.startswith("## 13")]
p("harness-design 13 heading: " + (h13[0] if h13 else "NONE"))

p("\n[DW3] SRS: every requirement has an oracle")
srs = Path("docs/srs.md").read_text(encoding="utf-8")
lines = srs.splitlines()
for n in range(1, 12):
    rid = f"FR-{n:02d}"
    start = next(i for i, l in enumerate(lines) if l.startswith(f"### {rid} "))
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("### ") or lines[i].startswith("## ")), len(lines))
    tests = [l for l in lines[start:end] if re.match(r"\s*- T-\d{2}[a-z]", l)]
    p(f"{rid}: oracle lines = {len(tests)}")
for prefix, cnt in (("NFR", 9), ("IF", 5)):
    for n in range(1, cnt + 1):
        rid = f"{prefix}-{n:02d}"
        row = [l for l in lines if l.startswith(f"| {rid} |")]
        cells = [c.strip() for c in row[0].split("|")[1:-1]] if row else []
        oracle = cells[3] if len(cells) > 3 else ""
        p(f"{rid}: oracle cell length = {len(oracle)}")
sec5 = lines[next(i for i, l in enumerate(lines) if l.startswith("## 5.")):next(i for i, l in enumerate(lines) if l.startswith("## 6."))]
rows = [l for l in sec5 if l.startswith("| ") and not l.startswith("| v0 ") and not l.startswith("|---")]
bad = [l for l in rows if not re.search(r"\| *(유지|수정|제외|신규)", l)]
p(f"SRS 5 v0 rows = {len(rows)}, rows without 유지/수정/제외/신규 = {len(bad)}")
for l in bad:
    p("  " + l[:120])

p("\n[DW4] design traces requirement IDs")
des = Path("docs/design.md").read_text(encoding="utf-8")
ids = [f"FR-{n:02d}" for n in range(1, 12)] + [f"NFR-{n:02d}" for n in range(1, 10)] + [f"IF-{n:02d}" for n in range(1, 6)]
missing = [i for i in ids if i not in des]
p(f"requirement IDs in design.md: {len(ids) - len(missing)}/{len(ids)}; missing = {missing}")
for h in [l for l in des.splitlines() if l.startswith("## ")]:
    p("  " + h)

p("\n[DW5] inspection reports and responses")
for r in (1, 2, 3):
    for who in ("claude", "codex"):
        f = Path(f"docs/inspection/I-02-R{r}-{who}.md")
        last = [l for l in f.read_text(encoding="utf-8").splitlines() if l.strip()][-1] if f.exists() else "MISSING"
        p(f"{f.as_posix()}: {last}")
    f = Path(f"docs/inspection/I-02-R{r}-response.md")
    p(f"{f.as_posix()}: exists = {f.exists()}")

p("\n[checks]")
rc, t = run(["py", "-3", "-m", "unittest", "discover", "-s", ".claude/hooks/tests"])
p(f"$ py -3 -m unittest discover -s .claude/hooks/tests -> exit {rc}; " + " / ".join(l for l in t.splitlines() if l.startswith("Ran") or l in ("OK",) or l.startswith("FAILED")))
rc, t = run(["py", "-3", ".claude/hooks/harness.py", "scan-tree"])
p(f"$ py -3 .claude/hooks/harness.py scan-tree -> exit {rc}; {t.splitlines()[-1] if t else ''}")
rc, t = run(["gitleaks", "git", "--no-banner"])
p(f"$ gitleaks git --no-banner -> exit {rc}; " + " / ".join(l.split('  ')[-1].strip() for l in t.splitlines() if "scanned" in l or "leaks" in l))
rc, t = run(["git", "log", "--format=%B"])
n = len(re.findall(r"co-authored-by|generated with|noreply@anthropic", t, re.I))
p(f"$ git log --format=%B | AI author markers -> {n}")
rc, t = run(["git", "ls-files", "app", "frontend", "src", "tests"])
p(f"$ git ls-files app frontend src tests -> {len(t.splitlines()) if t else 0} files")

sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))
