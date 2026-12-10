#!/usr/bin/env bash
# Persistent 15-minute health-check loop (cron is not installed on this box). Started detached by start.sh / watchdog.sh /
# the collector's own watchdog; also restarts watchdog_loop.sh if that died. Never prints secrets.
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"; mkdir -p run logs
exec 9>run/healthcheck_loop.lock
flock -n 9 || exit 0                       # only one loop
if [ "${MW_ALLOW_DB_OVERRIDE:-}" != "1" ]; then unset MW_DB; fi
echo $$ > run/healthcheck.pid
trap 'rm -f run/healthcheck.pid; exit 0' TERM INT
INTERVAL=${HEALTHCHECK_INTERVAL_S:-900}
sleep 5 9>&-
while true; do
  start=$(date +%s)
  timeout 900 python3 "$HERE/healthcheck.py" >> logs/healthcheck.stdout.log 2>&1 9>&- || echo "$(date '+%F %T %Z') healthcheck.py rc=$?" >> logs/healthcheck.log
  # mutual supervision: keep the 5-minute watchdog loop alive
  if ! { [ -f run/watchdog.pid ] && kill -0 "$(cat run/watchdog.pid)" 2>/dev/null; }; then
    nohup setsid ./watchdog_loop.sh >> logs/watchdog.log 2>&1 < /dev/null 9>&- &
  fi
  el=$(( $(date +%s) - start )); sl=$(( INTERVAL - el )); [ $sl -lt 30 ] && sl=30
  sleep $sl 9>&-
done
