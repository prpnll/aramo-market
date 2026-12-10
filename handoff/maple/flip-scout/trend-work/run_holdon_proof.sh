#!/bin/bash
cd /workspace/maple/flip-scout
python3 plan_build.py > trend-work/pb-holdon.txt 2>&1; echo exit $? >> trend-work/pb-holdon.txt
cp predictions.jsonl trend-work/predictions.post-holdon-main.jsonl
cp plan-2026-12-07.md trend-work/plan-holdon.md
python3 plan_build.py --no-hold-buys --out trend-work/plan-nohold.md --relist-out trend-work/relist-nohold.md > trend-work/pb-nohold.txt 2>&1; echo exit $? >> trend-work/pb-nohold.txt
HOLD_BUYS=0 python3 plan_build.py --no-dip-buys --out trend-work/plan-nodip-env.md --relist-out trend-work/relist-nodip.md > trend-work/pb-nodip.txt 2>&1; echo exit $? >> trend-work/pb-nodip.txt
cp trend-work/predictions.post-holdon-main.jsonl predictions.jsonl
echo done > trend-work/holdon-proof.done
