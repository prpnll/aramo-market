"""Row schema and validator for the intent audit."""
import json
import os
import re

VERDICTS = {"met", "partly", "not yet", "UNKNOWN"}
THEMES = {"data", "alerts", "scrolling plays", "recovery", "ledger", "site",
          "cost", "how-we-work"}
SECRET_RE = re.compile(r"[A-Za-z0-9_\-.]{32,}")
TEXT_FIELDS = ("quote", "today", "where_looked")


def load_rows(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _looks_secret(s):
    for m in SECRET_RE.finditer(s or ""):
        tok = m.group(0)
        if re.search(r"[A-Za-z]", tok) and re.search(r"\d", tok):
            return True
    return False


def validate_row(row, stage):
    errs = []
    rid = row.get("id", "?")
    if not row.get("id"):
        errs.append("missing id")
    if not (row.get("quote") or "").strip():
        errs.append(f"{rid}: missing quote")
    srcs = row.get("sources") or []
    if not srcs or not all(s.get("doc") and s.get("locator") for s in srcs):
        errs.append(f"{rid}: sources need doc and locator")
    if row.get("theme") not in THEMES:
        errs.append(f"{rid}: bad theme {row.get('theme')!r}")
    d = row.get("drift")
    if d is not None and not (d.get("summary_doc") and d.get("what_changed")):
        errs.append(f"{rid}: drift needs summary_doc and what_changed")
    for f in TEXT_FIELDS:
        if _looks_secret(row.get(f)):
            errs.append(f"{rid}: {f} contains a secret-like string")
    if stage == "final":
        v = row.get("verdict")
        if v not in VERDICTS:
            errs.append(f"{rid}: bad or missing verdict {v!r}")
        if not (row.get("today") or "").strip():
            errs.append(f"{rid}: missing today")
        if v == "UNKNOWN" and not (row.get("where_looked") or "").strip():
            errs.append(f"{rid}: UNKNOWN needs where_looked")
        ev = row.get("evidence") or []
        if any(not (e.get("ref") and e.get("checked_at")) for e in ev):
            errs.append(f"{rid}: evidence needs ref and checked_at")
        if v == "met" and not any(e.get("ref", "").startswith("snapshot/") for e in ev):
            errs.append(f"{rid}: met needs snapshot evidence")
        if v in ("partly", "not yet") and not ev and not (row.get("where_looked") or "").strip():
            errs.append(f"{rid}: {v} needs evidence or where_looked")
    return errs


SNAP_SECRET_RE = re.compile(r"[A-Za-z0-9]{20,}")


def scan_snapshot(snapshot_dir):
    """Secret-like runs (20+ letters-and-digits) in snapshot files; returns 'file: token-prefix' strings."""
    hits = []
    if not os.path.isdir(snapshot_dir):
        return hits
    for name in sorted(os.listdir(snapshot_dir)):
        with open(os.path.join(snapshot_dir, name), encoding="utf-8", errors="replace") as f:
            for tok in SNAP_SECRET_RE.findall(f.read()):
                if re.search(r"[A-Za-z]", tok) and re.search(r"\d", tok):
                    hits.append(f"{name}: secret-like {tok[:6]}…")
    return hits


def validate_all(rows, stage, snapshot_dir):
    errs = []
    if stage == "final":
        errs.extend(scan_snapshot(snapshot_dir))
    ids = [r.get("id") for r in rows]
    seen = set()
    for i in ids:
        if i in seen:
            errs.append(f"duplicate id {i}")
        seen.add(i)
    for r in rows:
        errs.extend(validate_row(r, stage))
        for c in r.get("conflicts_with") or []:
            if c not in seen:
                errs.append(f"{r.get('id')}: conflicts_with unknown id {c}")
        for e in r.get("evidence") or []:
            ref = e.get("ref", "")
            if ref.startswith("snapshot/"):
                p = os.path.join(snapshot_dir, ref[len("snapshot/"):])
                if not os.path.isfile(p):
                    errs.append(f"{r.get('id')}: evidence file missing {ref}")
    return errs
