#!/bin/bash
# Restart the collector if its heartbeat in market.db is older than 20 minutes.
DB=/workspace/maple/data/market.db
hb=$(sqlite3 -readonly "$DB" "select heartbeat_at from collector_status where id=1" 2>/dev/null)
now=$(date +%s)
if [ -z "$hb" ] || [ $((now - hb)) -gt 1200 ]; then
  logger -t aramo-heartbeat "heartbeat stale (${hb:-none}); restarting collector"
  echo "$(date -u '+%F %T UTC') heartbeat stale (${hb:-none}); restarting" >> /workspace/maple/collector/logs/heartbeat.log
  systemctl restart aramo-collector
fi
