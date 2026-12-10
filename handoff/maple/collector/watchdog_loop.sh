#!/usr/bin/env bash
# Persistent watchdog (cron is not installed on this box). Checks every 5 minutes
# so a 30-min stale feed is noticed promptly.
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"; mkdir -p run logs
# Tests may export MW_DB at a temp path. Never let that follow the live daemon.
if [ "${MW_ALLOW_DB_OVERRIDE:-}" != "1" ]; then
  unset MW_DB
fi
echo $$ > run/watchdog.pid
trap 'rm -f run/watchdog.pid; exit 0' TERM INT
sleep 60
while true; do
  "$HERE/watchdog.sh" || true
  sleep 300
done
