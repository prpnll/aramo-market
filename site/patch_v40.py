"""v40: Scroll tab, "Start a scroll job": a Reset all fields button, and a plain-language label for the gain field.

"Gain L / I / G" becomes "Points per pass (L / I / G)" with a note under the form: how many points the stat goes up each
time a Lesser / Intermediate / Greater scroll passes (filled in for you). Reset clears every field, the play pick, the item
pick and its info box, and puts the gains back to 1/2/3.

Input : site/worker/index.js as committed for v39 (sha256 5013d7bc..., commit c97588a).
Output: site/worker/index.js (v40), site/worker/patch_v40.flat.json. Page-only change.
Run   : python3 -I site/patch_v40.py
"""
import hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site/worker/index.js"
EXPECT = "5013d7bcc4ecbdd4c1bc303160b4e0e686ca49b0a6dec6a0d8a6cadb35eb0e03"
src = subprocess.run(["git", "-C", str(ROOT), "show", "c97588a:site/worker/index.js"], capture_output=True, check=True).stdout.decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest() == EXPECT, "source is not the live v39 code"
s = src
FLAT = []
enc = lambda t: json.dumps(t)[1:-1]


def sub(old, new):
    global s
    o, n = enc(old), enc(new)
    assert s.count(o) == 1, f"expected 1 match, found {s.count(o)}: {old[:80]!r}"
    FLAT.append([o, n]); s = s.replace(o, n)


sub("""<div><label for="sjg">Gain L / I / G</label><input id="sjg" placeholder="1/2/3" autocomplete="off"></div>
 <button class="full" id="sjgo">Start job</button>""",
    """<div><label for="sjg">Points per pass (L / I / G)</label><input id="sjg" placeholder="1/2/3" autocomplete="off" aria-describedby="sjgnote"></div>
 <div class="full note" id="sjgnote">Points per pass: how much the stat goes up each time a scroll passes, for Lesser / Intermediate / Greater. 2/4/6 means +2, +4 or +6. It fills in when you pick an item or play.</div>
 <button class="full" id="sjgo">Start job</button><button class="full sec" id="sjreset" type="button">Reset all fields</button>""")

sub("""msg.textContent='Fill in item, stat, starting roll, slots and gains.'""",
    """msg.textContent='Fill in item, stat, starting roll, slots and points per pass.'""")

sub("""document.addEventListener('focusin',e=>{if(e.target&&e.target.id==='sjitem')eqGet().catch(()=>{})});""",
    """document.addEventListener('focusin',e=>{if(e.target&&e.target.id==='sjitem')eqGet().catch(()=>{})});
document.addEventListener('click',e=>{if(!e.target||!e.target.closest||!e.target.closest('#sjreset'))return;e.preventDefault();
 eqSel=null;sugL=[];sugShow(false);['#sjitem','#sjstat','#sjroll','#sjslots','#sjbase','#sjbud'].forEach(i=>{const x=$(i);if(x){x.value='';if(i==='#sjbase')x.placeholder=''}});
 $('#sjg').value='1/2/3';$('#sjplay').value='';$('#sjinfo').innerHTML='';const m=$('#sjmsg');if(m){m.className='msg';m.textContent='Cleared.'}});""")

OUT.write_text(s, encoding="utf-8")
sha = hashlib.sha256(s.encode()).hexdigest()
t = src
for o, n in FLAT:
    t = t.replace(o, n)
assert hashlib.sha256(t.encode()).hexdigest() == sha
(ROOT / "site/worker/patch_v40.flat.json").write_text(json.dumps(FLAT), encoding="utf-8")
print("v40 written", len(s), "bytes, sha256", sha, "edits", len(FLAT))
