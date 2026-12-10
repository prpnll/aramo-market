# Aramo equip snapshot and upgrade-options pass — 2026-11-29 17:04 Europe/Berlin

Information only. Hypothetical comparison, not a shopping list. No buy or sell call, no alerts, no NX.

## Source of truth for current gear
Ryan's Metaroad build "Aramo" by prpnll, shortened URL jnETV85X, sent 2026-11-29 14:28 Europe/Berlin. Raw HTML: `/workspace/maple/character/metaroad_build_20261129.html`. Summary: `/workspace/maple/character/aramo_build_20261129.md`. Preset I (Lv 40) is the loadout behind the displayed stat window.

Displayed totals [VERIFIED, planner stat window]: STR 6 (4+2), DEX 40 (38+2), INT 6 (4+2), LUK 192 (174+18), Attack 348–432, W.Def 142, M.Def 43, Acc 91, Avoid 90, crit 13% / 135%. 0 AP unspent.

Equipped in Preset I (not the leftover inventory items in the same file):
- Weapon: Steel Avarice (`1472014`), 1× Claw Attack Greater + 6× Lesser = +10 ATT, clean 28 ATT confirmed by Ryan 2026-11-29 17:11 (one 10% + six 100% scrolls), so 38 ATT. [VERIFIED]
- Use: Kumbi (`2070003`, +21 ATT) [COMMUNITY, MeowDB / `progression/gear.md`]. Stars were excluded from this upgrade pass.
- Gloves: Work Gloves (`1082000`), 3× Gloves Attack Intermediate = +6 ATT, recorded crit rate +3. [VERIFIED planner; MeowDB clean crit range is 0–2, so +3 is above the formula max — flagged]
- Hat: Dark Guise (`1002116`), +1 LUK, +2 W.Def, no scrolls. Below the MeowDB LUK average of 3 (range 2–4).
- Overall: Blue Sauna Robe (`1050010`), 2× Overall LUK Greater = +6 LUK scrolled. All-stat roll unrecorded; MeowDB average is +1 all. Remaining slots not recorded (2 successes on a 10-slot robe leave 8 if none failed).
- Earrings: Cat's Eye (`1032010`), 3× Earring LUK Intermediate = +6 LUK. Crit damage unrecorded; MeowDB average +2 (range 1–3).
- Cape: Old Raggedy Cape (`1102000`), no scrolls, no LUK. MeowDB average ACC +1, W.Def 12.
- Shoes: Squishy Shoes (`1072128`), W.Def +1 recorded, all-stat roll unrecorded; MeowDB average +1 all.
- Bottom: empty (overall occupies the slot).
- Face / eye / pendant / ring / medal: no such stat-gear slots in MSCW `equip_rolls` (classic equipment list only).

2nd-job skills in the same build: Claw Mastery 20, Critical Throw 9, Claw Booster 1, Haste 1.

The displayed +18 LUK bonus is used for damage math. Adding the recorded rolls plus MeowDB averages for unrecorded bases sums to about +15 LUK. The remaining +3 in the planner total is not tied to a recorded roll. [UNVERIFIED gap]

Leftover planner inventory (not worn): Silver Guardian +7 ATT, Steel Sylvia, Gold/Steel Arbion, Black Knucklevest + pants, Emerald Earrings.

## Damage model used
[COMMUNITY, MeowDB] Lucky Seven damage is proportional to WATK × (0.9 + (LUK × 2.25 + STR + DEX) / 100), with expected crit as (1 + crit rate × crit bonus). Crit bonus is taken from the displayed 135% as +35%.

WATK used: 38 (assumed claw) + 21 (Kumbi) + 6 (gloves) = 65. Claw Mastery 20's +20 Attack Power is **not** included; whether it applies to Lucky Seven is still an open question in the KB.

Marginals at these totals [COMPUTED, 2026-11-29]: +1 ATT ≈ 1.54%; +1 LUK ≈ 0.40%; +1 STR or DEX ≈ 0.18%; +1% crit rate ≈ 0.33%; +1% crit damage ≈ 0.12%. If Mastery +20 does apply (WATK 85), +1 ATT falls to about 1.18% and attack items look worse against LUK items.

## Market pass
Windia confirmed sales in `/workspace/maple/data/market.db` (read-only, `mode=ro`), window back from max `sold_at` 16:47 Europe/Berlin on 2026-11-29. Filter: `quantity>=1 AND (quantity_raw>=1 OR (quantity_raw IS NULL AND time_to_sell IS NOT NULL))`. 24h median, 72h fallback when the 24h bucket is thin (n<5). Prices and the per-slot tables live on the Page [Aramo equip upgrade options](https://cursor.com/canvas/store-e90c08a8-07e9-4c8a-abb8-ecf4d0a437d2/b0f4a82b-94b6-48c9-a305-0075c3ab6f17) — this KB file does not store prices.

Collector check reconfirmed: **0** sales for all Lv≤39 hats, tops, bottoms and shoes. Several wearable items have live listings but **0 confirmed sales** on the tape (Cat's Eye, Pansy Earrings, Blue Moon, Blood/Dark Avarice, Brown Sonata, Brown China top, lined shoes, Icarus capes). Those were reported as no confirmed sales, not priced from listings.

Lv 50 Steel Slain has a live Windia sales tape, so it is a realistic FM item once Aramo is Lv 50 and has 50 DEX. It cannot be crafted (Weaponcrafting cap is 9; Slain is craft Lv 10) [COMMUNITY / `knowledge/items/gear-thief.md`]. Blood, Sapphire and Dark Slain, and the Gigantic line, have 0 sales.

Script: `/workspace/maple/expert-work/aramo_equip_upgrades_20261129.py`.
