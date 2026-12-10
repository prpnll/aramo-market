#!/usr/bin/env bash
# Restart loop for daemon.py. Exit code 3 (no token) or 4 (already running) stops the loop.
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
# Tests may export MW_DB at a temp path. Never let that follow the live daemon.
if [ "${MW_ALLOW_DB_OVERRIDE:-}" != "1" ]; then
  unset MW_DB
fi
if [ -z "${MESOS_WATCH_TOKEN:-}" ]; then
  exec python3 /workspace/maple/alerts/token_loader.py --run /bin/bash "$HERE/supervisor.sh" "$@"
fi
# Another collector supervisor already running in this directory: exit 4 without
# overwriting its pid files. A second daemon would exit rc=4 on the held lock,
# and deleting the pid files after that made healthcheck/watchdog report DOWN.
for pid in $(pgrep -f 'supervisor\.sh' 2>/dev/null || true); do
  [ "$pid" -eq "$$" ] && continue
  [ "$(readlink -f "/proc/$pid/cwd" 2>/dev/null || true)" = "$HERE" ] || continue
  cmd=$(tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null || true)
  case "$cmd" in *sand-supervisor*|*supervise-sand*|*token_loader*) continue ;; esac
  case "$cmd" in *supervisor.sh*) exit 4 ;; esac
done
echo $$ > run/supervisor.pid
trap 'kill -TERM "$child" 2>/dev/null; wait "$child"; [ "$(cat run/supervisor.pid 2>/dev/null)" = "$$" ] && rm -f run/supervisor.pid; [ -n "$child" ] && [ "$(cat run/daemon.pid 2>/dev/null)" = "$child" ] && rm -f run/daemon.pid; exit 0' TERM INT
backoff=5
while true; do
  python3 -u daemon.py >> logs/daemon.stdout.log 2>&1 &
  child=$!; echo "$child" > run/daemon.pid
  start=$(date +%s); wait "$child"; rc=$?
  echo "$(date '+%F %T %Z') daemon exited rc=$rc" >> logs/supervisor.log
  if [ "$rc" = 3 ] || [ "$rc" = 4 ]; then
    [ "$(cat run/supervisor.pid 2>/dev/null)" = "$$" ] && rm -f run/supervisor.pid
    [ -n "$child" ] && [ "$(cat run/daemon.pid 2>/dev/null)" = "$child" ] && rm -f run/daemon.pid
    exit "$rc"
  fi
  [ $(( $(date +%s) - start )) -gt 300 ] && backoff=5 || backoff=$(( backoff < 300 ? backoff * 2 : 300 ))
  sleep "$backoff"
done
