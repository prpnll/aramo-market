"""Minimal replacement for the old host's alerts/token_loader.py.

ensure_token() returns the mesos.watch token from the MESOS_WATCH_TOKEN
environment variable, or else from /workspace/maple/private/mesos_watch_token.txt,
which must be owned by the running user and not readable by anyone else.
The value is never printed or logged.
"""
import os, stat

TOKEN_FILE = "/workspace/maple/private/mesos_watch_token.txt"


def ensure_token() -> str:
    tok = os.environ.get("MESOS_WATCH_TOKEN", "").strip()
    if tok:
        return tok
    st = os.stat(TOKEN_FILE)
    if st.st_uid != os.getuid() or st.st_mode & (stat.S_IRWXG | stat.S_IRWXO):
        raise RuntimeError("token file must be owned by this user with mode 0600")
    with open(TOKEN_FILE) as f:
        tok = f.read().strip()
    if not tok.startswith("mw_"):
        raise RuntimeError("token file does not hold a mesos.watch token")
    os.environ["MESOS_WATCH_TOKEN"] = tok
    return tok
