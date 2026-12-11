"""v47: the PIN is the first roadblock (Ryan, Dec 11 2026). Nothing on aramoflips.com can be read without the PIN session.
  - Without the session cookie, the page (/ and the private /t/<token>/ link) shows the existing PIN sign-in form instead of the
    site, and every /api call, read or write, answers 401 login_required. (v31 had opened all reads to anyone.)
  - Still open, because they hold no data and the browser fetches them without a cookie: the service worker, the app manifest,
    the app icons, the item-icon stylesheet and robots.txt. Server paths (/box, /hook, switch/feed links) keep their own secrets.
  - Page: if an /api call comes back 401 (session expired or the PIN was changed), the page reloads, which shows the sign-in form.
  - Sessions still last 1 year; changing the PIN signs every device out.

Input : site/worker/index.js as committed for v46 (commit 6c3cdfa). Output: v47 + patch_v47.flat.json.
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "00980456cc50017fd002c7194a8de77948645f859b33379ea264884672b339f3"
src = subprocess.run(["git", "-C", str(ROOT), "show", "6c3cdfa:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v46 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]


def raw(old, new):
    global s
    assert s.count(old) == 1, f"expected 1 match, found {s.count(old)}: {old[:80]!r}"
    FLAT.append([old, new]); s = s.replace(old, new)


def sub(old, new):
    raw(enc(old), enc(new))


# ---- server: every non-open root/token route needs the session
raw("""      // v31: reads (GET/HEAD) open to anyone at the root and the token path; any other method needs the PIN session cookie.
      const isRead = req.method === 'GET' || req.method === 'HEAD';
      const authed = (!isRead || sub === '/api/me') ? await hasSession(req, env) : false;
      if (!isRead && !authed) return J({ error: 'login_required' }, 401);""",
    """      // v47: the PIN is the first roadblock. Only ROOT_OPEN (service worker, manifest, app icons: no data) loads without the PIN session;
      // the page shows the sign-in form instead, and every /api call, read or write, answers 401. (v31 had opened all reads.)
      const isRead = req.method === 'GET' || req.method === 'HEAD';
      const open = ROOT_OPEN.includes(sub);
      const authed = open ? false : await hasSession(req, env);
      if (!open && !authed) { if (isRead && sub === '/') return loginPage(env, 200); return J({ error: 'login_required' }, 401); }""")
raw("// v31: \"complete readability with no editability\". Every response carries X-Robots-Tag; reads are open; every write needs the PIN session.",
    "// v47: every response carries X-Robots-Tag; everything but the no-data app files needs the PIN session (v31's open reads are closed).")

# ---- page: an expired session reloads into the sign-in form
sub("""<script>
fetch('api/me',{cache:'no-store'})""",
    """<script>
{const of=window.fetch;window.fetch=async(...a)=>{const r=await of(...a);if(r.status===401&&!window.__relog){try{const j=await r.clone().json();if(j&&j.error==='login_required'){window.__relog=1;location.reload()}}catch(_){}}return r}}
fetch('api/me',{cache:'no-store'})""")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v47.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v47 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
