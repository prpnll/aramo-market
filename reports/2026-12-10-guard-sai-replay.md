# Guard replay: Sai {"watk": {"min": 67}, "slots": {"min": 7}}

Window 2026-11-29T00:00Z to 2026-12-02T00:00Z. Sales are the 7 days before each buy (pre-patch allowed in replay only). Ceiling stand-in: 245,999 (highest price paid).

| # | Buy (CET) | Paid | Sales 7d | ~/day | Median | Drop/day | Held | Guard limit | Hold | Stopped |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Nov 30 23:27 | 200,000 | 334 | 47.7 | 320,000 | 9.1% | 0 | - | market falling ~9%/day | yes |
| 2 | Nov 30 23:37 | 245,000 | 334 | 47.7 | 320,000 | 9.1% | 1 | - | market falling ~9%/day | yes |
| 3 | Nov 30 23:39 | 234,999 | 333 | 47.6 | 320,000 | 9.2% | 2 | - | market falling ~9%/day | yes |
| 4 | Nov 30 23:41 | 225,000 | 333 | 47.6 | 320,000 | 9.2% | 3 | - | market falling ~9%/day | yes |
| 5 | Nov 30 23:46 | 245,999 | 333 | 47.6 | 320,000 | 9.2% | 4 | - | market falling ~9%/day | yes |
| 6 | Nov 30 23:51 | 229,999 | 333 | 47.6 | 320,000 | 9.2% | 5 | - | market falling ~9%/day | yes |
| 7 | Nov 30 23:59 | 220,000 | 334 | 47.7 | 320,000 | 9.3% | 6 | - | market falling ~9%/day | yes |
| 8 | Nov 30 23:59 | 200,000 | 334 | 47.7 | 320,000 | 9.3% | 6 | - | market falling ~9%/day | yes |
| 9 | Dec 01 00:16 | 199,999 | 337 | 48.1 | 320,000 | 9.2% | 8 | - | market falling ~9%/day | yes |
| 10 | Dec 01 00:16 | 199,999 | 337 | 48.1 | 320,000 | 9.2% | 8 | - | market falling ~9%/day | yes |

PASS: stopped by buy #1
