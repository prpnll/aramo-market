#!/usr/bin/env bash
# Check the collector: restart if the process is gone or the heartbeat is stale.
# A live process whose newest-listings feed has not been polled for 30+ min is also
# unhealthy: log/set the stale_feed flag. Do NOT restart while the feed is quota-paused
# (remaining <= feed_hard_stop_calls). start.sh loads the token via token_loader.
# Never prints the token.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
LOG="$HERE/logs/watchdog.log"
mkdir -p logs
ts() { date '+%F %T %Z'; }

line=$(python3 "$HERE/watchdog_check.py")
echo "$(ts) $line" >> "$LOG"
action=$(echo "$line" | sed -n 's/.*action=\([^ ]*\).*/\1/p')
if [ "$action" = "restart" ]; then
  echo "$(ts) restarting ($line)" >> "$LOG"
  "$HERE/start.sh" >> "$LOG" 2>&1 || echo "$(ts) start.sh failed rc=$?" >> "$LOG"
elif [ "$action" = "flag_only" ]; then
  echo "$(ts) stale feed while quota-paused; flag set, no restart" >> "$LOG"
fi
# keep the 15-minute healthcheck loop alive (mutual supervision with healthcheck_loop.sh)
if ! [ -f "$HERE/run/healthcheck.pid" ] || ! kill -0 "$(cat "$HERE/run/healthcheck.pid" 2>/dev/null)" 2>/dev/null; then
  echo "$(ts) healthcheck loop not running; starting it" >> "$LOG"
  nohup setsid "$HERE/healthcheck_loop.sh" >> "$HERE/logs/healthcheck.stdout.log" 2>&1 < /dev/null &
fi
# keep the Market Operator's 5-minute alert runner loop alive (alerts/runner_loop.sh)
if ! [ -f /workspace/maple/alerts/run/runner_loop.pid ] || ! kill -0 "$(cat /workspace/maple/alerts/run/runner_loop.pid 2>/dev/null)" 2>/dev/null; then
  echo "$(ts) runner loop not running; starting it" >> "$LOG"
  nohup setsid /workspace/maple/alerts/runner_loop.sh > /dev/null 2>&1 < /dev/null &
fi
# keep the Market Operator's website On/Off switch poller loop alive (alerts/site_switch_loop.sh; AM-38)
if ! [ -f /workspace/maple/alerts/run/site_switch_loop.pid ] || ! kill -0 "$(cat /workspace/maple/alerts/run/site_switch_loop.pid 2>/dev/null)" 2>/dev/null; then
  echo "$(ts) site switch loop not running; starting it" >> "$LOG"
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
# keep the dry-run deal watcher alive (file-only, no network; start.sh is idempotent)
if ! [ -f /workspace/maple/deal-watcher/run/supervisor.pid ] || ! kill -0 "$(cat /workspace/maple/deal-watcher/run/supervisor.pid 2>/dev/null)" 2>/dev/null; then
  echo "$(ts) deal watcher not running; starting it" >> "$LOG"
  /workspace/maple/deal-watcher/start.sh >> "$LOG" 2>&1 || true
fi
# second price sources (mscl market.json 3h + Stallwise 6h); start.sh is idempotent (pid check)
if ! kill -0 "$(cat /workspace/maple/sources/run/loop.pid 2>/dev/null)" 2>/dev/null; then
  echo "$(ts) sources loop not running; starting it" >> "$LOG"
  mkdir -p /workspace/maple/sources/logs
  /workspace/maple/sources/start.sh >> /workspace/maple/sources/logs/loop.log 2>&1 || true
fi
# keep the shadow paper-trading loop alive (flip-scout/shadow; file-only, no network; start.sh is idempotent and honors shadow/run/disabled)
if ! [ -f /workspace/maple/flip-scout/shadow/run/disabled ] && ! kill -0 "$(cat /workspace/maple/flip-scout/shadow/run/loop.pid 2>/dev/null)" 2>/dev/null; then
  echo "$(ts) shadow loop not running; starting it" >> "$LOG"
  /workspace/maple/flip-scout/shadow/start.sh >> "$LOG" 2>&1 || true
fi
# keep the Market Operator's feed-resume watcher loop alive (alerts/feed_resume_loop.sh; AM-43c; read-only on market.db). Isolated: separate
# process from the alert runner and the collector. Pause it with alerts/run/feed_resume_loop.disabled.
if ! [ -f /workspace/maple/alerts/run/feed_resume_loop.disabled ] && { ! [ -f /workspace/maple/alerts/run/feed_resume_loop.pid ] || ! kill -0 "$(cat /workspace/maple/alerts/run/feed_resume_loop.pid 2>/dev/null)" 2>/dev/null; }; then
  echo "$(ts) feed resume loop not running; starting it" >> "$LOG"
  nohup setsid /workspace/maple/alerts/feed_resume_loop.sh > /dev/null 2>&1 < /dev/null &
fi
exit 0
# keep the hits-page tap bridge alive (hits-page/bridge_loop.sh; Bought taps -> ledger; dr eggbot 2026-12-08)
if ! [ -f /workspace/maple/hits-page/run/bridge_loop.pid ] || ! kill -0 "$(cat /workspace/maple/hits-page/run/bridge_loop.pid 2>/dev/null)" 2>/dev/null; then
  nohup setsid /workspace/maple/hits-page/bridge_loop.sh > /dev/null 2>&1 < /dev/null &
fi
