"""One place for the model on/off switches (2026-12-08).

Order of precedence for every switch: environment variable > switches.json > built-in default.
Values are read when the importing script starts, same as the old os.environ reads, so a flip
(edit switches.json, or `python3 switches.py set NAME 0|1`) needs no code edit and no rebuild:
the next script run (nightly plan, relist sheet, ad-hoc) picks it up.

Env semantics are unchanged: NAME=0 turns a switch off, NAME=1 turns it on, any other value
falls back to switches.json / the default.

    python3 switches.py            # show effective values and where each comes from
    python3 switches.py set NAME 0 # write switches.json (only if you mean it)
"""
import json
import os
import sys
import tempfile
from pathlib import Path

PATH = Path(os.environ.get("SWITCHES_FILE") or Path(__file__).with_name("switches.json"))

# Defaults equal the live values on 2026-12-08.
DEFAULTS = {
    "DIP_BUYS": True,        # dip-buy picks, plan section (t); on since Ryan 2026-12-07 19:14
    "HOLD_BUYS": False,      # buy-and-hold picks, section (u); OFF since Ryan 2026-12-08 10:02 ("turn hold buys off"); real-fill test: -55k ex-Tobi
    "TREND_BUYS": False,     # flip-on-trend, accumulate, pre-patch buy types; still off
    "THIN_FILTER": True,     # buy lists drop items under 20 sales/day
    "TREND_PRICING": True,   # trend layer sets list prices; on since Ryan 2026-12-07 18:32
}


def _load():
    try:
        data = json.loads(PATH.read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def source(name):
    """(value, where) for one switch."""
    if name not in DEFAULTS:
        raise KeyError(name)
    env = os.environ.get(name)
    if env == "0":
        return False, "env"
    if env == "1":
        return True, "env"
    file_val = _load().get(name)
    if isinstance(file_val, bool):
        return file_val, "switches.json"
    return DEFAULTS[name], "default"


def flag(name):
    return source(name)[0]


def set_flag(name, value):
    if name not in DEFAULTS:
        raise KeyError(name)
    data = _load()
    data[name] = bool(value)
    fd, tmp = tempfile.mkstemp(dir=str(PATH.parent), prefix=".switches-", suffix=".tmp")
    with os.fdopen(fd, "w") as fh:
        json.dump(data, fh, indent=2, sort_keys=True)
        fh.write("\n")
    os.replace(tmp, PATH)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["set"] and len(args) == 3 and args[2] in ("0", "1"):
        set_flag(args[1], args[2] == "1")
    elif args:
        sys.exit("usage: switches.py [set NAME 0|1]")
    for n in DEFAULTS:
        v, where = source(n)
        print(f"{n:14s} {'ON ' if v else 'OFF'}  ({where})")
