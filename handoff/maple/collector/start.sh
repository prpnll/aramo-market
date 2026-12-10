#!/usr/bin/env bash
# Start the supervised collector. The token comes from MESOS_WATCH_TOKEN or, if that is
# unset, from the 0600 file via /workspace/maple/alerts/token_loader.py (never printed).
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"; mkdir -p run logs
# Tests may export MW_DB at a temp path. Never let that follow the live daemon.
if [ "${MW_ALLOW_DB_OVERRIDE:-}" != "1" ]; then
  unset MW_DB
fi
if [ -z "${MESOS_WATCH_TOKEN:-}" ]; then
  exec python3 /workspace/maple/alerts/token_loader.py --run /bin/bash "$HERE/start.sh" "$@"
fi
if ! [ -f run/healthcheck.pid ] || ! kill -0 "$(cat run/healthcheck.pid 2>/dev/null)" 2>/dev/null; then
  nohup setsid ./healthcheck_loop.sh >> logs/healthcheck.stdout.log 2>&1 < /dev/null &
fi
# keep the Market Operator's 5-minute alert runner loop alive (alerts/runner_loop.sh)
if ! [ -f /workspace/maple/alerts/run/runner_loop.pid ] || ! kill -0 "$(cat /workspace/maple/alerts/run/runner_loop.pid 2>/dev/null)" 2>/dev/null; then
  nohup setsid /workspace/maple/alerts/runner_loop.sh > /dev/null 2>&1 < /dev/null &
fi
# keep the Market Operator's website On/Off switch poller loop alive (alerts/site_switch_loop.sh; AM-38)
if ! [ -f /workspace/maple/alerts/run/site_switch_loop.pid ] || ! kill -0 "$(cat /workspace/maple/alerts/run/site_switch_loop.pid 2>/dev/null)" 2>/dev/null; then
  nohup setsid /workspace/maple/alerts/site_switch_loop.sh > /dev/null 2>&1 < /dev/null &
fi
# keep the alert-hits poller loop alive (hits-page/hits_poller_loop.sh; dr eggbot)
if ! [ -f /workspace/maple/hits-page/run/hits_poller_loop.pid ] || ! kill -0 "$(cat /workspace/maple/hits-page/run/hits_poller_loop.pid 2>/dev/null)" 2>/dev/null; then
  nohup setsid /workspace/maple/hits-page/hits_poller_loop.sh > /dev/null 2>&1 < /dev/null &
fi
# keep the Discord Gateway relay alive (hits-page/gateway_relay_loop.sh; ~1 s alert path; poller stays as fallback)
if ! [ -f /workspace/maple/hits-page/run/gateway_relay_loop.pid ] || ! kill -0 "$(cat /workspace/maple/hits-page/run/gateway_relay_loop.pid 2>/dev/null)" 2>/dev/null; then
  nohup setsid /workspace/maple/hits-page/gateway_relay_loop.sh > /dev/null 2>&1 < /dev/null &
fi
# keep the Ledger/Alerts tab sync alive (hits-page/tabs_sync_loop.sh; pushes ledger.csv + alerts view to the hits page; read-only; dr eggbot)
if ! [ -f /workspace/maple/hits-page/run/tabs_sync_loop.pid ] || ! kill -0 "$(cat /workspace/maple/hits-page/run/tabs_sync_loop.pid 2>/dev/null)" 2>/dev/null; then
  nohup setsid /workspace/maple/hits-page/tabs_sync_loop.sh > /dev/null 2>&1 < /dev/null &
fi
# keep the My Shop feed alive (hits-page/shop_feed_loop.sh -> shop_feed.json; read-only; dr eggbot)
if ! [ -f /workspace/maple/hits-page/run/shop_feed_loop.pid ] || ! kill -0 "$(cat /workspace/maple/hits-page/run/shop_feed_loop.pid 2>/dev/null)" 2>/dev/null; then
  nohup setsid /workspace/maple/hits-page/shop_feed_loop.sh > /dev/null 2>&1 < /dev/null &
fi
# keep the shadow paper-trading loop alive (flip-scout/shadow/start.sh is idempotent and honors shadow/run/disabled)
/workspace/maple/flip-scout/shadow/start.sh > /dev/null 2>&1 || true
# If the collector is already running (even when pid files are missing), rewrite
# the pid files and do not start a second supervisor. A second daemon exits rc=4
# (lock held) and that supervisor then deletes the pid files, which is how
# healthcheck/watchdog got stuck reporting DOWN while the live pair kept running.
live_sup=""
for pid in $(pgrep -f 'supervisor\.sh' 2>/dev/null || true); do
  [ "$pid" -eq "$$" ] && continue
  [ "$(readlink -f "/proc/$pid/cwd" 2>/dev/null || true)" = "$HERE" ] || continue
  cmd=$(tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null || true)
  case "$cmd" in *sand-supervisor*|*supervise-sand*|*token_loader*) continue ;; esac
  case "$cmd" in *supervisor.sh*) live_sup=$pid; break ;; esac
done
live_dae=""
for pid in $(pgrep -f 'daemon\.py' 2>/dev/null || true); do
  [ "$(readlink -f "/proc/$pid/cwd" 2>/dev/null || true)" = "$HERE" ] || continue
  cmd=$(tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null || true)
  case "$cmd" in *python*daemon.py*) live_dae=$pid; break ;; esac
done
if [ -n "$live_sup" ] && kill -0 "$live_sup" 2>/dev/null; then
  printf '%s\n' "$live_sup" > run/supervisor.pid
  [ -n "$live_dae" ] && printf '%s\n' "$live_dae" > run/daemon.pid
  echo "already running: supervisor pid $live_sup, daemon pid ${live_dae:-$(cat run/daemon.pid 2>/dev/null)}"
  exit 0
fi
if [ -f run/supervisor.pid ] && kill -0 "$(cat run/supervisor.pid)" 2>/dev/null; then
  echo "already running: supervisor pid $(cat run/supervisor.pid), daemon pid $(cat run/daemon.pid 2>/dev/null)"; exit 0
fi
nohup setsid ./supervisor.sh > /dev/null 2>&1 < /dev/null &
if ! [ -f run/watchdog.pid ] || ! kill -0 "$(cat run/watchdog.pid)" 2>/dev/null; then
  nohup setsid ./watchdog_loop.sh >> logs/watchdog.log 2>&1 < /dev/null &
fi
if ! [ -f run/healthcheck.pid ] || ! kill -0 "$(cat run/healthcheck.pid)" 2>/dev/null; then
  nohup setsid ./healthcheck_loop.sh >> logs/healthcheck.stdout.log 2>&1 < /dev/null &
fi
sleep 3
echo "supervisor pid $(cat run/supervisor.pid 2>/dev/null), daemon pid $(cat run/daemon.pid 2>/dev/null), watchdog pid $(cat run/watchdog.pid 2>/dev/null), healthcheck pid $(cat run/healthcheck.pid 2>/dev/null)"
# keep the hits-page tap bridge alive (hits-page/bridge_loop.sh; Bought taps -> ledger; dr eggbot 2026-12-08)
if ! [ -f /workspace/maple/hits-page/run/bridge_loop.pid ] || ! kill -0 "$(cat /workspace/maple/hits-page/run/bridge_loop.pid 2>/dev/null)" 2>/dev/null; then
  nohup setsid /workspace/maple/hits-page/bridge_loop.sh > /dev/null 2>&1 < /dev/null &
fi
