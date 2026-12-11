"""v48: PIN sign-ins last 30 days instead of 1 year (Ryan, Dec 11 2026: "Ask every 30 days").
  - New sign-ins get a 30-day cookie.
  - Existing 1-year sign-ins are ended now: a cookie whose expiry is more than 30 days away was issued under the old rule and is
    refused, so every device asks for the PIN once and then every 30 days.

Input : site/worker/index.js as committed for v47 (commit 6cf5795). Output: v48 + patch_v48.flat.json.
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "c9c6b27d9ce2ac0122620c45bd7d564c40cb457b7658d6c6408a581cb652d555"
src = subprocess.run(["git", "-C", str(ROOT), "show", "6cf5795:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v47 code"
s = src
FLAT = []


def raw(old, new):
    global s
    assert s.count(old) == 1, f"expected 1 match, found {s.count(old)}: {old[:80]!r}"
    FLAT.append([old, new]); s = s.replace(old, new)


raw("const COOKIE = '__Host-ms', SESS_S = 365 * 86400,", "const COOKIE = '__Host-ms', SESS_S = 30 * 86400,   // v48: 30-day sign-ins (was 1 year)\n ")
raw("  if (!exp || !rnd || !sig || !(+exp > now())) return false;",
    "  if (!exp || !rnd || !sig || !(+exp > now())) return false;\n  if (+exp > now() + SESS_S + 60) return false;      // v48: a cookie from the old 1-year rule is refused, so the PIN is asked again")
raw("the bare URL asks for Ryan's PIN once, then sets a 1-year HttpOnly session cookie.",
    "the bare URL asks for Ryan's PIN, then sets a 30-day HttpOnly session cookie (v48; was 1 year).")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v48.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v48 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
