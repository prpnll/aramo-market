"""v44: ledger Undo window 90 s -> 15 s (Ryan's request). Applies to "+ Log" entries and the row status buttons; the Undo bar
counts down from the server's apply_after, so it follows automatically. Entries already queued keep the time they were given.

Input : site/worker/index.js as committed for v43 (commit 3ed6733).
Output: site/worker/index.js (v44), site/worker/patch_v44.flat.json.
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "5f0501f11f5e0c03b66c4d411d81fab8329a213b7637776103865e5d83299e0c"
src = subprocess.run(["git", "-C", str(ROOT), "show", "3ed6733:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v43 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]


def raw(o, n):
    global s
    assert s.count(o) == 1, f"expected 1 match, found {s.count(o)}: {o[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


raw("const MANUAL_UNDO_S = 90,", "const MANUAL_UNDO_S = 15,")
raw(enc("Goes into the ledger 90 s after you log it; Undo works until then."), enc("Goes into the ledger 15 s after you log it; Undo works until then."))
raw(enc("straight to the ledger after a 90 s undo window."), enc("straight to the ledger after a 15 s undo window (v44; was 90 s)."))

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v44.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v44 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
