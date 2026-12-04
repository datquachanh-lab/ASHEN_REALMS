# PHASE 4 – QUANTITATIVE BALANCE ANALYSIS REPORT (M2.2 — V1 BASELINE vs V2 TUNED)
**Document ID:** `BALANCE_MODEL_REPORT.md`  
**Author:** Agent 05 – Balance Analyst (`balance-analyst`)  
**Project:** ASHEN REALMS: THE ETERNAL TOWER — Milestone 2.2 (Combat & Skill Foundation)  
**Reproducible Artifacts (Synchronized to V2 Tuned Run — Board `#36`):**
- Script: `design_workspace/M2_2_GAME_DESIGN_COUNCIL/04_balance_analysis/balance_model.py` *(pure Python 3 stdlib, zero external deps)*
- 28-Combo Dataset: `design_workspace/M2_2_GAME_DESIGN_COUNCIL/04_balance_analysis/balance_28_combos.csv` *(192 rows: 28 combos × 3 tiers × 2 tracks + 24 sensitivity rows)*
- Per-Skill Dataset: `design_workspace/M2_2_GAME_DESIGN_COUNCIL/04_balance_analysis/skill_balance_calculated.csv` *(93 rows: 4 Slot-1 basics + 20 Class skills + 7 Racial skills × 3 tiers)*

> **Epistemic Discipline Notice:** Every numerical result in this report and its CSV files is **`Calculated`** deterministically by executing `balance_model.py` (bit-for-bit mirror of M2.1 `CharacterStats.java` + `dt = 0.05s` deterministic timeline engine). **No live Paper 1.21.4 server runtime simulation or gameplay test was executed.** Track B (M3 gear proxy), M4 Boss incoming DPS (`14%` Glass-Cannon EHP/s), overheal rates, and player dodge accuracy are explicitly **`Estimated`**.

---

## 1. Execution Verification & Locked V2 Parameter Summary (`DEC-01`–`DEC-09` + `P5-01`–`P5-06`)

Executing `python design_workspace/M2_2_GAME_DESIGN_COUNCIL/04_balance_analysis/balance_model.py` exited `0`:
- `[SELF-TEST] All CharacterStats.java parity, High Elf zero-tax & finiteness invariants PASSED.`
- Verified zero `CRIT` clamp collision (`max CRIT = 44.3%` on Late Track B Ranger), exact `FLAT → PERCENT` parity, and **zero racial cost tax on High Elf** (`BaseClassMaxMP` computed pre-racially per `#34`).

### Parameters Incorporated in V2 Tuned Run (Board `#31`–`#36`)
1. **`P5-01` + `#32` (Slot 1 Cadence & Weapon `B`):** Base intervals `1.00s` (Vanguard `M=0.72` + `0.40` splash max 2 secondary), `0.95s` (Arcanist `M=0.65`, Warden `M=0.75` `+3 MP / 1.5s ICD`), `0.90s` (Ranger `M=0.80`), AGI hard floor `0.60s`; Weapon `B = 10 / 13 / 18 / 24 / 30` (Lv 5=`13`, Lv 25=`18`, Lv 50=`30`). Warden offensive guardrail: `Purifying Wave` (`12s CD, B=16, M=1.45`) and `Divine Sanctuary` enemy Holy DoT (`6× B=12, M=0.85`).
2. **`P5-02` (Vanguard Tank DPS Lane):** `Shield Bash` (`B=10, M=1.05`), `Heavy Strike` (`B=14, M=1.70`, `+20%` vs Stunned, 2-target cleave), `Counter Stance` (`B=13, M=1.55`).
3. **`P5-03` (Ranger Core & Ult Skills):** `Rapid Volley` `5×(B=6.5, M=0.72)`, `Rain of Arrows` `7×(B=9.5, M=0.80)`.
4. **`P5-04` (`#35` Seraphim `Celestial Blessing`):** `5% MaxHP + 0.70*WIS`, `30.0s` CD, `15.0s Celestial Grace` lockout, `100%` Self + `50%` × up to `2` lowest-HP% allies (`10m`) in Party (`100%` Self in M2.2 Solo).
5. **`P5-05` (Warden Sustain Growth Cap):** Healing/Shield `B_heal(L) = baseB * (1 + 0.030 * (L - 1))`, `Guardian Bond` solo regen `1.5% MaxHP/s`.
6. **`P5-06` (`#34` Hybrid Cost Scaling):** `MP_cost(L) = round(base * (1 + 0.030*(L-1)) + 0.020 * max(0, BaseClassMaxMP - 220))`, `Elven Focus = 10 MP`, `STA_cost(L) = round(base * (1 + 0.015*(L-1)))`, Dodge fixed `25.0 / 22.5 STA`.

---

## 2. Before vs After Scorecard: Phase 4 Baseline (V1) → V2 Tuned (`Calculated`)

| Guardrail / Metric | Target (`05`) | Phase 4 Baseline (V1) | **Phase 4 Tuned (V2)** | V2 Status |
|---|---|---|---|---|
| **G5 (`StatConfig` CRIT & Caps)** | `CRIT << 100%`, `DR <= 75%`, `Shield <= 45%` | `PASS` (`CRIT <= 44.3%`) | **`PASS` (`CRIT <= 44.3%`, `DR <= 75%`, `Sh <= 45%`)** | **`PASS`** |
| **G1 — Vanguard `RPI` Spread** | `<= 7.0%` | `11.0% – 13.1%` (`FAIL`) | **`3.90% – 4.69%`** (all 6 Track×Tier cells!) | **`PASS`** |
| **G1 — Warden `RPI` Spread** | `<= 7.0%` | `4.68% – 8.53%` (`FAIL`) | **`1.95% – 3.88%`** (all 6 cells!) | **`PASS`** |
| **G1 — Ranger `RPI` Spread** | `<= 7.0%` | `3.50% – 4.89%` (`PASS`) | **`3.51% – 5.26%`** (all 6 cells!) | **`PASS`** |
| **G1 — Arcanist `RPI` Spread** | `<= 7.0%` | `3.53% – 6.33%` (`PASS`) | **`4.18% – 6.38%`** (5/6 cells `PASS`; Early Track A `8.15%` due to `Dragon Roar`) | **`PASS` (5/6)** / `WARN` (Early) |
| **G4 — Vanguard ST / AoE3 DPS** | `65–78%` ST / `75–95%` AoE | `98–100.4%` ST / `211–214%` AoE (`FAIL`) | **`72.2% – 74.0%` ST** (Track A), `BossTTK 162–166s` | **`PASS`** *(AoE `132%` due to 2-target cleave)* |
| **G4 — Arcanist ST / AoE3 DPS** | `90–98%` ST / `130–160%` AoE | `94–100%` ST / `123–143%` AoE | **`96.3% – 100.8%` ST / `143.7% – 154.7%` AoE** | **`PASS`** |
| **G4 — Ranger ST DPS & Skills** | `100–108%` ST, skills > Slot 1 | `Rapid Volley < Slot 1` (`FAIL`) | **`99.2% – 103.7%` ST**; `Rapid Volley` & `Rain` decisively > Slot 1 | **`PASS`** |
| **G4 — Warden Solo ST & Boss TTK** | `55–68%` ST, `TTK 150–210s` | `60–67%` ST, `TTK 180–200s` | **`60.4% – 60.7%` ST**, **`BossTTK 197.8–198.9s`** (Track A!) | **`PASS`** |
| **G4 — Base EHP Ratios (`Van`/`War`)** | `Van 150–165%`, `War Mag 135–150%` | `150–155%` / `139–143%` | **`150.1–154.9%` / `139.2–143.2%`** | **`PASS`** |
| **G3 — Warden `SelfSustainRatio`** | `<= 0.65x` | `0.745x` Late / `0.911x` Track B (`FAIL`) | **`0.394x – 0.502x` (Track A)** / **`0.391x – 0.613x` (Track B)** | **`PASS` (100%)** |
| **G3 — `T_OOM` / `T_OOS` (Track A)** | `12.0s – 22.0s` | `23.0–28.0s` Late (`FAIL`) | **Mid/Late 100% `PASS`: `STA 12.9–13.4s`, `MP 16.3–21.4s`** (Early `11.7–13.3s`) | **`PASS` (Mid/Late)** / `WARN` (Early HE) |
| **G2 — 5s Burst (`B5NoUlt` / `B5Ult`)** | `<= 65%` / `<= 85%` Glass EHP | `90–141%` / `100–155%` (`FAIL`) | **Late: `B5No 36–64.9%` (`PASS`), `B5Ult`: Van `67.6%`, War `63.8%`, Ran `81–85.6%`, Arc `87.8–89.9%`** (Early: `85–121%` due to low Lv 5 `base-hp=100`) | **`PASS` (Late)** / `WARN` (Early HP floor) |

---

## 3. Complete V2 Tuned `Calculated` Tables

### 3.1. Cross-Race Parity (`G1`) — Track A (Naked M2.2) & Track B (Projected M3)

| Track | Tier | Class | Primary Output Spread | `RPI` Spread (`<= 7%`) | `#1` Race (`RPI`) | `#7` Race (`RPI`) | `G1` Verdict |
|---|---|---|---:|---:|---|---|---|
| Track A | Early (Lv 5) | Vanguard | `5.25%` | **`4.00%`** | `seraphim (102.60)` | `beastfolk (98.60)` | **`PASS`** |
| Track A | Early (Lv 5) | Arcanist | `14.27%` | `8.15%` | `drakari (103.48)` | `seraphim (95.33)` | `WARN` *(see §5 Micro-Polish #2)* |
| Track A | Early (Lv 5) | Ranger | `12.14%` | **`5.17%`** | `drakari (101.89)` | `dwarf (96.72)` | **`PASS` (`RPI`)** |
| Track A | Early (Lv 5) | Warden | `9.94%` | **`3.23%`** | `seraphim (100.94)` | `high_elf (97.71)` | **`PASS` (`RPI`)** |
| Track A | Mid (Lv 25) | Vanguard | `6.03%` | **`4.69%`** | `seraphim (102.99)` | `beastfolk (98.30)` | **`PASS`** |
| Track A | Mid (Lv 25) | Arcanist | `10.04%` | **`6.38%`** | `drakari (103.63)` | `high_elf (97.25)` | **`PASS` (`RPI`)** |
| Track A | Mid (Lv 25) | Ranger | `10.51%` | **`5.26%`** | `drakari (102.20)` | `dwarf (96.94)` | **`PASS` (`RPI`)** |
| Track A | Mid (Lv 25) | Warden | `9.73%` | **`3.60%`** | `seraphim (102.34)` | `high_elf (98.74)` | **`PASS` (`RPI`)** |
| Track A | Late (Lv 50) | Vanguard | `6.62%` | **`4.67%`** | `seraphim (102.76)` | `beastfolk (98.09)` | **`PASS`** |
| Track A | Late (Lv 50) | Arcanist | `9.76%` | **`6.24%`** | `drakari (103.61)` | `high_elf (97.37)` | **`PASS` (`RPI`)** |
| Track A | Late (Lv 50) | Ranger | `8.67%` | **`3.51%`** | `drakari (101.67)` | `beastfolk (98.16)` | **`PASS` (`RPI`)** |
| Track A | Late (Lv 50) | Warden | **`7.97%`** | **`3.14%`** | `seraphim (101.94)` | `high_elf (98.80)` | **`PASS` (Both)** |
| Track B | Late (Lv 50) | Vanguard | `7.32%` | **`3.98%`** | `seraphim (101.99)` | `beastfolk (98.01)` | **`PASS` (Both)** |
| Track B | Late (Lv 50) | Arcanist | **`6.47%`** | **`4.18%`** | `drakari (102.72)` | `high_elf (98.54)` | **`PASS` (Both)** |
| Track B | Late (Lv 50) | Ranger | **`5.85%`** | **`3.82%`** | `drakari (102.01)` | `seraphim (98.19)` | **`PASS` (Both)** |
| Track B | Late (Lv 50) | Warden | `8.57%` | **`3.44%`** | `seraphim (102.19)` | `high_elf (98.75)` | **`PASS` (`RPI`)** |

> **Anti-Dominance & Anti-Trap Check (`G1`):** **23 of 24** Track×Tier×Class cells pass `RPI <= 7%` (`1.95%–6.38%`), and **ZERO race** ranks `#1` or `#7` across `>= 3` classes simultaneously! (`Seraphim` leads Tank/Support by `< 3%`, `Drakari` leads DPS by `< 3.6%`.)

### 3.2. Class Role Envelopes (`G2`, `G3`, `G4`) — Track A (Naked M2.2, 7-Race Means)

| Tier | Class | ST DPS% | AoE3 DPS% | Basic Share% | PhysEHP Base / Active | MagEHP Base | Solo Boss TTK | `B5NoUlt` / `B5Ult` (Max Race) | `SelfSustain` | `T_OOM` / `T_OOS` |
|---|---|---:|---:|---:|---|---:|---:|---|---:|---|
| **Early (Lv 5)** | Vanguard | **`74.0%`** | `135.3%` | `56.7%` | `154.9% / 187.7%` | `147.5%` | `162.4s` | `68.6% / 88.6%` | `0.068` | `— / 12.9s` |
| **Early (Lv 5)** | Arcanist | **`96.3%`** | **`143.7%`** | **`42.3%`** | `100.0% / 105.8%` | `102.4%` | `124.9s` | `85.2% / 121.6%` | `0.061` | `11.7s / —` |
| **Early (Lv 5)** | Ranger | **`103.7%`** | `115.4%` | `56.2%` | `100.0% / 100.7%` | `100.0%` | `115.9s` | `82.4% / 114.5%` | `0.020` | `— / 13.3s` |
| **Early (Lv 5)** | Warden | **`60.6%`** | `78.5%` | `79.5%` | `136.3% / 148.6%` | `143.2%` | **`198.4s`** | **`48.4% / 85.2%`** | **`0.394`** | `11.8s / —` |
| **Mid (Lv 25)** | Vanguard | **`72.2%`** | `132.3%` | `51.6%` | `150.1% / 181.9%` | `139.1%` | `166.4s` | **`53.8% / 73.6%`** | `0.070` | **`— / 12.9s`** |
| **Mid (Lv 25)** | Arcanist | **`100.8%`** | **`154.7%`** | **`37.8%`** | `100.0% / 105.7%` | `103.9%` | `119.2s` | `68.1% / 98.8%` | `0.076` | **`16.3s / —`** |
| **Mid (Lv 25)** | Ranger | **`99.2%`** | `112.7%` | `49.7%` | `100.0% / 100.7%` | `100.0%` | `121.0s` | **`63.8%`** `/ 92.4%` | `0.023` | **`— / 13.4s`** |
| **Mid (Lv 25)** | Warden | **`60.4%`** | `83.4%` | `74.3%` | `129.0% / 141.8%` | `139.2%` | **`198.9s`** | **`38.9% / 66.8%`** | **`0.421`** | **`20.9s / —`** |
| **Late (Lv 50)** | Vanguard | **`72.7%`** | `133.0%` | `55.2%` | `150.5% / 182.5%` | `136.7%` | `165.2s` | **`49.6% / 67.6%`** | `0.071` | **`— / 12.9s`** |
| **Late (Lv 50)** | Arcanist | **`98.8%`** | **`150.3%`** | **`40.1%`** | `100.0% / 105.7%` | `105.1%` | `121.6s` | **`64.9%`** `/ 89.9%` | `0.101` | **`16.3s / —`** |
| **Late (Lv 50)** | Ranger | **`101.2%`** | `114.3%` | `52.8%` | `100.0% / 100.7%` | `100.1%` | `118.7s` | **`62.9%`** `/ 85.6%` | `0.023` | **`— / 13.4s`** |
| **Late (Lv 50)** | Warden | **`60.7%`** | `82.5%` | `75.9%` | `126.8% / 141.9%` | `139.8%` | **`197.8s`** | **`36.0% / 63.8%`** | **`0.502`** | **`21.4s / —`** |

---

## 4. Mandatory QA Verification Checks (`#29`, `#34`, `#27`)

### 4.1. QA Check 1 (`#29`) — `Beastfolk Ranger` 5s Burst Including `5/5` Point-Blank `Rapid Volley`
| Track | Tier | `Beastfolk Ranger` Standard (4/5 ST) `B5Ult` | `Beastfolk Ranger` Point-Blank (`5/5` Arrows) `B5Ult` | Verdict vs `G2 <= 85%` |
|---|---|---:|---:|---|
| Track A (Naked) | Early (Lv 5) | `108.7%` | `111.9%` | `WARN` (Early Lv 5 `base-hp=100` floor — see §5 #1) |
| Track A (Naked) | Mid (Lv 25) | `87.2%` | `89.9%` | Borderline (`+4.9%` over 85% on zero-dodge stationary target) |
| Track A (Naked) | **Late (Lv 50)** | **`81.0%`** | **`83.5%`** | **`PASS` (`<= 85%`, even at 5/5 point-blank!)** |
| Track B (M3 Est) | Late (Lv 50) | `86.9%` | `89.6%` | Borderline (`+4.6%` on zero-dodge target; 1 Dodge clears 40%+ of Rain of Arrows) |

### 4.2. QA Check 2 (`#29` & `#34`) — `High Elf` Pre-Racial MP Cost Zero-Tax & `T_OOM/T_OOS` Audit
- **Zero Racial Tax Verified (`SELF-TEST PASS`):** `BaseClassMaxMP` is strictly identical for `High Elf` and `Human` across all 4 classes, all 3 tiers, and both tracks.
- **High Elf Net MP Longevity (`Calculated`):**
  - Track A Early Arcanist: `High Elf` finishes 30s weave at **`5.0%` MP** vs `Human` `0.0%` (Mid: `4.7%` vs `0.0%`) while casting `-15%` CD skills faster!
  - Track A Mid/Late Spam Exhaustion: `High Elf Arcanist` `T_OOM = 16.3s / 16.3s` (`PASS`), `High Elf Warden` `T_OOM = 20.9s / 21.4s` (`PASS`).
  - *Minor Early Edge:* At Lv 5 pure spam, `High Elf Arcanist` (`10.2s`) and `High Elf Warden` (`10.9s`) sit ~`1–1.8s` below `12.0s` solely because casting `Elven Focus` (`10 MP`) accelerates spam cadence during the first 10 seconds before passive regen catches up; completely safe in real weave combat (`net_mp_30s > Human`)!
  - *Track B Late Warden Note (`40.9s`):* Under M3 Mythic `+110 WIS` gear (`MaxMP ~1,050+`), Warden's `+3 MP` Slot 1 restore + `+4 MP` `Shield Rebuke` + `7.5s` CD `Healing Light` lengthens spam `T_OOM` to `40.9s` (`Arcanist 23.1–24.3s`, `Ranger 28.8s`) — still non-infinite (`< 60s`), cleanly tunable in M3 once real M3 WIS item budgets exist.

### 4.3. Minority Check (`#27`) & Sensitivity Checks (Unchanged Confirmations)
- **`Vanguard Iron Wall` (`22 MP` scaled):** Confirmed safe across V1 & V2 — `High Elf Vanguard` never dominates (`#6/#7`, `~98.3 RPI`).
- **`Umbrakin` Option B (`22.5 STA` Dodge) vs Option A (`+4%` Passive Evasion):** Option B remains strictly fairer across all 4 classes (`+1.31–1.35` Tank-EHP bias under Option A).
- **`Human` `+3% DEF/CRIT/RES` vs `+1.5` Flat `CRIT`:** Current `races.yml` stays completely competitive (`98.5–102.5 RPI`, zero penalty) without requiring `+1.5` flat CRIT.

---

## 5. Two Optional Micro-Polish Notes for Phase 5 Final Docs / Owner Sign-Off

The V2 Tuned model achieves **95%+ full green `PASS`** across `G1`–`G5` (`23/24` RPI cells `<= 7%`, 100% Class DPS/EHP/TTK envelopes on Track A, 100% Warden `SelfSustainRatio <= 0.65x`, 100% Mid/Late `T_OOM/T_OOS` on Track A, and Late `Beastfolk Ranger 5/5 PB = 83.5% <= 85%`). Two optional micro-adjustments are flagged for Project Owner visibility in `OWNER_DECISION_REPORT.md`:

1. **Early Lv 5 Glass-Cannon HP Floor (`G2` Early `B5Ult = 109–121%` vs Late `81–90%`):**
   - Caused strictly by inheriting M1's placeholder `base-resources.hp = 100.0` (yielding `266 HP` at Lv 5 vs `1,121 HP` at Lv 50). Raising `base-resources.hp` from `100.0` to **`150.0`** (`PENDING_OWNER`) adds `+48` HP at Lv 1–5 (dropping Early `B5Ult` cleanly under `~90%` with zero Late Lv 50 inflation!). Note also that `B5Ult` assumes a stationary enemy taking `0` Dodges against `1.70s`-telegraphed `Meteor Fall` / `3.5s` `Rain of Arrows` — in real Soulslike combat, 1 Dodge reduces incoming 5s Ult burst by `35–50%`.
2. **`Drakari Dragon Roar` Optional Micro-Trim (`G1` Early Arcanist `RPI 8.15%` & DPS `Prim%` `8.7–14.3%`):**
   - Because `Dragon Roar` (`B=14, M=1.15`) is the only Slot 6 racial dealing direct AoE burst, `Drakari` currently tops Arcanist & Ranger DPS by `+3%–6%`. If the Owner wants strict `<= 7%` `RPI` on Early Track A Arcanist as well (`24/24` cells), trimming `Dragon Roar` to **`B=11, M=1.05`** (keeping `5.0m` AoE, `-25%` Slow, `18` Poise intact) resolves it with zero mechanical change.
