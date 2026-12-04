# DEBATE 04 – Racial Mechanics: Umbrakin +4%, Veil of Shadow, Drakari & Human +3%

**Status:** `CONDITIONAL_CONSENSUS` (Primary recommendation + explicit `PENDING_OWNER` alternatives for Umbrakin & Human)  
**Cycles Run:** 1 (Full specialist alignment)  
**Participants:** `@race-designer`, `@combat-designer`, `@class-designer`, `@balance-analyst`, `@qa-exploit-analyst`, `@skill-designer`, `@coordinator`

---

## 1. Disputed Mechanics
1. **`Umbrakin` Passive `+4% Né tránh`:** `03` & `01` floated `+4% Passive Evasion` (matching literal wording, `+4.17%` effective EHP), whereas `02`, `05`, `06` warned RNG evasion betrays Soulslike determinism, favors `Vanguard/Warden` Tanks over `Ranger`, and mismatches 20-TPS Dodge ticks (`0.32` ticks).
2. **`Veil of Shadow` Unsanctioned `+15%` Ambush (`CR-QA-06`):** `04` added `+15%` next-hit damage, breaking `Human Resolve` (`+8%`) identity and pushing `Umbrakin Ranger` to `5.41×` single-hit crit (`> G2 35%` EHP).
3. **`Drakari Dragon Roar` Scaling (`NUM-03`):** `04` restricted scaling to `max(STR, INT)`, leaving Drakari `Ranger` (`DEX`) & `Warden` (`WIS`) `3.6×` behind by Lv 50.
4. **`Human` `+3% chỉ số phụ` (`NUM R-02`):** `races.yml` temporary `DEF/CRIT/RES +3%` gives only `+0.15%` CRIT at Lv 1 (`5.0 * 1.03 = 5.15`), far weaker than other racial passives.

## 2. Competing Proposals & Compromises
- **`Umbrakin +4% Né tránh` (`CONDITIONAL_CONSENSUS` + `PENDING_OWNER`):**
  - **Council Primary Recommendation — Option B (`Zero-RNG Soulslike`):** `-10%` Dodge `STA` cost (`22.5` vs `25.0 STA`). Completely deterministic, benefits Dodge-heavy `Ranger/Arcanist/Skirmishers`, adds `0` EHP inflation for Tanks, `20-TPS` exact.
  - **Explicit `PENDING_OWNER` Alternative — Option A (`Literal Passive Evasion`):** `+4.0%` Evasion against **direct non-AoE, non-DoT, non-True, non-Wipe hits** only (re-checked in Phase 4 `balance_model.py` for EHP parity).
  - Universal Umbrakin penalty `-3% Healing Received` applies to active heals, potions, and in-combat healing effects (excludes Shields and OOC passive regen).
- **`Veil of Shadow` (`CONSENSUS`):**
  - **Deleted** `04`'s unsanctioned `+15%` Ambush damage bonus.
  - Locked at **`15 MP`, `28.0s` CD, `3.0s` Stealth**, `0` i-frames, faint `0.3s` shadow trail.
  - Strictly **breaks immediately** on: cast-windup start, Slot 1 attack, skill use, `Dodge`, `Shadow Step`, `Hunter Trap` placement, or taking any damage.
  - **Zero Boss Encounter Reset:** Stealth drops target lock on trash/adds temporarily and uses a `1.5s` lost-sight strike/de-aggro rule against Bosses without ever resetting Boss HP or resetting encounter phases.
- **`Drakari Dragon Roar` (`CONSENSUS`):**
  - Locked at **`S = max(STR, INT, DEX, WIS)`** (`ElementType.FIRE`), **`B = 14.0`** (level-scaled per `DEBATE_01`), **`M = 1.15`**, **`18` base Poise dmg**, **`-25%` Slow for `3.0s`** (strongest-only, does not stack with `Frost Nova`), **`0.35s` windup** (`-30%` self-slow), **`5.0m` radius**, **`15 STA`, `24.0s` CD**.
  - Explicitly **excluded from triggering `Arcanist` `Thermal Shatter`** so Drakari does not become mandatory for Arcanist (`Part VII #3`).
- **`Human` Passive (`PENDING_OWNER`):**
  - Retain `races.yml` `+3% DEF, +3% CRIT, +3% RES` (`TODO/CONFIRM`, zero negative penalty, universal `+8% DMG` `Human Resolve` at `12 STA / 24s CD / 5.0s`), and escalate Phase 4's exact Human `RPI` spread alongside Owner Option (`+1.5` flat `CRIT` instead of `+3%` CRIT) in `OWNER_DECISION_REPORT.md`.

## 3. Minority Opinions
- `@race-designer` noted Option A (`+4%` Passive Evasion) reads closest to Blueprint text (`"+4% Né tránh"`) but fully endorses Option B as Council Primary given Soulslike design purity and Phase 2 math showing Tank EHP bias under Option A.
