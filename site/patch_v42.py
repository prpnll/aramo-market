"""v42: the hold bar's "Status" link. It was the browser's default dark blue on the dark-red bar (hard to read), and clicking it
only changed the URL: nothing listened for hash changes, so the page stayed on the same tab.
- Link now reads "Open the Status tab", white and underlined; clicking it switches to the Status tab and scrolls to the top.
- Any in-page link to a tab (#status, #ledger, ...) now switches tabs, via a hashchange listener.
- Unstyled links get a readable light blue instead of the browser default.

Input : site/worker/index.js as committed for v41 (sha256 f42cc823..., commit 13ead95).
Output: site/worker/index.js (v42), site/worker/patch_v42.flat.json. Page-only change.
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "f42cc8235974eb2ebf3a800bc047d300a1bc1173396f8be2daf3e20070336d7f"
src = subprocess.run(["git", "-C", str(ROOT), "show", "13ead95:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v41 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]


def sub(old, new):
    global s
    o, n = enc(old), enc(new)
    assert s.count(o) == 1, f"expected 1 match, found {s.count(o)}: {old[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


sub("""<a href="#status">Status</a>`}catch(e){}}""",
    """<a href="#status" class="hbl">Open the Status tab</a>`}catch(e){}}""")
sub("document.getElementById('tabs').addEventListener('click',",
    "const TABS=['hits','plays','scroll','bank','ledger','shop','alerts','status'];\n"
    "addEventListener('hashchange',()=>{const t=location.hash.slice(1);if(TABS.includes(t)&&t!==tab){setTab(t);scrollTo(0,0)}});\n"
    "document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href^=\"#\"]');if(!a)return;const t=a.getAttribute('href').slice(1);if(TABS.includes(t)){e.preventDefault();setTab(t);scrollTo(0,0)}});\n"
    "document.getElementById('tabs').addEventListener('click',")
sub(".holdbar{background:#3a1a1a;color:#ffb3ae;border:1px solid var(--bad);border-radius:10px;padding:10px 12px;margin:8px 0;font-size:14px}.holdbar b{color:#fff}",
    ".holdbar{background:#3a1a1a;color:#ffb3ae;border:1px solid var(--bad);border-radius:10px;padding:10px 12px;margin:8px 0;font-size:14px}.holdbar b{color:#fff}"
    ".holdbar a.hbl{color:#fff;font-weight:700;text-decoration:underline;text-underline-offset:3px;display:inline-block;padding:4px 0}a{color:#7db3ff}")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v42.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v42 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
