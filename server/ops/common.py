"""Shared helpers for the server jobs in /workspace/maple/ops. Secrets are read from files and never printed."""
from __future__ import annotations
import json, os, sys, time, urllib.error, urllib.request
from pathlib import Path

MAPLE = Path(os.environ.get("MAPLE", "/workspace/maple"))
OPS = MAPLE / "ops"
STATE = OPS / "state"
SECRETS = MAPLE / "hits-page" / "secrets"
SITE = os.environ.get("ARAMO_SITE", "https://aramoflips.com")
MW = "https://api.mesos.watch"
UA = "aramo-ops/1"
PATCH_TS = 1796828500            # Dec 9 2026 15:01:40 UTC: v3.0.0 maintenance start; data before this is pre-patch
DATA_TS = 1796984500             # Dec 11 2026 10:21 UTC: first post-patch sale on record. Days of data count from here
MW_FLOOR = 1500                  # never let these jobs take the daily pool below this (the collector needs it)
sys.path.insert(0, str(MAPLE / "alerts"))


def log(*a) -> None:
    print(time.strftime("%F %T"), *a, flush=True)


def secret(name: str) -> str:
    return (SECRETS / name).read_text().strip()


def jload(p: Path, default=None):
    try:
        return json.loads(Path(p).read_text())
    except (FileNotFoundError, ValueError):
        return default


def jsave(p: Path, o) -> None:
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp"); tmp.write_text(json.dumps(o, ensure_ascii=False)); os.replace(tmp, p)


def _req(method, url, body, headers, timeout):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method, headers={"user-agent": UA, "content-type": "application/json", **headers})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as x:
            return x.status, x.read().decode(), dict(x.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace"), dict(e.headers or {})


def site(method: str, path: str, body=None, key: str = "box.secret", timeout: int = 30) -> dict:
    s, t, _ = _req(method, SITE + path, body, {"authorization": "Bearer " + secret(key)}, timeout)
    if s >= 300:
        raise RuntimeError(f"site {method} {path} -> {s} {t[:120]}")
    return json.loads(t) if t else {}


_mw_left = {"v": None}


def mw(method: str, path: str, body=None, timeout: int = 30):
    """One mesos.watch call. Returns (status, json). Refuses to call when the daily pool is below MW_FLOOR."""
    if _mw_left["v"] is not None and _mw_left["v"] < MW_FLOOR:
        raise RuntimeError(f"API pool low ({_mw_left['v']} left); skipping")
    from token_loader import ensure_token
    s, t, h = _req(method, MW + path, body, {"authorization": "Bearer " + ensure_token()}, timeout)
    hl = {k.lower(): v for k, v in h.items()}
    if "x-ratelimit-daily-remaining" in hl:
        try:
            _mw_left["v"] = int(hl["x-ratelimit-daily-remaining"])
        except ValueError:
            pass
    try:
        j = json.loads(t) if t else {}
    except ValueError:
        j = {"raw": t[:200]}
    return s, j


def mw_left():
    return _mw_left["v"]
