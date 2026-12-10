#!/usr/bin/env bash
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
if [ -f run/supervisor.pid ]; then kill -TERM "$(cat run/supervisor.pid)" 2>/dev/null && echo "stopping supervisor $(cat run/supervisor.pid)"; else echo "not running"; fi
if [ -f run/watchdog.pid ]; then kill -TERM "$(cat run/watchdog.pid)" 2>/dev/null && echo "stopping watchdog $(cat run/watchdog.pid)"; fi
