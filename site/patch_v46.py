"""v46: the Alerts tab shows the alert guard (server/ops/guard.py, spec docs/superpowers/specs/2026-12-10-alert-guard-design.md).
  - Each alert row gets a badge: "guard 228k" (the guard's price limit) or "guard: held", and under the name the guard's
    reason ("market falling ~9%/day", "holding 4 unsold ...", "UNKNOWN: ..."). While the guard runs watch-only the line ends
    "watch-only: not applied". Rows without guard data (guard stopped or not deployed) show nothing new.

Input : site/worker/index.js as committed for v45 (commit 4ffc355). Output: v46 + patch_v46.flat.json. Page-only change.
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "639b0d3fe23652cba54d8056b920e9927b398614fff3ac726989054444caa53b"
src = subprocess.run(["git", "-C", str(ROOT), "show", "4ffc355:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v45 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]


def sub(old, new):
    global s
    o, n = enc(old), enc(new)
    assert s.count(o) == 1, f"expected 1 match, found {s.count(o)}: {old[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


# ---- Alerts: guard badge + reason
sub("""  const pr=a.profit===null||a.profit===undefined?'<b style""",
    """  const gTag=a.guard_mode?`<span class="badge ${a.guard_cap_now===null||a.guard_cap_now===undefined?'warn':'ok'}" title="Alert guard${a.guard_mode==='watch'?' (watch-only: not applied)':''}">${a.guard_cap_now===null||a.guard_cap_now===undefined?'guard: held':'guard '+fmt(a.guard_cap_now)}</span>`:'';
  const gWhy=a.guard_mode&&a.guard_reason?`<div class="meta" style="margin:4px 0 0">${esc(a.guard_reason)}${a.guard_mode==='watch'?' · watch-only: not applied':''}</div>`:'';
  const pr=a.profit===null||a.profit===undefined?'<b style""")
sub("""<span class="badge ${a.active?'ok':''}">${a.active?'active':'off'}</span>${planTag}</td>""",
    """<span class="badge ${a.active?'ok':''}">${a.active?'active':'off'}</span>${planTag}${gTag}${gWhy}</td>""")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v46.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v46 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
