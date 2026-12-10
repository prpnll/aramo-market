#!/usr/bin/env python3
"""Pull taps from the relay, log each to decisions.jsonl, and act on them. GATE (config.json "ledger_gate") IS OFF:
while off, nothing is written anywhere in the ledger world; it only prints/records what it WOULD do.

  Bought  -> /workspace/maple/ledger_add.py buy --item N --price P --qty Q --tag flip --status OPEN
             --variant "<roll label>" --alert-id ID --time 'YYYY-MM-DD HH:MM'(Berlin, tap time)
             gate off: adds --dry-run (prints the row + cash change, writes nothing). Never passes --second-copy/--repeat-ok.
             stdout is parsed for "REJECTED duplicate:" / "REJECTED second copy:" and shown on the phone card.
  Missed  -> gate on: append a row to briefs/missed_alerts.csv (flock). gate off: only prints the row.
  Ignored -> decisions.jsonl only. Never touches the ledger.
The ledger itself is only ever written by ledger_add.py (journal row, BANKROLL cash row, backup, lock).

  ledger_bridge.py pull [--once]     pull taps from relay_base (config.json) every pull_interval_s
  ledger_bridge.py manual [--once]   only the manual-entry part (testing)

Manual entries (v14, site '+ Log' sheet): after the 90 s undo window the relay hands due entries to manual_once(), which runs
ledger_add.py with --ref manual-<id>. Ryan's decision (2026-12-08): manual entries are written regardless of ledger_gate.
Test only with BRIDGE_LEDGER / BRIDGE_JOURNAL set to copies (passed to ledger_add.py as --ledger / --journal).
"""
from __future__ import annotations
import argparse, csv, fcntl, json, os, subprocess, sys, time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from common import HERE, MAPLE, cfg, relay

BERLIN = ZoneInfo("Europe/Berlin")
DECISIONS = HERE / "decisions.jsonl"
DRY_LOG = HERE / "dry_run_ledger.log"
CURSOR = HERE / "bridge_cursor.json"
MISSED = MAPLE / "briefs" / "missed_alerts.csv"
LEDGER_ADD = MAPLE / "ledger_add.py"


def gate_on() -> bool:
    return cfg().get("ledger_gate") is True


def stamp(ts: int, fmt: str) -> str:
    return datetime.fromtimestamp(ts, BERLIN).strftime(fmt)


def buy_cmd(t: dict, dry: bool) -> list[str]:
    cmd = [sys.executable, str(LEDGER_ADD), "buy", "--item", t["name"], "--price", str(int(t["price"])), "--qty", str(int(t["qty"])),
           "--tag", "flip", "--status", "OPEN", "--variant", t.get("label") or "",
           "--time", stamp(t["at"], "%Y-%m-%d %H:%M")]
    if t.get("alert_id"):                                   # push-ingested hits may not carry an alert id until the poller enriches them
        cmd += ["--alert-id", str(t["alert_id"])]   # HIT minute (mesos.watch `at`), Berlin
    return cmd + (["--dry-run"] if dry else [])


def already_logged(t: dict) -> str | None:
    """Read-only: same alert_id + same HIT minute already in ledger.csv (alert-id column + 'bought ~HH:MM' note) or in decisions.jsonl
    (an earlier Bought for this alert/minute that actually wrote the ledger; dry runs don't count). Returns where it was found, else None."""
    aid, minute = str(t["alert_id"]), stamp(t["at"], "%Y-%m-%d %H:%M")
    day, hhmm_ = minute[:10], minute[11:16]
    import csv as _csv
    with open(MAPLE / "ledger.csv", newline="", encoding="utf-8") as f:
        rows = list(_csv.reader(f))
    hdr = [h.strip() for h in rows[0]]
    ia, idate, ivar = hdr.index("alert id"), hdr.index("date"), hdr.index("variant")
    for i, r in enumerate(rows[1:], start=2):
        r = r + [""] * (len(hdr) - len(r))
        if r[ia].strip() == aid and r[idate].strip() == day and f"bought ~{hhmm_}" in r[ivar]:
            return f"ledger.csv line {i}"
    if DECISIONS.exists():
        for line in DECISIONS.read_text().splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("action") == "bought" and d.get("ledger_written") is True and str(d.get("alert_id")) == aid and d.get("hit_minute") == minute \
                    and d.get("tap_id") != t["id"]:
                return "decisions.jsonl"
    return None


def do_bought(t: dict) -> tuple[bool, str, bool]:
    """Returns (ok, card text, ledger_written)."""
    where = already_logged(t)
    if where:
        print(f"[bridge] SKIP tap {t['id']}: alert {t['alert_id']} hit minute {stamp(t['at'], '%Y-%m-%d %H:%M')} already logged ({where})", flush=True)
        return False, f"already logged ({where})", False
    dry = not gate_on()
    cmd = buy_cmd(t, dry)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    out = (r.stdout + r.stderr).strip()
    shown = " ".join(c if " " not in c else repr(c) for c in cmd[1:])
    print(f"[bridge] {'DRY-RUN ' if dry else ''}{shown}\n{out}\n", flush=True)
    if dry:
        with open(DRY_LOG, "a") as f:
            f.write(f"--- {stamp(int(time.time()), '%Y-%m-%d %H:%M:%S')} tap {t['id']}\n$ ledger_add.py {shown}\n{out}\n")
    for line in out.splitlines():
        if line.startswith(("REJECTED duplicate:", "REJECTED second copy:")):
            return False, line[:380], False                      # shown on the card; not decided by exit code alone
    if r.returncode != 0:
        return False, ("ledger_add failed: " + (out.splitlines() or ["no output"])[-1])[:380], False
    if dry:
        cash = next((ln.split("cash ")[1].split(" after")[0] for ln in out.splitlines() if "BANKROLL" in ln and "cash " in ln), "?")
        return True, f"dry run OK (gate off): would log buy at hit minute {stamp(t['at'], '%H:%M')}, cash → {cash}", False
    return True, "logged to ledger", True


def missed_row(t: dict) -> list:
    when = stamp(t["at"], "%Y-%m-%d %H:%M:%S CET")
    return [stamp(t["ts"], "%Y-%m-%d %H:%M:%S CET"), t["alert_id"], t["name"], t.get("label") or "—", t["unit_price"], t.get("cap") or "",
            t["owner"], f"ch{t['channel']}r{t['room']}", when, when, "0.0", "missed", "", "Ryan tapped Missed (hits page)"]


def do_missed(t: dict) -> tuple[bool, str]:
    row = missed_row(t)
    if not gate_on():
        print("[bridge] DRY-RUN would append to briefs/missed_alerts.csv:", json.dumps(row, ensure_ascii=False), flush=True)
        with open(DRY_LOG, "a") as f:
            f.write(f"--- tap {t['id']}\nwould append to missed_alerts.csv: {json.dumps(row, ensure_ascii=False)}\n")
        return True, "dry run OK (gate off): would add to missed log"
    with open(MISSED, "a", newline="") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        csv.writer(f).writerow(row)
    return True, "added to missed log"


def handle(t: dict) -> None:
    written = False
    if t["action"] == "bought":
        ok, text, written = do_bought(t)
    elif t["action"] == "missed":
        ok, text = do_missed(t)
    else:
        ok, text = True, "noted, nothing written"
    rec = {"ts": datetime.now(BERLIN).isoformat(timespec="seconds"), "tap_id": t["id"], "hit_id": t["hit_id"], "action": t["action"],
           "price": t["price"], "qty": t["qty"], "tap_time": stamp(t["ts"], "%Y-%m-%d %H:%M:%S"), "item": t["name"], "alert_id": t["alert_id"],
           "hit_price": t["unit_price"], "paid": t["price"] if t["action"] == "bought" else None,
           "hit_at": t["at"], "hit_minute": stamp(t["at"], "%Y-%m-%d %H:%M"), "owner": t["owner"], "room": f"ch{t['channel']}r{t['room']}",
           "gate": "ON" if gate_on() else "OFF", "ledger_written": written, "result": text}
    with open(DECISIONS, "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    relay("POST", "/box/result", {"tap_id": t["id"], "ok": ok, "text": text})


def pull_once() -> int:
    cur = json.loads(CURSOR.read_text())["after"] if CURSOR.exists() else 0
    taps = relay("GET", f"/box/taps?after={cur}")["taps"]
    for t in taps:
        handle(t)
        cur = t["id"]
        CURSOR.write_text(json.dumps({"after": cur}))      # advance per tap: a crash never replays a finished one
    return len(taps)


# ---- v14 manual entries (additive; taps, cursor and gate logic above are unchanged)
def ledger_paths() -> tuple[Path, Path]:
    return Path(os.environ.get("BRIDGE_LEDGER") or MAPLE / "ledger.csv"), Path(os.environ.get("BRIDGE_JOURNAL") or MAPLE / "ledger_journal.jsonl")


def ref_in_journal(ref: str) -> bool:
    _, j = ledger_paths()
    if not j.exists():
        return False
    for line in j.read_text().splitlines():
        if f'"{ref}"' in line:
            try:
                if json.loads(line).get("ref") == ref:
                    return True
            except ValueError:
                pass
    return False


def ledger_row(line_no: int) -> dict | None:
    """Read-only: the ledger.csv row at file line `line_no` (header = line 1) as {column: value}."""
    led, _ = ledger_paths()
    with open(led, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not (2 <= line_no <= len(rows)):
        return None
    hdr = [h.strip() for h in rows[0]]
    r = rows[line_no - 1] + [""] * len(hdr)
    return dict(zip(hdr, r))


def manual_cmd(e: dict) -> list[str] | str:
    """ledger_add.py command for one entry, or a rejection text."""
    ref, k = f"manual-{e['id']}", e["kind"]
    led, jr = ledger_paths()
    base = [sys.executable, str(LEDGER_ADD), k if k in ("buy", "sell", "cash") else "fix"]
    tail = ["--ref", ref, "--ledger", str(led), "--journal", str(jr)]
    when = ["--time", e["entry_time"]] if e.get("entry_time") else []
    if k == "buy":
        cmd = base + ["--item", e["item"], "--price", str(e["price"]), "--qty", str(e["qty"]), "--tag", e["tag"], "--status", e.get("status") or "OPEN"]
        if e.get("note"):
            cmd += ["--variant", e["note"]]
        if e.get("list_price"):
            cmd += ["--list-price", str(e["list_price"])]
        return cmd + when + tail
    if k == "cash":
        return base + ["--amount", str(e["amount"]), "--note", e.get("note") or "cash check from the site"] + when + tail
    row = ledger_row(int(e["ledger_line"]))
    if row is None:
        return f"ledger line {e['ledger_line']} not found"
    if row.get("item", "").strip().lower() != (e.get("item") or "").strip().lower():
        return f"ledger line {e['ledger_line']} is now {row.get('item', '')!r}, not {e.get('item')!r}; pick the row again"
    if k == "sell":
        return base + ["--item", e["item"], "--price", str(e["price"]), "--qty", str(e["qty"]), "--line", str(e["ledger_line"]), "--fee", str(e.get("fee") or 3)] + when + tail
    if k == "list_price":
        return base + ["--line", str(e["ledger_line"]), "--list-price", str(e["price"]), "--note", f"list price from the site ({ref})"] + tail
    if k == "note":
        old = (row.get("variant") or "").strip()
        return base + ["--line", str(e["ledger_line"]), "--variant", (old + "; " if old else "") + e["note"], "--note", f"note from the site ({ref})"] + tail
    return f"unknown kind {k}"


def do_manual(e: dict) -> tuple[str, bool, str]:
    """Returns (state, ok, text) for /box/manual/result."""
    ref = f"manual-{e['id']}"
    if ref_in_journal(ref):                          # re-claimed after a crash: already written once, never write twice
        return "written", True, "already in ledger (journal)"
    cmd = manual_cmd(e)
    if isinstance(cmd, str):
        return "rejected", False, cmd[:380]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    out = (r.stdout + r.stderr).strip()
    shown = " ".join(c if " " not in c else repr(c) for c in cmd[1:])
    print(f"[bridge] manual {e['id']}: {shown}\n{out}\n", flush=True)
    for line in out.splitlines():
        if line.startswith(("REJECTED duplicate:", "REJECTED second copy:")):
            return "rejected", False, line[:380]
    if r.returncode != 0:
        return "failed", False, ("ledger_add failed: " + (out.splitlines() or ["no output"])[-1])[:380]
    return "written", True, "written to ledger"


def manual_once() -> int:
    es = relay("POST", "/box/manual/claim", {"limit": 20})["entries"]
    for e in es:
        try:
            state, ok, text = do_manual(e)
        except Exception as ex:                      # one bad entry never blocks the rest
            state, ok, text = "failed", False, f"bridge error: {type(ex).__name__} {str(ex)[:200]}"
        rec = {"ts": datetime.now(BERLIN).isoformat(timespec="seconds"), "source": "manual", "manual_id": e["id"], "kind": e["kind"],
               "item": e.get("item"), "qty": e.get("qty"), "price": e.get("price"), "ledger_line": e.get("ledger_line"), "amount": e.get("amount"),
               "entry_time": e.get("entry_time"), "state": state, "ledger_written": state == "written" and ok, "result": text}
        with open(DECISIONS, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        relay("POST", "/box/manual/result", {"id": e["id"], "state": state, "ok": ok, "text": text})
    return len(es)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["pull", "manual"])
    ap.add_argument("--once", action="store_true")
    a = ap.parse_args()
    while True:
        if a.cmd == "pull":
            try:
                n = pull_once()
                if n:
                    print(f"[bridge] handled {n} tap(s)", flush=True)
            except Exception as e:
                print("pull error:", type(e).__name__, str(e)[:200], flush=True)
        try:
            n = manual_once()
            if n:
                print(f"[bridge] handled {n} manual entr{'y' if n == 1 else 'ies'}", flush=True)
        except Exception as e:
            print("manual error:", type(e).__name__, str(e)[:200], flush=True)
        if a.once:
            return 0
        time.sleep(max(5, int(cfg()["pull_interval_s"])))


if __name__ == "__main__":
    sys.exit(main())
