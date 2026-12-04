# PHASE 5 – REVISED CLASS DESIGN SPECIFICATION (M2.2 FINAL)
**Document ID:** `02_class_revised.md`  
**Author:** Agent 02 – Class Designer (`class-designer`)  
**Project:** ASHEN REALMS: THE ETERNAL TOWER — Milestone 2.2 (Combat & Skill Foundation)  
**Synchronization Baseline:** Frozen M2.1 Baseline + Phase 3 Rulings (`DEC-01`–`DEC-09`) + Phase 4 V2 Tuned Model (`balance_model.py`, `P5-01`–`P5-06`, Board `#31`–`#37`)  
**Output Path:** `design_workspace/M2_2_GAME_DESIGN_COUNCIL/05_revised_design/02_class_revised.md`

---

## 0. Epistemic Discipline, Status Legend & M2.1 Baseline Lock

- **`CONFIRMED`:** Frozen in M2.1 (`MILESTONE_2_1_BASELINE_FREEZE.md`), `PlayerClass.java`, `CharacterStats.java`, `ClassModifierRegistry.java`, or `MASTER_BLUEPRINT.md` (II.1–II.5).
- **`PROPOSED` (Council-Locked V2):** Synchronized across all 6 council specialists and verified in `balance_model.py` V2 (`BALANCE_MODEL_REPORT.md`).
- **`PENDING_OWNER`:** Requires Project Owner approval before implementation (`classes.yml` values, `stats.yml` scaling, optional `OPT-01` / `OPT-02` polish, PvP scope).
- **`Calculated`:** Derived deterministically from `balance_model.py` (`CharacterStats.java` mirror + `dt = 0.05s` simulation). **No live Paper 1.21.4 server runtime combat test was executed.**
- **`Estimated`:** Projected M3 gear (`TrackB_M3Est`), M4 Boss pressure, and live gameplay feel.

### Major Phase 3–4 Revisions Incorporated vs Phase 1 Draft (`02_class_design_proposal.md`)
1. **Eliminated `classes.yml` × `stats.yml` Double-Dip (`CR-06` / `NUM-04` / `NUM-06`):** Trimmed redundant `resource-modifiers` so Vanguard/Warden EHP ratios stay in `G4` bands across Lv 1–50, and set Ranger `CRIT` to pure flat `+6.0` (`percent: 0.0`) so `Predator Instinct` (`+12.0`) and Amethyst Runes are never distorted.
2. **Enforced `CLAMP_CURRENT`-Safe Hyper-Armor (`CR-05`):** Replaced `+25/+30 Temporary Poise` max-resource buffs on `Heavy Strike` and `Arcane Shield` with transient `% Poise Damage Reduction` flags (`50%` Poise-DR) compatible with M2.1 `CLAMP_CURRENT`.
3. **Resolved Infinite Resource & Sustain Loops (`CR-01` / `NUM-02` / `P5-05` / `P5-06`):** Removed free Slot 1 STA restore for Vanguard/Ranger and Slot 1 MP restore for Arcanist; tightened Warden Slot 1 to `+3 MP (1.5s ICD)` and `Shield Rebuke` to `+4 MP`; adopted `Healing Light` `7.5s` CD, `B_heal(L)` `0.030/lv`, `Guardian Bond` solo regen `1.5% MaxHP/s`, and pre-racial hybrid `MP` / `0.015/lv` `STA` cost scaling.
4. **Enforced Strict Caps & Anti-Exploit Rules (`CR-02`–`CR-04`, `P5-01`–`P5-04`):** Locked multiplicative Buff-DR cap (`65%` Non-Ult / `75%` Ult, `C * BuffDR >= 0.12`), unified `45% MaxHP` Shield Cap, `Guardian Bond` `25%` pre-mitigation split + 1-hop `REDIRECTED_BOND`, `Shadow Step` `0.0s` i-frames + `0.8s` post-Dodge lockout + capped `Deadeye Rhythm`, `P5-01` Slot 1 `0.90–1.00s` cadence + `#32` Warden offensive guardrail, and `P5-02`/`P5-03` Vanguard/Ranger `B`/`M` tuning.

---

## 1. Locked `config/classes.yml` & Shared Combat Parameters (`PROPOSED` / `PENDING_OWNER`)

### 1.1 Exact `config/classes.yml` Specification (`DEC-03`, Synchronized with `ClassModifierRegistry.java`)
All 4 classes preserve exact `PlayerClass.java` IDs and Blueprint `primary-stats`:

```yaml
# PROPOSED M2.2 config/classes.yml (DEC-03 Locked — PENDING_OWNER)
classes:
  vanguard:
    primary-stats: ["STR", "VIT", "DEF"]
    stat-modifiers:
      flat:
        str: 3.0
        vit: 3.0
        def: 4.0
      percent:
        str: 0.12
        vit: 0.15
        def: 0.20
    resource-modifiers:
      flat:
        hp: 15.0
        sta: 10.0
        poise: 15.0
      percent:
        hp: 0.10
        poise: 0.20

  arcanist:
    primary-stats: ["INT", "WIS"]
    stat-modifiers:
      flat:
        int: 4.0
        wis: 3.0
        res: 2.0
      percent:
        int: 0.20
        wis: 0.15
        res: 0.10
    resource-modifiers:
      flat:
        mp: 20.0
      percent:
        hp: -0.05
        mp: 0.20
        poise: -0.10

  ranger:
    primary-stats: ["DEX", "AGI", "CRIT"]
    stat-modifiers:
      flat:
        dex: 4.0
        agi: 3.0
        crit: 6.0
      percent:
        dex: 0.18
        agi: 0.15
        crit: 0.0
    resource-modifiers:
      flat:
        sta: 15.0
      percent:
        hp: -0.05
        sta: 0.10
        poise: -0.10

  warden:
    primary-stats: ["WIS", "VIT", "RES"]
    stat-modifiers:
      flat:
        wis: 4.0
        vit: 3.0
        res: 4.0
      percent:
        wis: 0.15
        vit: 0.12
        res: 0.20
    resource-modifiers:
      flat:
        hp: 10.0
        mp: 20.0
        poise: 10.0
      percent:
        hp: 0.05
        mp: 0.15
        poise: 0.10
```

### 1.2 Shared Formula & Cost Rules (`DEC-01`, `DEC-02`, `DEC-04`, `P5-01`, `P5-05`, `P5-06`)
- **`StatConfig` (`DEC-01`):** `8` rating stats `+2.0/lv`, `CRIT +0.10/lv` (excluded from flat growth bug), `vit-to-hp: 10.0`, `wis-to-mp: 4.0`, `agi-to-sta: 1.0`, `def-to-poise: 1.5`.
- **Weapon `B` Tiers (`P5-01`):** `Unarmed=6`, `T1=10`, `T2 (Lv 5)=13`, `T3 (Lv 25)=18`, `T4=24`, `T5 (Lv 50)=30`.
- **Skill Scaling:**
  - Offensive `B_skill(L) = baseB * (1 + 0.050 * (L - 1))`
  - Healing / Shield `B_heal(L) = baseB * (1 + 0.030 * (L - 1))` (`P5-05`)
  - Poise Damage `PoiseDmg(L) = basePoise * (1 + 0.030 * (L - 1))`
  - `R = 0.025`, `K_mit = 150.0` (`C_min = 0.20`), `CritMult = 1.50` (`Seraphim 1.47`)
- **Skill Cost Scaling (`P5-06`):**
  - `MP_cost(L) = round(base * (1 + 0.030*(L-1)) + 0.020 * max(0, BaseClassMaxMP - 220))` *(computed from pre-racial `BaseClassMaxMP` so `High Elf +5% MP` is never taxed)*
  - `STA_cost(L) = round(base * (1 + 0.015*(L-1)))` *(Dodge fixed at `25.0 STA` / `22.5 STA` Umbrakin Option B)*
- **In-Combat Regen & Delays:** `MP = 1.5 + 0.5% MaxMP/s` (`2.5s` spend delay); `STA = 8.0 + 2.5% MaxSTA/s` (`1.2s` Dodge delay / `0.5s` skill delay).
- **Verified `Calculated` V2 Track A Envelopes (7-Race Means across Early Lv 5 / Mid Lv 25 / Late Lv 50):**

| Class | ST DPS% | AoE3 DPS% | BasicShare% | PhysEHP (Base / Active) | MagEHP Base | Solo Boss TTK | `SelfSustain` | `T_OOM` / `T_OOS` | `RPI` Spread (`G1`) |
|---|---:|---:|---:|---|---|---:|---:|---|---|
| **Vanguard** | `72.2–74.0%` | `132.3–135.3%` | `51.6–56.7%` | `150.1–154.9%` / `181.9–187.7%` | `136.7–147.5%` | `162.4–166.4s` | `0.068–0.071` | `STA: 12.9s` | **`3.90%–4.69%`** (`PASS`) |
| **Arcanist** | `96.3–100.8%` | `143.7–154.7%` | `37.8–42.3%` | `100.0%` / `105.7–105.8%` | `102.4–105.1%` | `119.2–124.9s` | `0.061–0.101` | `MP: 11.7s / 16.3s` | **`4.18%–6.38%`** (`5/6 PASS`; Early `8.15%`*) |
| **Ranger** | `99.2–103.7%` | `112.7–115.4%` | `49.7–56.2%` | `100.0%` / `100.7%` | `100.0–100.1%` | `115.9–121.0s` | `0.020–0.023` | `STA: 13.3–13.4s` | **`3.51%–5.26%`** (`PASS`) |
| **Warden** | `60.4–60.7%` | `78.5–83.4%` | `74.3–79.5%` | `126.8–136.3%` / `141.8–148.6%` | `139.2–143.2%` | `197.8–198.9s` | `0.394–0.502` | `MP: 11.8s / 20.9–21.4s` | **`1.95%–3.88%`** (`PASS`) |

*\*Note: Early Track A Arcanist `8.15%` spread from `Dragon Roar` direct burst is flagged as optional Owner micro-polish `OPT-02` (`B=11, M=1.05`).*

---

## 2. Class 1: VANGUARD (`vanguard`)

### 2.1 Core Soulslike Identity & Slot 1 Basic Attack
- **Blueprint Archetype (`CONFIRMED`):** Tank / Đấu sĩ (`STR, VIT, DEF`, `Material.SHIELD`).
- **Tactical Identity:** The **Calculated Poise-Trading Bulwark**. Anchors frontlines through timed `Shield Bash` interrupts, reactive `Counter Stance` parries, and `Resolve`-empowered `Heavy Strike` punishes while respecting `65%`/`75%` Buff-DR limits.
- **Secondary Stats (`PROPOSED`):** `AGI` (STA buffer for Dodge + skills) > `RES` (magic defense) > `CRIT`.
- **Slot 1 (`Broadsword Cleave`, `P5-01`/`P5-02`):** Left-Click melee, `1.00s` base interval (`0.60s` AGI floor), `M = 0.72` primary + `0.40` splash (max 2 secondary targets, `aoe_targets = 3`), `S = STR`, `PHYSICAL`, `8.0` base Poise dmg, **`0` cost, `0` STA restore**.

### 2.2 Class Passive (`PROPOSED`): **Unwavering Resolve** (Trimmed)
- **Trigger:** Gains **`+1` stack** on `Shield Bash`, **`+2` stacks** on `Iron Wall`, `Counter Stance`, or `Unbreakable` (max `5` stacks, `8.0s` duration; cleared if Poise breaks to `0`).
- **Effect:** `Heavy Strike` consumes all stacks for **`+4%` multiplicative damage per stack** (up to `+20%`), rewarding defensive timing with offensive punish conversion.

### 2.3 Revised Skill Kit (`CONFIRMED` Names, V2 Synchronized Specs)

| Slot | Skill Name (`CONFIRMED`) | Base Cost | Scaled (Lv 5 / 25 / 50) | CD | Cast / Dur | `B` | `M` | `S` / Elem | Base Poise | Key V2 Mechanics & Guardrails |
|---|---|---|---|---:|---|---:|---:|---|---:|---|
| **2** | **`Shield Bash`** | `18 STA` | `19 / 24 / 31` | `7.0s` | `0.15s` / `1.2s` | `10.0` | `1.05` | `DEF` / `PHYS` | `35.0` | `aoe_targets=2`; `1.2s` Stun (`HARD_CC` DR; Boss → Poise dmg); `+1 Resolve`. |
| **3** | **`Heavy Strike`** | `26 STA` | `28 / 35 / 45` | `9.0s` | `0.55s` / `5.0s` | `14.0` | `1.70` | `STR` / `PHYS` | `30.0` | `aoe_targets=2`; **`50%` Poise-DR Hyper-Armor** (`CLAMP_CURRENT`-safe); `+20%` vs Stunned; consumes `Resolve` (`+4%/stack`); `-15% DEF` `5.0s`. |
| **4** | **`Iron Wall`** | `22 MP` | `25 / 39 / 60` | `18.0s` | `0s` / `4.5s` | `0` | `0.00` | `BUFF` | `0` | **`-35%` incoming DR** (multiplicative, `<=65%` cap); KB Immune; `6m` PvE Taunt; `+2 Resolve`; M6 party `-15%` aura (`4.5m`). *(Minority `20 STA` alt cleared as unnecessary in #28/#37.)* |
| **5** | **`Counter Stance`** | `18 STA` | `19 / 24 / 31` | `12.0s` | `0s` / `1.5s` | `13.0` | `1.55` | `STR` / `PHYS` | `40.0` | `0.25s` micro-GCD; `aoe_targets=2`; negates `75%` of **max 1 direct hit** (ignores DoT/`UNBLOCKABLE`); Riposte + `1.0s` Stagger + **`+9 STA`** + `+2 Resolve`. |
| **7** | **`Unbreakable`** *(Ult)* | `40 STA` | `42 / 54 / 69` | `55.0s` | `0.25s` / `6.0s` | `20.0` | `1.60` | `STR` / `PHYS` | `35.0` | `aoe_targets=3`; Shield `25% MaxHP` (strict **`45% MaxHP` cap**); **`-35%` DR** (`<=75%` Ult cap); CC/Poise-Break Immune; `+2 Resolve`. |

### 2.4 Rotation, Counterplay, Economy & Progression
- **Rotation:** `Shield Bash` (Stun + `+1 Resolve`) → `Heavy Strike` (`+20%` vs Stunned + `-15% DEF` Sunder) → weave Slot 1 (`1.00s`) while holding `Counter Stance` for boss telegraphs → `Iron Wall` (`22 MP`) / `Unbreakable` (`40 STA`) for heavy multi-hit phases.
- **Weaknesses & Counterplay:** Lowest base mobility; baiting `1.5s` `Counter Stance` or using `UNBLOCKABLE` red telegraphs / ground DoTs bypasses parry; `65%/75%` Buff-DR caps + `C * BuffDR >= 0.12` prevent invulnerability chaining even with `Dwarf Mountain Stance`.
- **Resource Economy & Progression:** `STA` fuels offense + `25 STA` Dodge (`T_OOS = 12.9s` pure spam), while `Iron Wall` taps `MP` so Vanguard is never locked out of mitigation when low on `STA`. Holds `72.2–74.0%` ST DPS (`162–166s` Solo Boss TTK) and `150–155%` Base PhysEHP from Lv 5 to Lv 50.

---

## 3. Class 2: ARCANIST (`arcanist`)

### 3.1 Core Soulslike Identity & Slot 1 Basic Attack
- **Blueprint Archetype (`CONFIRMED`):** DPS phép / Khống chế (`INT, WIS`, `Material.BLAZE_ROD`).
- **Tactical Identity:** The **Volatile Spell-Weaver**. Commands AoE and burst through `Arcane Bolt` → `Frost Nova` / `Flame Burst` elemental detonations, protected by `Arcane Shield` cast-armor (`50%` Poise-DR) and strict `STA` Dodge spacing.
- **Secondary Stats (`PROPOSED`):** `RES` > `AGI` (Dodge safety) > `CRIT` > `VIT`.
- **Slot 1 (`Arcane Focus Bolt`, `P5-01`):** Left-Click `12m` projectile, `0.95s` base interval (`0.60s` AGI floor), `M = 0.65`, `S = INT`, `ARCANE/MAGICAL`, `4.0` base Poise dmg, **`0` cost, `0` MP restore** (relies on `Arcane Resonance` detonations + `MP` regen).

### 3.2 Class Passive (`PROPOSED`): **Arcane Resonance**
- **Arcane Mark (`Arcane Bolt`, `4.0s`):** Detonating with `Frost Nova` grants **`+20%` M + `+4 MP`**; detonating with `Flame Burst` grants **`+15%` M + `+4 MP`**.
- **Thermal Shatter:** `Flame Burst` hitting `Frost Nova`'s `Chill` deals **`+20%` M** and consumes `Chill` *(explicitly excluded from Drakari `Dragon Roar`)*.

### 3.3 Revised Skill Kit (`CONFIRMED` Names, V2 Synchronized Specs)

| Slot | Skill Name (`CONFIRMED`) | Base Cost | Scaled (Lv 5 / 25 / 50) | CD | Cast / Dur | `B` | `M` | `S` / Elem | Base Poise | Key V2 Mechanics & Guardrails |
|---|---|---|---|---:|---|---:|---:|---|---:|---|
| **2** | **`Arcane Bolt`** | `10 MP` | `11 / 21 / 34` | `2.5s` | `0.20s` / `4.0s` | `12.0` | `1.35` | `INT` / `ARCANE` | `12.0` | `22m` projectile; applies `Arcane Mark` (`4.0s`). |
| **3** | **`Flame Burst`** | `20 MP` | `22 / 38 / 59` | `8.0s` | `0.45s` / `3.0s` | `16.0` | `1.75` | `INT` / `FIRE` | `18.0` | `16m` / `3.5m` AoE (`aoe_targets=3`); `20%` `3.0s` Burn DoT; triggers `Thermal Shatter` & `Arcane Mark`. |
| **4** | **`Frost Nova`** | `18 MP` | `20 / 35 / 54` | `12.0s` | `0.15s` / `3.0s` | `12.0` | `1.20` | `INT` / `FROST` | `20.0` | `5.0m` PBAoE (`aoe_targets=3`); `1.25s` Root (`HARD_CC` DR; Boss Poise) + `3.0s` `-35%` Chill (`<=30%` Boss Slow); detonates `Arcane Mark`. |
| **5** | **`Arcane Shield`** | `22 MP` | `25 / 42 / 64` | `16.0s` | `0s` / `5.0s` | `8.0` | `0.80` | `INT` / `ARCANE` | `10.0` | `0.25s` micro-GCD; Shield **`12 + 0.90*INT + 0.60*WIS`** (`<=45% MaxHP` cap); **`50%` Poise-DR** while shield holds; break pulse (`aoe_targets=2`). |
| **7** | **`Meteor Fall`** *(Ult)* | `45 MP` | `50 / 81 / 121` | `50.0s` | `0.90s` + `0.80s` | `24.0` | `2.45` | `INT` / `FIRE` | `45.0` | `20m` / `5.5m` AoE (`aoe_targets=3`); `1.0s` Stun core (`HARD_CC` DR) + `4×(B=6, M=0.40)` Scorched Ground (`4.0s`). |

### 3.4 Rotation, Counterplay, Economy & Progression
- **Rotation:** `Arcane Bolt` (apply `Arcane Mark`) → `Frost Nova` (peel + Root + `Chill` + `+4 MP`) → `Flame Burst` (`Thermal Shatter +20%` + Burn) → weave Slot 1 (`0.95s`) & `Arcane Bolt`; pop `Arcane Shield` before `Meteor Fall` (`0.90s` cast) to avoid Poise interrupts.
- **Weaknesses & Counterplay:** Lowest `HP` (`-5%`) and `POISE` (`-10%`); breaking `Arcane Shield` exposes `Flame Burst`/`Meteor Fall` casts to Poise interrupts; `0.90s + 0.80s` `Meteor Fall` delay is cleanly dodgeable (`0.40s` i-frames).
- **Resource Economy & Progression:** `MP` runs all 5 skills (`T_OOM = 11.7s` Early / `16.3s` Mid & Late); `STA` stays dedicated to `Dodge`. Delivers top AoE (`143.7–154.7%`) and `96.3–100.8%` ST DPS (`119–125s` Boss TTK).

---

## 4. Class 3: RANGER (`ranger`)

### 4.1 Core Soulslike Identity & Slot 1 Basic Attack
- **Blueprint Archetype (`CONFIRMED`):** DPS tầm xa / Cơ động (`DEX, AGI, CRIT`, `Material.BOW`).
- **Tactical Identity:** The **Precision Stamina Skirmisher**. Dominates single-target execution via `Hunter Trap` → `Precise Shot` / `Rapid Volley` crits while strictly budgeting one shared `STA` pool across all offensive skills, `Shadow Step`, and `Dodge`.
- **Secondary Stats (`PROPOSED`):** `VIT` > `RES` > `STR`.
- **Slot 1 (`Quick Arrow Shot`, `P5-01`):** Left-Click `22m` fast RPG arrow (zero Vanilla bow draw or arrows), `0.90s` base interval (`0.60s` AGI floor), `M = 0.80`, `S = DEX`, `PHYSICAL`, `5.0` base Poise dmg, **`0` cost, `0` STA restore**.

### 4.2 Class Passive (`PROPOSED`): **Deadeye Rhythm** (Capped)
- **Trigger:** Landing any Critical Hit with Ranger skills (`2.0s` monotonic `CombatClock` ICD — multi-arrow `Rapid Volley` triggers **at most once** per cast).
- **Effect:** Restores **`+4.0 STA`** and shaves **`-0.5s`** off `Shadow Step` remaining cooldown (**hard-capped at `-3.0s` max total shave per `Shadow Step` cast**).

### 4.3 Revised Skill Kit (`CONFIRMED` Names, V2 Synchronized Specs)

| Slot | Skill Name (`CONFIRMED`) | Base Cost | Scaled (Lv 5 / 25 / 50) | CD | Cast / Dur | `B` | `M` | `S` / Elem | Base Poise | Key V2 Mechanics & Guardrails |
|---|---|---|---|---:|---|---:|---:|---|---:|---|
| **2** | **`Precise Shot`** | `18 STA` | `19 / 24 / 31` | `6.0s` | `0.50s` / — | `15.0` | `1.85` | `DEX` / `PHYS` | `25.0` | `28m` projectile; **`+25%` bonus CRIT**; **`+20%` DMG vs `Trapped`/`Exposed`** (Boss-compatible!). |
| **3** | **`Rapid Volley`** | `22 STA` | `23 / 30 / 38` | `9.0s` | `0.30s` / — | `6.5` | `0.72` | `DEX` / `PHYS` | `5.0 × 5` | `14m` `35°` cone; **`5` arrows** (`4/5` mid ST, `5/5` close/AoE2); independent CRIT rolls (`P5-03`). |
| **4** | **`Hunter Trap`** | `18 STA` | `19 / 24 / 31` | `14.0s` | `0s` + `0.6s` arm / `4.0s` | `10.0` | `1.10` | `DEX` / `PHYS` | `20.0` | Max **`1` trap**; `1.8s` Root (`HARD_CC` DR; Boss → `-30%` Slow + Poise dmg) + `4.0s` **`Exposed` (`+15%` Crit DMG taken)**. |
| **5** | **`Shadow Step`** | `20 STA` | `21 / 27 / 35` | `12.0s` | `0s` / `2.0s` | `0` | `0.00` | `BUFF` | `0` | `0.25s` micro-GCD; `7.0m` LOS/collision-safe blink (`<=1.5` block vertical); **`0.0s` i-frames**; **`0.8s` post-Dodge lockout**; `+15%` Move Speed (`2.0s`); zero `+25%` burst buff. |
| **7** | **`Rain of Arrows`** *(Ult)* | `40 STA` | `42 / 54 / 69` | `50.0s` | `0.50s` / `3.5s` | `9.5` | `0.80` | `DEX` / `PHYS` | `6.0 × 7` | `22m` / `5.5m` AoE (`aoe_targets=3`); **`7` waves** over `3.5s` + `-25%` Slow (`P5-03`). |

### 4.4 Rotation, Counterplay, Economy & Progression
- **Rotation:** Pre-place `Hunter Trap` → `Precise Shot` (`+25%` CRIT + `+20%` vs `Trapped`/`Exposed`) → `Rapid Volley` (multi-hit `Exposed` + `Deadeye Rhythm` `+4 STA` / `-0.5s Shadow Step`) → weave Slot 1 (`0.90s`) while reserving `>= 25 STA` for `Dodge` → `Shadow Step` (`0s` i-frames, `0.8s` post-Dodge lock) to reset spacing; layer `Rain of Arrows` over trapped packs.
- **Weaknesses & Counterplay:** All skills + Dodge compete for `STA` (`T_OOS = 13.3–13.4s`); `0.6s` trap arm delay + `0.0s` i-frame `Shadow Step` prevent invulnerable melee kiting; `0.50s` `Precise Shot` aim slows movement.
- **Resource Economy & Progression:** Pure-flat `+6.0` `CRIT` reaches `16.9%` Naked / `44.3%` Track B Lv 50 (`<< 100%`). Leads ST DPS (`99.2–103.7%`, `116–121s` Boss TTK) while staying `<= 83.5%` Late `B5Ult` even on `Beastfolk` `5/5` point-blank (`PASS G2`).

---

## 5. Class 4: WARDEN (`warden`)

### 5.1 Core Soulslike Identity & Slot 1 Basic Attack
- **Blueprint Archetype (`CONFIRMED`):** Hỗ trợ / Hồi phục (`WIS, VIT, RES`, `Material.TOTEM_OF_UNDYING`).
- **Tactical Identity:** The **Frontline Bastion Shepherd**. Stands in close melee range alongside Vanguards to tap `MP` via `Radiant Strike`, cleanses debilitating DoTs/CC with `Purifying Wave`, times `Sacred Shield` for `Shield Rebuke` refunds, and anchors party survival or solo clears via `Guardian Bond` & `Divine Sanctuary`.
- **Secondary Stats (`PROPOSED`):** `DEF` > `AGI` > `STR`/`CRIT`.
- **Slot 1 (`Radiant Strike`, `P5-01`/`#32`):** Left-Click `3.5m` melee radiant strike, `0.95s` base interval (`0.60s` AGI floor), **`M = 0.75`**, `S = WIS`, **`HOLY / MAGICAL`** (cleanly mitigated by `RES`), `5.0` base Poise dmg, `0` cost, restores **`+3 MP` on hit (`1.5s` ICD)**.

### 5.2 Class Passive (`PROPOSED`): **Beacon of Grace** (Trimmed)
- **`Shield Rebuke`:** Whenever `Sacred Shield` absorbs enemy damage to break or expires after absorbing `>= 1` hit, Warden restores **`+4.0 MP`** (`3.0s` ICD). Prevents pre-combat idle shield farming and keeps sustained healing strictly net-negative (`SelfSustainRatio = 0.394x–0.502x` Track A / `<= 0.613x` Track B).

### 5.3 Revised Skill Kit (`CONFIRMED` Names, V2 Synchronized Specs + M2.2 Solo Fallbacks)

| Slot | Skill Name (`CONFIRMED`) | Base Cost | Scaled (Lv 5 / 25 / 50) | CD | Cast / Dur | `B` | `M` | `S` / Elem | Party Behavior (M6+) & **M2.2 Solo / Pre-M6 Fallback** |
|---|---|---|---|---:|---|---:|---:|---|---|
| **2** | **`Healing Light`** | `18 MP` | `20 / 35 / 54` | **`7.5s`** | `0.40s` / — | `18.0` | `1.40` | `WIS` / `HOLY` | `B_heal(L)` `0.030/lv`. **M6:** Heals lowest-HP% ally (`16m`) + `25%` self. **Solo:** `100%` self heal. |
| **3** | **`Sacred Shield`** | `22 MP` | `25 / 42 / 63` | `10.0s` | `0s` / `5.0s` | `22.0` | `1.30` | `WIS` / `HOLY` | `B_heal(L)` `0.030/lv`; unified **`45% MaxHP`** cap; `Shield Rebuke +4 MP`. **M6:** Ally (`16m`) + `50%` self. **Solo:** `100%` self shield. |
| **4** | **`Purifying Wave`** | `22 MP` | `25 / 42 / 63` | **`12.0s`** | `0s` / `1.5s` | `16.0` | `1.45` | `WIS` / `HOLY` | `6m` PBAoE (`aoe_targets=3`, `25` base Poise): **Holy AoE (`B=16, M=1.45`, `0.050/lv`)** + Cleanses `2` `cleanseable: true` debuffs (`1.5s` immunity) + minor heal (`B=8, M=0.60`, `0.030/lv`, `<=5` targets). **Solo:** Self-cleanse + self-heal + AoE waveclear (`#32`). |
| **5** | **`Guardian Bond`** | `24 MP` | `27 / 45 / 68` | `20.0s` | `0s` / `8.0s` | `0` | `0.00` | `WIS` / `HOLY` | **M6:** `16m` tether (`max 1` bond/target; reject mutual cycles; break `>14m` or `<20% HP`): `25%` **pre-mitigation raw split** (`DamageFlag.REDIRECTED_BOND` 1-hop) + `+15% DEF/RES`. **Solo:** Self-Aegis Vow: `+20% DEF/RES`, `+20%` Poise-DR, **`1.5% MaxHP/s`** regen (`P5-05`). |
| **7** | **`Divine Sanctuary`** *(Ult)* | `50 MP` | `56 / 90 / 133` | `60.0s` | `0.50s` / `6.0s` | `12.0` | `0.85` | `WIS` / `HOLY` | `10m`/`6.5m` Zone (`6` pulses, `aoe_targets=3`, non-stacking aura): **Allies (`<=5`):** `6 × (B=10, M=0.70, 0.030/lv)` Heal + **`-20%` DR** (`<=75%` cap). **Enemies:** `6 × (B=12, M=0.85, 0.050/lv)` Holy DoT + `-20%` Slow. |

### 5.4 Rotation, Counterplay, Economy & Progression
- **Rotation:** Cast `Sacred Shield` before melee engage → weave Slot 1 `Radiant Strike` (`0.95s`, `+3 MP / 1.5s ICD`) + `Purifying Wave` (`12s` CD) for damage/cleanse → time `Healing Light` (`7.5s` CD) after real HP loss → anchor heavy boss phases with `Guardian Bond` + `Divine Sanctuary`.
- **Weaknesses & Counterplay:** Lowest single-target/burst DPS (`60.4–60.7%`); zero mobility skills; stationary `Divine Sanctuary` loses value if knocked out (`Shield Bash` / `Frost Nova`); nonstop healing spam exhausts `MP` in `20.9–21.4s` (`PASS G3`), forcing melee `Radiant Strike` weaving or `> 2.5s` cast pauses.
- **Solo & Party Viability:** `#32` offensive guardrail locks Warden Solo ST DPS cleanly at `60.4–60.7%` (`Boss TTK = 197.8–198.9s <= 210s` across Lv 5, Lv 25, Lv 50) while `P5-05` bounds `SelfSustainRatio` at `0.394x–0.502x` Track A (`<= 0.613x` Track B).

---

## 6. Final `PENDING_OWNER` Summary (Class Scope)
1. **Approve `config/classes.yml` (`DEC-03`):** Exact flat/percent table in §1.1 (no double-dip; Ranger `crit: +6.0` flat only).
2. **Approve M2.2 Runtime Class Passives:** Confirm keeping the 4 trimmed zero-DB runtime passives (`Resolve`, `Arcane Resonance`, capped `Deadeye Rhythm`, `Shield Rebuke`) in M2.2.
3. **Optional Owner Polish (`OPT-01` / `OPT-02`):** Raising `base-resources.hp` (`100 -> 150`) if Early Lv 5 `B5Ult` cushion is desired, and trimming `Dragon Roar` (`B=11, M=1.05`) if `<=7%` Early Arcanist `RPI` (`24/24`) is preferred.
4. **M6 Party / PvP Forward Hooks:** Confirm Warden's M2.2 Solo Fallbacks and PvE-default targeting (`PENDING_OWNER` PvP boundary).
