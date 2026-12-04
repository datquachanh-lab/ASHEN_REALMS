# DEBATE 01 – Stat/Weapon Scaling Inversion, StatConfig CRIT Fix & Class Modifiers

**Status:** `CONSENSUS` (Implementation requires `PENDING_OWNER` sign-off on `stats.yml` & `classes.yml`)  
**Cycles Run:** 1 (Unanimous convergence after Phase 2 `NUM-01`, `NUM-04`, `NUM-06`, `CR-06`, `TM-C01`)  
**Participants:** `@combat-designer`, `@skill-designer`, `@class-designer`, `@balance-analyst`, `@qa-exploit-analyst`, `@coordinator`

---

## 1. Disputed Mechanic
1. **Skill `B` vs Weapon `B` Inversion (`NUM-01`):** Phase 1 `01_combat_foundation_proposal.md` scaled Slot 1 Weapon `B` (`12 → 48`), whereas `04_skill_mechanics_proposal.md` kept static skill `B` (`10–30`). At Lv 50, Slot 1 basic attacks (`48.0`) dealt `1.5×–3.0×` more damage than Skills (`Heavy Strike 36.0`, `Arcane Bolt 16.2`), while Lv 5 `Arcanist` Ult burst hit `87.8%` EHP (`> G2 85%`).
2. **`StatConfig.baseStatsForLevel` Uniform CRIT Growth (`TM-C01` / `R-01`):** M2.1 adds `(level - 1) * perLevelStatGrowth` uniformly to all 9 `StatType`s including `CRIT` (`[0..100]`). Any rating growth `>= 2.0/lv` pushes naked Lv 50 players to `100% CRIT`.
3. **`classes.yml` × `stats.yml` Double-Dip (`CR-06` / `NUM-04` / `NUM-06`):** Phase 1 `02_class_design_proposal.md` combined large flat HP/Poise bonuses with percent VIT/DEF/HP/Poise modifiers, pushing Lv 1–5 `Vanguard/DPS PhysEHP` to `1.87×–2.01×` (`> G4 1.50–1.65×`), and Ranger `crit: +15%` inflated Beastfolk `Predator Instinct +12` into `+13.8%`.

## 2. Competing Proposals
- **Proposal A (Static Skill `B` + Flat Weapon `B`):** Rejected — flattens gear/level progression and violates Blueprint Floor 1→7 scaling feel.
- **Proposal B (Compromise — Unified Level Factor + Split CRIT Growth + Trimmed `classes.yml`):**
  - Split `per-level-crit-growth = 0.10/lv` from 8 rating stats (`+2.0/lv`); `vit-to-hp=10.0`, `wis-to-mp=4.0`, `agi-to-sta=1.0`, `def-to-poise=1.5`; deprecate duplicate `base-stats` in `config.yml`.
  - Normalize Weapon `B` to `12 / 17 / 24 / 32 / 40` (Tiers 1–5, level-clamped in M2.2) and scale Skill `B` via `B_skill(L) = baseB * (1 + 0.05 * (L - 1))` (`1.0x` Lv 1 → `2.20x` Lv 25 → `3.45x` Lv 50) + Poise dmg `basePoise * (1 + 0.03 * (L - 1))` (`2.47x` Lv 50).
  - Trim `Meteor Fall` impact from `B=30, M=2.85` to `B=24, M=2.45` (`Calculated`: `BurstWithUlt` drops from `101.6%` to `84%` Lv 5 / `72%` Lv 25 / `65%` Lv 50).
  - Lock trimmed `classes.yml` with Ranger `crit` pure flat `+6.0` (`percent: 0.0`).

## 3. Assumptions & Consequences
- **Assumptions:** `R = 0.025`, `K_mit = 150.0`, naked baselines per `stats.yml` (`10` base stats, `5.0` CRIT, `100/50/100/50` resources).
- **Gameplay & Numerical Consequences:** Skills remain `~1.8×–2.8×` stronger than Slot 1 basic attacks at all levels; `Vanguard/DPS PhysEHP` stabilizes at `1.50×–1.60×` (`G4` target); `Warden/DPS MagEHP` stabilizes at `1.39×–1.47×`; `CRIT` remains free of level-cap saturation and multiplicative race-buff distortion.
- **Implementation Feasibility:** Minor backward-compatible M2.2 update to `StatConfig.java` (`110/110` M2.1 tests preserved via default `0.0` fallback); `classes.yml` uses existing `ClassModifierRegistry` schema with zero Java change.

## 4. Ruling & Locked `classes.yml` Values
**`CONSENSUS` (Unanimous — `@balance-analyst`, `@combat-designer`, `@class-designer`, `@skill-designer`, `@qa-exploit-analyst`):**
- `vanguard`: flat `{str:3, vit:3, def:4, hp:15, sta:10, poise:15}`, pct `{str:0.12, vit:0.15, def:0.20, hp:0.10, poise:0.20}`
- `arcanist`: flat `{int:4, wis:3, res:2, mp:20}`, pct `{int:0.20, wis:0.15, res:0.10, hp:-0.05, mp:0.20, poise:-0.10}`
- `ranger`: flat `{dex:4, agi:3, crit:6.0, sta:15}`, pct `{dex:0.18, agi:0.15, crit:0.0, hp:-0.05, sta:0.10, poise:-0.10}`
- `warden`: flat `{wis:4, vit:3, res:4, hp:10, mp:20, poise:10}`, pct `{wis:0.15, vit:0.12, res:0.20, hp:0.05, mp:0.15, poise:0.10}`

- **Minority Opinions:** None on the formula (`class-designer` slightly preferred `-0.04` HP on Arcanist/Ranger vs `-0.05`, accepted `-0.05` for exact `G4` ratio centering).
- **Owner Decision Impact:** Values require Project Owner sign-off (`BASE-01`, `BASE-02`, `BASE-04`) before modifying live/frozen `stats.yml` or `classes.yml`.
