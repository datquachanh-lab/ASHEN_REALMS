# PHASE 1 – INDEPENDENT CLASS DESIGN PROPOSAL
**Document ID:** `02_class_design_proposal.md`  
**Author:** Agent 02 – Class Designer  
**Project:** ASHEN REALMS: THE ETERNAL TOWER (Milestone 2.2 – Combat & Skill Foundation)  
**Status:** `PHASE 1 DRAFT — PROPOSED / PENDING_OWNER` (Isolated from other Phase 1 proposals)

---

## 0. Baseline Grounding, Epistemic Labels & Guardrails

### 0.1 Epistemic & Classification Legend
- **`CONFIRMED`:** Directly verified in frozen M2.1 source code, YAML configs, `MASTER_BLUEPRINT.md`, or `PROJECT_BASELINE_AUDIT.md`.
- **`PROPOSED`:** New M2.2 design mechanics, numbers, or YAML entries proposed by Class Designer for Phase 2–4 council reconciliation.
- **`PENDING_OWNER`:** Decisions requiring explicit Project Owner sign-off before implementation.
- **`Calculated`:** Exact arithmetic derived deterministically from M2.1 Java formulas (`CharacterStats.calculate`).
- **`Estimated` / `Unverified Hypothesis`:** Projected gameplay behavior, TTK/EHP feel, and progression curves without live server simulation.

### 0.2 Confirmed Baseline Constraints (Read-Only Sources)
1. **4 Playable Classes & Exact Names (`CONFIRMED` — `PlayerClass.java`, `MASTER_BLUEPRINT.md` II.5):**
   - `Vanguard` (`vanguard`) — Primary: `STR, VIT, DEF` — Icon: `Material.SHIELD` — Skills: `Shield Bash`, `Heavy Strike`, `Iron Wall`, `Counter Stance`, `Ultimate: Unbreakable`
   - `Arcanist` (`arcanist`) — Primary: `INT, WIS` — Icon: `Material.BLAZE_ROD` — Skills: `Arcane Bolt`, `Flame Burst`, `Frost Nova`, `Arcane Shield`, `Ultimate: Meteor Fall`
   - `Ranger` (`ranger`) — Primary: `DEX, AGI, CRIT` — Icon: `Material.BOW` — Skills: `Precise Shot`, `Rapid Volley`, `Hunter Trap`, `Shadow Step`, `Ultimate: Rain of Arrows`
   - `Warden` (`warden`) — Primary: `WIS, VIT, RES` — Icon: `Material.TOTEM_OF_UNDYING` — Skills: `Healing Light`, `Sacred Shield`, `Purifying Wave`, `Guardian Bond`, `Ultimate: Divine Sanctuary`
2. **Hotbar 1–7 Contract (`CONFIRMED` — `MASTER_BLUEPRINT.md` II.2):**
   - Slot 1: Main Weapon (Left-click basic attack)
   - Slots 2–5: Class Skills 1–4
   - Slot 6: Racial Skill (7 races)
   - Slot 7: Class Ultimate
3. **Stat & Resource Engine (`CONFIRMED` — `CharacterStats.java` L44–L160, `ClassModifierRegistry.java`):**
   - `Stat = clamp((base + sumFlat) * max(0.0, 1.0 + sumPercent))`
   - `MaxResource = clamp((baseRes + statScaling + sumFlat) * max(0.0, 1.0 + sumPercent))`
   - `StatType` bounds (`StatType.java`): 8 stats ∈ `[0.0, 1_000_000.0]`; **`CRIT` ∈ `[0.0, 100.0]`**.
   - `ResourceType` bounds (`ResourceType.java`): `HP` ∈ `[1.0, 10_000_000.0]`; `MP/STA/POISE` ∈ `[0.0, 10_000_000.0]`.
   - `classes.yml` currently has `stat-modifiers: {}` and `resource-modifiers: {}` (`PLACEHOLDER`), and `ClassModifierRegistry.java` already supports `flat` and `percent` maps for any `StatType` or `ResourceType`.
   - `stats.yml` currently has `PLACEHOLDER` base stats (`10.0`, `CRIT = 5.0`), base resources (`HP 100`, `MP 50`, `STA 100`, `POISE 50`), and `0.0` for all `scaling.*` (`per-level-stat-growth`, `vit-to-hp`, `wis-to-mp`, `agi-to-sta`, `def-to-poise`).
4. **Known Technical Risks Affecting Classes (`CONFIRMED` — `PROJECT_BASELINE_AUDIT.md` §3–4):**
   - `StatConfig.baseStatsForLevel` currently applies `per-level-stat-growth` uniformly to all 9 stats including `CRIT` — any class `CRIT` modifier must assume this bug is fixed in M2.2 so `CRIT` does not auto-cap at `100%`.
   - Soulslike Dodge (`Shift`/`F`) consumes `STA` and grants `0.4s` i-frames (`CONFIRMED`). All class mobility/defensive skills must avoid stacking i-frames or creating near-100% DR loops.
   - `PartyManager` belongs to **Milestone 6** (`MILESTONE_2_2_HANDOVER_NOTES.md` §6), so Warden's support kit requires explicit Solo/Pre-M6 fallbacks.

---

## 1. Cross-Class Design Matrix & Comparative Overview

### 1.1 Strategic Archetype & Resource Tension
Each class occupies a distinct quadrant of Soulslike combat pacing, resource competition, and Poise dependency:

| Class | Primary Stats (`CONFIRMED`) | Secondary Priority (`PROPOSED`) | Primary Skill Resource (`PROPOSED`) | Dodge / Poise Profile (`PROPOSED`) | Core Loop Anchor (`PROPOSED`) |
|---|---|---|---|---|---|
| **Vanguard** | `STR, VIT, DEF` | `AGI` (STA), `RES`, `CRIT` | `STA` (offense/parry) + `MP` (vows) | Medium-Low Dodge reliance; **Highest Poise** (trades hits & parries) | **Poise Trade → Parry/Bash → Stagger Punish** |
| **Arcanist** | `INT, WIS` | `RES`, `AGI`, `CRIT`, `VIT` | `MP` (all 5 skills) | High Dodge reliance (`STA` pure evade); **Lowest Poise** (cast interrupt risk) | **Elemental Setup → Detonate → Mana Weave** |
| **Ranger** | `DEX, AGI, CRIT` | `VIT`, `RES`, `STR` | `STA` (skills + Dodge shared) | **Highest Dodge/Mobility**, strict `STA` discipline; Low Poise | **Zone/Trap → Angle (`Shadow Step`) → Crit Execute** |
| **Warden** | `WIS, VIT, RES` | `DEF`, `AGI`, `STR` | `MP` (all 5 skills) | Moderate Dodge; **High Poise & EHP** (frontline anchor) | **Melee Mana Tap → Mitigate/Cleanse → Sustain Anchor** |

### 1.2 Proposed `config/classes.yml` Modifiers (`PROPOSED` / `PENDING_OWNER`)
The proposed values below fit directly into the existing `ClassModifierRegistry.java` parser (`stat-modifiers.flat/percent` and `resource-modifiers.flat/percent`) without breaking M2.1 compatibility:
- **`flat` modifiers** create immediate Lv 1–8 class identity right after finishing the Floor 1 tutorial (even when `stats.yml` scaling is modest).
- **`percent` modifiers** preserve class stat differentiation into Mid (Lv 24–30) and Late (Lv 46–50+) as gear, level growth, and Rune Infusion (`Ruby/Sapphire/Emerald/Topaz/Amethyst/Diamond`) scale upward.

```yaml
# PROPOSED M2.2 config/classes.yml values (PENDING_OWNER)
classes:
  vanguard:
    primary-stats: ["STR", "VIT", "DEF"]
    stat-modifiers:
      flat:
        str: 4.0
        vit: 6.0
        def: 6.0
      percent:
        str: 0.10
        vit: 0.15
        def: 0.20
    resource-modifiers:
      flat:
        hp: 30.0
        sta: 15.0
        poise: 25.0
      percent:
        hp: 0.15
        poise: 0.25

  arcanist:
    primary-stats: ["INT", "WIS"]
    stat-modifiers:
      flat:
        int: 6.0
        wis: 5.0
        res: 2.0
      percent:
        int: 0.20
        wis: 0.15
        res: 0.10
    resource-modifiers:
      flat:
        mp: 40.0
      percent:
        hp: -0.05
        mp: 0.25
        poise: -0.15

  ranger:
    primary-stats: ["DEX", "AGI", "CRIT"]
    stat-modifiers:
      flat:
        dex: 6.0
        agi: 5.0
        crit: 5.0
      percent:
        dex: 0.18
        agi: 0.15
        crit: 0.15
    resource-modifiers:
      flat:
        sta: 25.0
      percent:
        hp: -0.05
        sta: 0.15
        poise: -0.10

  warden:
    primary-stats: ["WIS", "VIT", "RES"]
    stat-modifiers:
      flat:
        wis: 5.0
        vit: 5.0
        res: 6.0
      percent:
        wis: 0.15
        vit: 0.12
        res: 0.20
    resource-modifiers:
      flat:
        hp: 20.0
        mp: 35.0
        poise: 15.0
      percent:
        hp: 0.10
        mp: 0.20
        poise: 0.10
```

#### Calculated Lv 1 Snapshot Under M2.1 Placeholder Baseline (`Calculated` from `CharacterStats.java` + `stats.yml` defaults; `scaling = 0.0`)
| Stat / Resource | Base (`stats.yml`) | Vanguard | Arcanist | Ranger | Warden |
|---|---|---|---|---|---|
| `STR` | `10.0` | **`15.40`** | `10.00` | `10.00` | `10.00` |
| `INT` | `10.0` | `10.00` | **`19.20`** | `10.00` | `10.00` |
| `VIT` | `10.0` | **`18.40`** | `10.00` | `10.00` | **`16.80`** |
| `AGI` | `10.0` | `10.00` | `10.00` | **`17.25`** | `10.00` |
| `DEX` | `10.0` | `10.00` | `10.00` | **`18.88`** | `10.00` |
| `WIS` | `10.0` | `10.00` | **`17.25`** | `10.00` | **`17.25`** |
| `DEF` | `10.0` | **`19.20`** | `10.00` | `10.00` | `10.00` |
| `CRIT` | `5.0` | `5.00` | `5.00` | **`11.50`** | `5.00` |
| `RES` | `10.0` | `10.00` | `13.20` | `10.00` | **`19.20`** |
| `Max HP` | `100.0` | **`149.50`** | `95.00` | `95.00` | **`132.00`** |
| `Max MP` | `50.0` | `50.00` | **`112.50`** | `50.00` | **`102.00`** |
| `Max STA` | `100.0` | `115.00` | `100.00` | **`143.75`** | `100.00` |
| `Max POISE` | `50.0` | **`93.75`** | `42.50` | `45.00` | `71.50` |

> **Design Verification (`Calculated`):** Every `HP` value remains safely above `ResourceType.HP` minimum (`1.0`) even when combined with High Elf `-2% HP` (`Arcanist + High Elf = 100 * 0.93 = 93.0 HP`). Ranger's Lv 1 `CRIT` is `11.50%` (clean headroom below `100.0%`).

---

## 2. Class 1: VANGUARD (`vanguard`)

### 2.1 Core Soulslike Tactical Identity & Fantasy
- **Archetype (`CONFIRMED`):** Tank / Đấu sĩ (*Frontline, durability, physical pressure, controlled aggression*).
- **Soulslike Fantasy:** The **Calculated Bulwark**. Vanguard is NOT a passive damage-sponge who holds right-click and ignores boss mechanics. Instead, Vanguard excels at **spacing, Poise trading, and timed parries**: stepping into boss telegraph ranges to interrupt with `Shield Bash`, catching lethal swings on `Counter Stance`, and cashing in the resulting Stagger window with a heavy windup `Heavy Strike`.
- **Slot 1 Basic Attack Identity (`PROPOSED`):** Heavy melee weapon swing (sword/axe/mace, `3.2m` reach, `0 STA`, `S = STR`, medium swing cadence, moderate Poise damage). Restores `+4 STA` on hit (`1.0s` internal CD) so Vanguard is rewarded for staying engaged in melee rather than backpedaling endlessly.

### 2.2 Secondary Stats & Race Synergy Guardrail
- **Primary Stats (`CONFIRMED`):** `STR, VIT, DEF`
- **Secondary Priority (`PROPOSED`):**
  1. `AGI` — Increases `STA` pool (`agi-to-sta`), funding both Dodge rolls and `Shield Bash` / `Heavy Strike` / `Counter Stance`.
  2. `RES` — Patches Vanguard's natural vulnerability to magic/elemental casters (`Arcanist`, `Drakari`, Floor 4/7 magic bosses).
  3. `CRIT` — Lowest priority; Vanguard relies on reliable base/multiplier hits and Stagger bonus multipliers rather than RNG crits.
- **Race Parity Check (`Calculated` / `PROPOSED`):**
  - *Dwarf* (`+5% DEF`) raises Lv 1 Vanguard DEF from `19.20` to `(10+6)*(1+0.20+0.05) = 20.00` (`+4.17%` relative), a helpful edge without invalidating *Human* (`+3% DEF/CRIT/RES`), *Drakari* (more aggression), or *Seraphim* (`+4% RES` anti-magic tank). No race is mandatory.

### 2.3 Class Passive (`PROPOSED`): **Unwavering Resolve** (*Kiếm Thế Bất Khuất*)
- **Trigger:** Taking mitigated damage during `Iron Wall`, landing a successful `Counter Stance`, or absorbing an enemy hit without suffering a Poise Break.
- **Effect:** Gains **1 stack of Resolve** (max `5` stacks, duration `8.0s`, `1.0s` ICD per stack).
  - Each stack grants **`+3%` Physical Damage** (up to `+15%`) and causes the next `Heavy Strike` to consume all stacks for **`+6%` bonus damage and `+8%` Poise damage per stack** (up to `+30%` DMG / `+40%` Poise DMG).
  - If Vanguard's Poise breaks (`POISE == 0`), all Resolve stacks immediately shatter.
- **Loop Purpose:** Forces Vanguard to convert defensive mitigation into active melee offense before stacks decay; prevents passive turtling.

### 2.4 Skill Kit Breakdown (`CONFIRMED` Names, `PROPOSED` Mechanics)
*(Exact numeric `B`, `M`, `CD`, and `Cost` values below are `PROPOSED` targets to be reconciled with Skill Designer & Combat Designer in Phase 2–4.)*

| Slot | Skill Name (`CONFIRMED`) | Cost (`PROPOSED`) | CD Target (`PROPOSED`) | Scaling `S` & Tag (`PROPOSED`) | Tactical Role & Synergy |
|---|---|---|---|---|---|
| **2** | **`Shield Bash`** | Low-Med `STA` (`~18`) | `7s` | `S = DEF` *(or `STR`)*, `Physical` | Short lunge (`3.5m` cone). Deals modest damage, **massive Poise damage**, and **Stuns/Staggers (`1.0s`)** (respecting CC Diminishing Returns). Cancels enemy windups and sets up `Heavy Strike`. |
| **3** | **`Heavy Strike`** | Med `STA` (`~25`) | `10s` | `S = STR`, `Physical` | `0.5s` windup cleave (`3.8m`) with **+25 Temporary Poise** during swing (hyper-armor). Deals high `M` damage, boosted **`+25%` vs Staggered/Stunned** targets + consumes `Resolve` stacks. |
| **4** | **`Iron Wall`** | Med `MP` (`~20`) | `16s` | Self / Party Aura (`4s`) | Braces for `4.0s`: **`-45%` Incoming Damage** *(subject to global DR cap)*, **`+50%` Poise Resistance**, `-30%` Move Speed. **Party (M6):** Grants nearby allies (`4.5m`) `-20%` damage taken (redirected/mitigated). **Solo fallback:** Emits minor `Physical` shockwave (`S = DEF`) on first hit absorbed. |
| **5** | **`Counter Stance`** | Med `STA` (`~20`) | `11s` | `S = STR`, `Physical` | Enters parry guard for **`1.2s`** (slowed movement). If hit by melee or projectile during window: negates **`70%`** of that hit's damage, immediately strikes back in `4m` cone for high `M` + **`1.0s` Stagger**, and refunds `10 STA`. **Whiff penalty:** If not hit within `1.2s`, `0.4s` end-lag recovery. |
| **7** | **`Ultimate: Unbreakable`** | High `MP` (`~35`) + `STA` (`~15`) | `55s` | Buff / Warcry (`6s`) | Restores `35% Max Poise` instantly, grants **Stagger Immunity (Super Armor)** for `6.0s`, **`-40%` Incoming Damage** *(capped globally at `<= 75%` total DR)*, `+20%` `STR`, and pulses PvE threat (`6m` radius) to pull mob aggro off squishy allies. |

### 2.5 Optimal Combat Rotation & Decision Loop (`PROPOSED`)
1. **Opener / Engage:** Gap-close (sprint / Dodge) → **`Shield Bash` (Slot 2)** to crack enemy Poise / interrupt opener → immediately weave **`Heavy Strike` (Slot 3)** during the stun window.
2. **Neutral / Poise-Trading:** Alternate **Slot 1 Basic Attacks** (recovering `STA`) while reading enemy animations. Save `Counter Stance` (Slot 5) for telegraphed heavy swings instead of panic-dodging every light hit.
3. **Burst / Punish Window:** Stack `3–5 Resolve` via **`Counter Stance`** or **`Iron Wall` (Slot 4)** → activate **Racial Skill (Slot 6)** (e.g., `Human Resolve` / `Mountain Stance`) → **`Shield Bash` → empowered `Heavy Strike`**.
4. **Defensive / Phase Transition:** Against multi-hit boss phases or unavoidable AoEs, pop **`Iron Wall` (Slot 4)** or **`Ultimate: Unbreakable` (Slot 7)** to anchor position while keeping `STA` available to dodge ground hazards.

### 2.6 Strengths, Weaknesses & PvE/PvP Counterplay
- **Strengths:** Highest `EHP` and `POISE`; interrupts dangerous enemy casts via `Shield Bash`; punishes predictable attackers via `Counter Stance`; unmatched frontline anchor in Boss/Party fights.
- **Weaknesses:** Low mobility (`Iron Wall` slows, no blink/dash skill); relies on `STA` for both offense and Dodge; vulnerable to magic damage if `RES` is neglected; slowest ranged pressure (zero long-range poke).
- **PvE / PvP Counterplay (Against Vanguard):**
  - *Kiting & Vertical/Ranged Spacing:* `Arcanist` (`Frost Nova`) and `Ranger` (`Hunter Trap` / `Shadow Step`) out-range Vanguard's `3.5m–4.0m` skills.
  - *Baiting `Counter Stance`:* Feinting or waiting out the `1.2s` guard exposes Vanguard to `0.4s` end-lag punish; DoTs (`Flame Burst` Burn, `Hunter Trap` Bleed) and ground AoEs bypass direct melee parry triggers.
  - *Anti-Invulnerability Guardrail:* Global DR hard cap (`<= 75%` total mitigation, `PROPOSED`) ensures `Iron Wall + Unbreakable + Dwarf Mountain Stance` never grants 100% immunity.

### 2.7 Resource Economy & Progression Curve (`Estimated`)
- **STA vs MP Balance:** Offense (`Shield Bash`, `Heavy Strike`, `Counter Stance`) and `Dodge` share `STA` (`115` base Lv 1), while `Iron Wall` and `Unbreakable` tap `MP` (`50` base Lv 1). Thus Vanguard cannot spam offensive skills AND dodge-roll nonstop, yet isn't completely stripped of guard tools when low on `STA`.
- **Early (Lv 1–8, Floor 1 – Valthera):** Immediately durable (`149.5` base HP, `93.75` Poise). Easily clears melee mobs solo using `Shield Bash → Heavy Strike` without taking lethal chip damage.
- **Mid (Lv 24–30, Floor 4 – Drak'Thar):** Fire-heavy mobs/Crimson Dragon Lord test Vanguard's low base `RES`; player must slot `Diamond` Runes or build secondary `RES` and respect Dragon breath telegraphs with Dodge/Iron Wall.
- **Late (Lv 46–50+, Floor 7 & Endgame Aetherion):** Transitions into essential main tank in 3–5 player scaled Boss encounters (`N >= 3` adds & AoE), while still maintaining viable solo clear speed via `Resolve`-empowered `Heavy Strike` chains.

---

## 3. Class 2: ARCANIST (`arcanist`)

### 3.1 Core Soulslike Tactical Identity & Fantasy
- **Archetype (`CONFIRMED`):** DPS phép / Khống chế (*Magic damage, spell combinations, resource management, area control*).
- **Soulslike Fantasy:** The **Volatile Spell-Weaver**. Arcanist is a fragile glass cannon who commands the battlefield through **elemental setup-and-detonate chains** and disciplined `MP` cycling. Getting cornered with empty `MP` or broken `POISE` is lethal; mastering `Frost Nova` peel, `Arcane Shield` cast-protection, and `Arcane Bolt` mana-weaving turns Arcanist into an unrivaled AoE and burst threat.
- **Slot 1 Basic Attack Identity (`PROPOSED`):** Quick Arcane Spark / Staff Bolt (`10m` range, `0 MP`, `S = INT`, low `B` and `M`). Restores **`+4 MP` on hit** (`1.0s` ICD) so Arcanist is never soft-locked at `0 MP` and has an active incentive to weave basic attacks between spell cooldowns.

### 3.2 Secondary Stats & Race Synergy Guardrail
- **Primary Stats (`CONFIRMED`):** `INT, WIS`
- **Secondary Priority (`PROPOSED`):**
  1. `RES` — Critical in caster duels and magical boss encounters (e.g., Floor 6–7).
  2. `AGI` — Expands `STA` pool strictly for defensive `Dodge` rolls away from divers.
  3. `CRIT` — Amplifies `Flame Burst` and `Meteor Fall` burst windows.
  4. `VIT` — Insurance against being one-shot through `Arcane Shield`.
- **Race Parity Check (`Calculated` / `PROPOSED`):**
  - *High Elf* (`+5% MP, -2% HP`) + *Elven Focus* (`-15%` next skill CD) fits naturally, boosting Lv 1 MP from `112.5` to `117.0` (`+4.0%` relative) while reducing HP to `93.0` (`-2.1%` relative).
  - *Drakari* (`+4% Fire DMG, -3% Frost RES`) competes directly via `Flame Burst` + `Meteor Fall` synergy, *Human* offers balanced `RES/CRIT`, and *Seraphim* offers anti-mage `RES`. No race is mandatory.

### 3.3 Class Passive (`PROPOSED`): **Arcane Resonance** (*Cộng Hưởng Nguyên Tố*)
- **Elemental Interaction Loop:**
  1. **Thermal Shatter:** Casting `Flame Burst` on a target afflicted with **Chill** (from `Frost Nova`) detonates the frost, dealing **`+20%` bonus Fire/Arcane damage** and consuming Chill (prevents infinite slow + double-dip).
  2. **Siphoning Spark:** Hitting an **Ignited** target (suffering `Flame Burst` Burn) with `Arcane Bolt` restores **`8 MP`** (once per Burn application).
- **Loop Purpose:** Discourages mindless single-button `Flame Burst` or `Arcane Bolt` spam by rewarding alternating `Frost → Fire → Arcane` sequences.

### 3.4 Skill Kit Breakdown (`CONFIRMED` Names, `PROPOSED` Mechanics)

| Slot | Skill Name (`CONFIRMED`) | Cost (`PROPOSED`) | CD Target (`PROPOSED`) | Scaling `S` & Tag (`PROPOSED`) | Tactical Role & Synergy |
|---|---|---|---|---|---|
| **2** | **`Arcane Bolt`** | Low `MP` (`~10`) | `2.5s` | `S = INT`, `Arcane` | Fast linear projectile (`20m`). Applies **Arcane Mark** (`+8%` spell damage taken for `4.0s`). Triggers `Siphoning Spark` (`+8 MP`) on Burning targets. |
| **3** | **`Flame Burst`** | Med `MP` (`~24`) | `9s` | `S = INT`, `Fire` | `0.4s` cast, ground detonation (`14m` range, `3.5m` radius). High AoE burst + **Burn DoT (3.0s)**. Triggers **Thermal Shatter (`+20%` DMG)** on Chilled targets. |
| **4** | **`Frost Nova`** | Med `MP` (`~22`) | `13s` | `S = INT`, `Frost` | Instant self-centered `4.5m` AoE ring. Moderate damage, **Chill (`-40%` Move Speed, `3.0s`)**, and `1.5m` radial pushback. Emergency anti-dive peel & `Thermal Shatter` primer. |
| **5** | **`Arcane Shield`** | Med `MP` (`~25`) | `16s` | `S = WIS` / `INT`, `Arcane` | `5.0s` personal absorb barrier (`~22% Max HP` equivalent) + **`+30 Temporary Poise`** while active so incoming chip hits do not interrupt `Flame Burst` or `Meteor Fall` casts. |
| **7** | **`Ultimate: Meteor Fall`** | High `MP` (`~55`) | `60s` | `S = INT`, `Fire + Arcane` | `1.0s` channel + `0.8s` sky-fall telegraph at target area (`20m` range, `5.5m` radius). Massive impact burst + high Poise damage (`1.2s` Knockdown/Stagger) + `3.0s` Scorched Ground DoT. |

### 3.5 Optimal Combat Rotation & Decision Loop (`PROPOSED`)
1. **Opener (Mid-Range Setup):** Cast **`Arcane Bolt` (Slot 2)** from `16–20m` to apply `Arcane Mark` (`+8%` spell intake) before enemies close distance.
2. **Dive / Peel Response:** When melee mobs/players rush in, pop **`Arcane Shield` (Slot 5)** → **`Frost Nova` (Slot 4)** to push back and **Chill** → immediately follow with **`Flame Burst` (Slot 3)** for **Thermal Shatter** + Burn.
3. **Sustain / Mana Recovery Loop:** Fire **`Arcane Bolt` (Slot 2)** into Burning targets (`+8 MP`) and weave **Slot 1 Basic Attacks** (`+4 MP`) while kiting with `STA` Dodges until cooldowns cycle.
4. **Burst / Ultimate Window:** Lock enemies in place (`Frost Nova` Chill or ally `Shield Bash`/`Hunter Trap`) → pop `Elven Focus` / `Human Resolve` (Slot 6) → **`Arcane Shield` (Slot 5)** (prevents Poise interrupt) → **`Ultimate: Meteor Fall` (Slot 7)** → **`Flame Burst`**.

### 3.6 Strengths, Weaknesses & PvE/PvP Counterplay
- **Strengths:** Highest AoE & elemental burst potential; strong zone control (`Frost Nova` + `Meteor Fall`); flexible range (`0–20m`); built-in `Siphoning Spark` sustain for prolonged boss fights.
- **Weaknesses:** Lowest `HP` (`95` base) and lowest `POISE` (`42.5` base); **zero gap-closing/escape skill** (must spend `STA` Dodge); `Flame Burst` and `Meteor Fall` have cast/telegraph windows vulnerable to interrupts.
- **PvE / PvP Counterplay (Against Arcanist):**
  - *Poise Break & Interrupt:* Bait or break `Arcane Shield` (`Rapid Volley` / `Heavy Strike`), then hit Arcanist during `Flame Burst` (`0.4s`) or `Meteor Fall` (`1.0s`) windup to shatter their `42.5` Poise and cancel the spell.
  - *Dodge the Telegraph:* `Meteor Fall` has a `0.8s` ground telegraph (`0.4s` Dodge i-frames easily clear the impact if timed).
  - *Drain MP / Pressure:* Forcing Arcanist to recast `Arcane Shield` and `Frost Nova` defensively starves their offensive `MP` pool.

### 3.7 Resource Economy & Progression Curve (`Estimated`)
- **MP vs STA Balance:** Pure separation—skills spend `MP` (`112.5` base Lv 1), Dodge spends `STA` (`100` base). `WIS` directly grows Max MP and passive MP regen, while `Siphoning Spark` + Slot 1 prevent unrecoverable OOM stalls.
- **Early (Lv 1–8, Floor 1):** Fast pack clearing with `Frost Nova → Flame Burst`, but reckless pulls punish low `95 HP` quickly (`-5% HP` teaches Soulslike spacing early).
- **Mid (Lv 24–30, Floor 4):** Fire-resistant mobs on Floor 4 (Drak'Thar) encourage Arcanist to lean on `Arcane Bolt` (`Arcane`), `Frost Nova` (`Frost`), and `Arcane Mark` rather than relying solely on `Flame Burst`.
- **Late (Lv 46–50+, Floor 7 & Endgame Aetherion):** Premier AoE clearer for Boss `N >= 3` summoned Adds and `Phase` burst windows when protected by Vanguard/Warden.

---

## 4. Class 3: RANGER (`ranger`)

### 4.1 Core Soulslike Tactical Identity & Fantasy
- **Archetype (`CONFIRMED`):** DPS tầm xa / Cơ động (*Ranged DPS, high mobility, single-target execution*).
- **Soulslike Fantasy:** The **Deadeye Skirmisher**. Ranger wins through **precision aim, trap control, and relentless stamina management**. Unlike Arcanist's area magic, Ranger outputs lethal single-target physical DPS (`DEX + CRIT`) while weaving around danger via `Shadow Step` and `Dodge`. Because **every skill AND Dodge pulls from `STA`**, over-committing DPS leaves Ranger unable to dodge a lethal boss sweep.
- **Slot 1 Basic Attack Identity (`PROPOSED`):** Rapid Bow Shot (`22m` range, `0 STA`, `S = DEX`, fast projectile). Serves as Ranger's zero-cost bread-and-butter DPS while `STA` recovers between skill bursts.

### 4.2 Secondary Stats & Race Synergy Guardrail
- **Primary Stats (`CONFIRMED`):** `DEX, AGI, CRIT`
- **Secondary Priority (`PROPOSED`):**
  1. `VIT` — Needed buffer against unavoidable AoE damage (`95` base HP).
  2. `RES` — Survives ranged mage trades (`Arcane Bolt` / boss magic).
  3. `STR` — Negligible (unless Ranger chooses a melee off-weapon, not core).
- **Race Parity Check (`Calculated` / `PROPOSED`):**
  - *Beastfolk* (`+4% Move Speed, -2% DEF`, `Predator Instinct +12% CRIT`) gives crisp kiting, while *Umbrakin* (`+4% Dodge, Veil of Shadow`), *Human* (`+3% CRIT/DEF/RES`), and *High Elf* (`-15% CD` on `Precise Shot` / `Shadow Step`) all offer competitive builds.
  - **Anti-Cap Guardrail:** Ranger's `classes.yml` CRIT (`+5 flat`, `+15%`) yields `11.5%` at Lv 1; assuming `StatConfig.baseStatsForLevel` is fixed to exclude `CRIT` from flat level growth, late-game Ranger with `Amethyst` Runes/gear lands smoothly in the `45%–65%` CRIT range without saturating `100%`.

### 4.3 Class Passive (`PROPOSED`): **Deadeye Rhythm** (*Nhịp Bắn Chí Mạng*)
- **Trigger:** Landing a **Critical Hit** with any bow skill/shot, OR striking an enemy afflicted by `Hunter Trap`.
- **Effect (`1.5s` ICD):**
  1. Restores **`6 STA`** and reduces the remaining cooldown of `Shadow Step` by **`1.0s`**.
  2. Grants 1 stack of **Momentum** (max `3` stacks, `6.0s` duration): **`+3%` Critical Damage** per stack (up to `+9%` Crit DMG).
- **Loop Purpose:** Rewards high `CRIT` investment and trap setup with smoother `STA` flow and repositioning uptime—without creating infinite `Shadow Step` spam (bounded by `1.5s` ICD + `Shadow Step` base CD).

### 4.4 Skill Kit Breakdown (`CONFIRMED` Names, `PROPOSED` Mechanics)

| Slot | Skill Name (`CONFIRMED`) | Cost (`PROPOSED`) | CD Target (`PROPOSED`) | Scaling `S` & Tag (`PROPOSED`) | Tactical Role & Synergy |
|---|---|---|---|---|---|
| **2** | **`Precise Shot`** | Med `STA` (`~20`) | `7s` | `S = DEX`, `Physical` | `0.5s` focused aim (slowed move speed), high-speed piercing arrow (`26m`). High `M`, **`+20%` bonus Crit Chance** (guaranteed Crit if target is **Rooted** by `Hunter Trap`). |
| **3** | **`Rapid Volley`** | Med `STA` (`~24`) | `10s` | `S = DEX`, `Physical` | Fires `5` arrows rapidly over `0.8s` in a narrow `20°` spread (`16m`). Strong sustained damage & shield-breaking (`Arcane Shield`/`Sacred Shield`); each hit rolls Crit independently. |
| **4** | **`Hunter Trap`** | Low-Med `STA` (`~16`) | `13s` | `S = DEX`, `Physical` | Tosses/places trap (`6m` toss, `1.8m` trigger radius, `0.5s` arming delay, `15s` lifetime, max `2` active). Triggers **Bleed DoT (`3.0s`)** + **Root (`2.0s` PvE / `1.2s` PvP)** *(Bosses immune to Root receive `-45%` Slow + Poise damage)*. |
| **5** | **`Shadow Step`** | Med `STA` (`~20`) | `13s` | Mobility / Evasion | Instant `6.5m` directional dash/blink with **`0.25s` evasion frames** and `+15%` Move Speed for `2.0s`. **Anti-exploit:** `0.5s` shared lockout with Soulslike `Dodge` (cannot chain back-to-back i-frames). |
| **7** | **`Ultimate: Rain of Arrows`** | High `STA` (`~40`) | `50s` | `S = DEX`, `Physical` | `0.6s` volley launch into `5.0m` zone (`22m` range). Rains `6` waves over `3.0s`, dealing AoE `Physical` damage + **`-30%` Move Speed**. Punishes enemies locked in `Hunter Trap` or Vanguard/Arcanist CC. |

### 4.5 Optimal Combat Rotation & Decision Loop (`PROPOSED`)
1. **Opener (Long-Range Setup):** Pre-place **`Hunter Trap` (Slot 4)** along the enemy's approach lane → open from `22–26m` with **`Precise Shot` (Slot 2)** into Slot 1 shots.
2. **Skirmish / Trap Punish:** As enemy steps into **`Hunter Trap`** (Root + Bleed), fire guaranteed-crit **`Precise Shot` (Slot 2)** → immediately chain **`Rapid Volley` (Slot 3)** to maximize `Deadeye Rhythm` STA refund & Momentum stacks.
3. **Kite / Reposition:** When gap-closed, trigger **`Shadow Step` (Slot 5)** backward through/over a fresh `Hunter Trap` (`+15%` speed) → resume Slot 1 arrows while `STA` regenerates.
4. **Burst / Ultimate Window:** Trap enemy or wait for Vanguard/Arcanist CC → **`Ultimate: Rain of Arrows` (Slot 7)** over the zone → `Predator Instinct` / `Human Resolve` (Slot 6) → **`Precise Shot` + `Rapid Volley`**.

### 4.6 Strengths, Weaknesses & PvE/PvP Counterplay
- **Strengths:** Best single-target sustained & critical burst DPS; superior mobility (`143.75` base `STA` + `Shadow Step`); strong anti-melee kiting via `Hunter Trap`; shields melt under `Rapid Volley` multi-hits.
- **Weaknesses:** **Single-resource bottleneck** (`STA` fuels both skills and Dodge); low `HP` (`95`) and `POISE` (`45`); weak against high-`DEF` Vanguard shields unless hitting weak windows; `0.5s` `Precise Shot` windup slows movement.
- **PvE / PvP Counterplay (Against Ranger):**
  - *Exhaust `STA` Pool:* Relentless gap-closing forces Ranger to spend `STA` on `Shadow Step` and `Dodge`, starving `Rapid Volley` and `Precise Shot` DPS.
  - *Trap Avoidance & Cleanses:* `0.5s` arming delay prevents instant melee trap cheesing; `Purifying Wave` cleanses `Hunter Trap` Bleed/Root; ranged projectiles (`Arcane Bolt`) force Ranger to dodge rather than stand aiming `Precise Shot`.
  - *Anti-Untargetable Guardrail:* `Shadow Step` has no stealth and enforces a `0.5s` i-frame lockout with `Dodge`, preventing permanent invulnerable kiting (even paired with `Umbrakin`).

### 4.7 Resource Economy & Progression Curve (`Estimated`)
- **STA vs MP Balance:** Pure `STA` class (`143.75` base Lv 1 + `agi-to-sta`). `MP` (`50` base) remains unused by class skills (can still fuel MP-based Racial Skills if any, or remain light). Managing `STA` above `40` at all times so `Dodge` + `Shadow Step` remain emergency-ready is the hallmark of a skilled Ranger.
- **Early (Lv 1–8, Floor 1):** Safe ranged farming; kills Floor 1 mobs before they cross `Hunter Trap`.
- **Mid (Lv 24–30, Floor 4):** High mobility shines in dodging wide Dragon AoEs, though multi-target add waves require smart `Rapid Volley` positioning.
- **Late (Lv 46–50+, Floor 7 & Endgame Aetherion):** Premier single-target Boss killer (`Topaz`/`Amethyst` Runes), using `Rain of Arrows` to clear clustered adds and `Precise Shot` to punish exposed boss phases.

---

## 5. Class 4: WARDEN (`warden`)

### 5.1 Core Soulslike Tactical Identity & Fantasy
- **Archetype (`CONFIRMED`):** Hỗ trợ / Hồi phục (*Healing, shielding, ally protection, battlefield support*).
- **Soulslike Fantasy:** The **Bastion Shepherd** (Battle-Cleric / Templar Anchor). Warden is designed specifically so **it is NEVER an AFK backline healbot and NEVER helpless when playing Solo**. Warden brings sturdy `VIT + RES` frontline survivability, fights at close-to-mid range to siphon `MP` via melee/radiant strikes, shuts down debuffs with `Purifying Wave`, absorbs lethal spikes via `Sacred Shield` / `Guardian Bond`, and anchors critical boss phases with `Divine Sanctuary`.
- **Slot 1 Basic Attack Identity (`PROPOSED`):** Radiant Mace / Staff Strike (`3.5m` reach, `0 MP`, `S = WIS` at modest `M ~0.70`, `Holy/Physical` tag). Restores **`+4 MP` on hit** (`1.0s` ICD), compelling Warden to weave into close range alongside the Vanguard rather than hiding at maximum render distance. *(Flagged for Phase 2 Combat Designer alignment on `WIS`-scaling basic attack vs `STR`.)*

### 5.2 Secondary Stats & Race Synergy Guardrail
- **Primary Stats (`CONFIRMED`):** `WIS, VIT, RES`
- **Secondary Priority (`PROPOSED`):**
  1. `DEF` — Balances `RES` (`19.2` base) against heavy physical bosses so Warden can stand near the frontline.
  2. `AGI` — Extra `STA` for dodging mechanics while casting/anchoring.
  3. `CRIT` / `STR` — Low priority (`Healing Light` / `Sacred Shield` scale reliably with `WIS`, not RNG).
- **Race Parity Check (`Calculated` / `PROPOSED`):**
  - *Seraphim* (`+4% RES`, `Celestial Blessing` party shield) aligns thematically (`RES` rises from `19.20` to `19.84`, `+3.3%` relative), while *Dwarf* (`+5% DEF`) creates a rugged physical/magic hybrid tank-healer, *High Elf* (`+5% MP`, `-15% CD`) boosts cast cadence, and *Umbrakin* (`-3% Healing Received`) creates an interesting risk-reward tradeoff. No race is mandatory.

### 5.3 Class Passive (`PROPOSED`): **Beacon of Grace** (*Ánh Sáng Hộ Mệnh*)
- **Trigger:** Applying `Healing Light`, `Sacred Shield`, or `Purifying Wave` to self or an ally in combat.
- **Effect:**
  1. Grants **Grace** (max `3` stacks, `8.0s` duration): **`+4%` Healing & Shield Effectiveness** per stack (up to `+12%`).
  2. **Shield Rebuke:** Whenever a `Sacred Shield` placed by Warden absorbs damage equal to its full value (or expires after absorbing at least 1 hit), Warden restores **`6 MP`** (`3.0s` ICD).
- **Loop Purpose:** Rewards proactive timing of shields right before boss hits rather than pre-shielding idle players out of combat.

### 5.4 Skill Kit Breakdown (`CONFIRMED` Names, `PROPOSED` Mechanics) — **With Solo / Pre-M6 Fallbacks**

| Slot | Skill Name (`CONFIRMED`) | Cost (`PROPOSED`) | CD Target (`PROPOSED`) | Scaling `S` & Tag (`PROPOSED`) | Party Behavior (M6+) & **Solo / Pre-M6 Fallback (`M2.2`)** |
|---|---|---|---|---|---|
| **2** | **`Healing Light`** | Med `MP` (`~22`) | `8s` | `S = WIS`, `Holy` | `0.4s` cast. **Party:** Heals aimed ally or lowest-HP% ally within `12m` (+ small splash `35%` heal to self). **Solo/Pre-M6 Fallback:** Heals self for `100%` value. |
| **3** | **`Sacred Shield`** | Med `MP` (`~24`) | `11s` | `S = WIS` (+ `VIT` floor), `Holy` | Instant barrier (`5.0s`, `~20% Max HP` equivalent) + `+20% RES` while active. **Party:** Applies to target ally (`12m`) + `50%` shield to self. **Solo/Pre-M6 Fallback:** Full shield on self + emits one `Holy` counter-pulse (`S = WIS`) when struck in melee. **Cap:** Non-stacking; total active shield capped at `<= 40% Max HP`. |
| **4** | **`Purifying Wave`** | Med `MP` (`~20`) | `13s` | `S = WIS`, `Holy` | Instant `5.0m` radial pulse. Cleanses up to `2` debuffs (Burn/Bleed/Slow/Chill) from self & allies in radius, pushes enemies back `1.5m`, and deals moderate **`Holy` AoE damage**. **Solo/Pre-M6 Fallback:** Self-cleanse + AoE Holy damage + minor self-heal (`~30%` of `Healing Light`) if any debuff is cleansed or >=2 enemies hit. Essential solo waveclear tool! |
| **5** | **`Guardian Bond`** | Med `MP` (`~25`) | `17s` | Buff / Tether (`6s`) | **Party (M6):** Tethers ally (`12m`) for `6.0s`: redirects **`25%`** of ally's incoming damage to Warden (mitigated by Warden's `DEF/RES`; auto-breaks if Warden `< 20% HP`) and grants both `+15% DEF/RES`. **Solo/Pre-M6 Fallback:** Self-Aegis Vow for `6.0s`: grants **`+20% DEF/RES`**, `+15% Poise`, and `2% Max HP/s` regeneration. Never a dead button! |
| **7** | **`Ultimate: Divine Sanctuary`** | High `MP` (`~55`) | `60s` | `S = WIS`, `Holy` (`5.5m` Zone, `6s`) | Plants a stationary `5.5m` sacred sigil for `6.0s`. Allies inside heal every `1.0s`, gain `+25% DEF/RES` and `+50%` Poise resistance. Enemies inside take steady `Holy` DoT (`S = WIS`) and `-20%` Move Speed. **Anti-stack:** Multiple Sanctuaries do not stack healing on the same target. |

### 5.5 Optimal Combat Rotation & Decision Loop (`PROPOSED`)
1. **Opener / Engage:** Pre-cast **`Sacred Shield` (Slot 3)** on frontliner (or self when solo) just before pull → close to melee range and weave **Slot 1 Basic Attacks** (`+4 MP/hit`).
2. **Sustain / Active Support:** Hold **`Purifying Wave` (Slot 4)** to cleanse `Flame Burst` Burn, `Frost Nova` Chill, or `Hunter Trap` Bleed while knocking back flankers. Use **`Healing Light` (Slot 2)** only after real HP damage (building `Grace` stacks without overhealing).
3. **Spike Mitigation Window:** Before boss heavy phase or ally burst danger, activate **`Guardian Bond` (Slot 5)** + **`Sacred Shield` (Slot 3)** to stabilize EHP and trigger `Shield Rebuke` MP refund.
4. **Crisis / Phase Anchor:** Drop **`Ultimate: Divine Sanctuary` (Slot 7)** centrally → follow with **`Purifying Wave`** inside the ring to maximize zone control, DoT, and ally recovery.

### 5.6 Strengths, Weaknesses & PvE/PvP Counterplay
- **Strengths:** Highest `RES` (`19.2` base) and best sustained `EHP` over long encounters; hard-counters DoT/CC setups via `Purifying Wave`; high `POISE` (`71.5`) resists casual cast interruption; multiplies 3–5 player Party survival in scaled Boss rooms.
- **Weaknesses:** **Lowest raw single-target & burst DPS** (longest solo boss TTK); zero mobility/dash skills (`100` base `STA`); stationary `Divine Sanctuary` loses value if forced to kite continuously; heavy `MP` drain under sustained multi-target pressure.
- **PvE / PvP Counterplay (Against Warden):**
  - *Displace Out of Sanctuary:* Knocking Warden or allies outside `Divine Sanctuary`'s `5.5m` circle (`Frost Nova`, `Shield Bash`, flanking) immediately strips the heal/DR aura.
  - *Shield-Shredding & Sustained DPS:* High-frequency physical attacks (`Ranger Rapid Volley`, `Vanguard Heavy Strike`) punish Warden's lower `DEF` (`10` base) and burst through `Sacred Shield`.
  - *Anti-Immortal Sustain Guardrail:* Global shield cap (`<= 40% Max HP`) + non-stacking `Divine Sanctuary` + `0.4s` cast time on `Healing Light` ensure Warden cannot infinitely out-heal coordinated burst or stall PvP forever.

### 5.7 Resource Economy & Progression Curve (`Estimated`)
- **MP vs STA Balance:** Skills run on `MP` (`102` base Lv 1 + `wis-to-mp`), while `Dodge` uses `STA` (`100` base). Because Warden has lower offensive burst, **Slot 1 MP-on-hit (`+4 MP`)** and **`Shield Rebuke` (`+6 MP`)** are vital to sustain long solo boss kills without running dry.
- **Early (Lv 1–8, Floor 1):** Very forgiving solo survivability (`132` HP + `Sacred Shield` + `Purifying Wave` Holy AoE), though slightly slower kill speed than Ranger/Arcanist.
- **Mid (Lv 24–30, Floor 4):** High `RES` + `Purifying Wave` cleanse makes Warden a natural counter to Floor 4 Fire Burn mechanics (`Drak'Thar`).
- **Late (Lv 46–50+, Floor 7 & Endgame Aetherion):** Cornerstone of 5-player Raid/Boss parties (`Aetherion` 3-Phase Raid), while `Purifying Wave` + `Divine Sanctuary` Holy DoT + Slot 1 `WIS` scaling keep solo Tower farming fully viable.

---

## 6. Open Questions & Phase 2 Reconciliation Items

The following items require explicit cross-specialist alignment in **Phase 2–3** and final **Project Owner** approval (`PENDING_OWNER`):

1. **Warden Slot 1 Basic Attack Stat Mapping (`STR` vs `WIS`):** Class Designer proposes Warden's Slot 1 mace/totem strike scales on `WIS` (at a conservative `M ~0.70`) so solo Wardens do not need split `STR` + `WIS` gear just to kill trash mobs. Needs alignment with **Combat Designer** & **Skill Designer**.
2. **`Shield Bash` Scaling Stat (`DEF` vs `STR`):** Vanguard's primary stats are `STR, VIT, DEF`. Should `Shield Bash` scale on `DEF` (making `DEF` an offensive bruiser stat) or `STR`?
3. **Global DR & Shield Caps (Anti-Exploit Guardrails):** Confirming a hard Mitigation/DR cap (`<= 75%` total from buffs like `Iron Wall + Unbreakable + Mountain Stance`) and a Shield cap (`<= 40% Max HP`, non-stacking `Sacred Shield + Celestial Blessing`) with **Combat Designer** and **QA / Exploit Analyst**.
4. **StatConfig `CRIT` Growth Bug Fix:** Ranger's proposed `classes.yml` (`+5 flat / +15% CRIT`) assumes `StatConfig.baseStatsForLevel` is updated in M2.2 to exclude `CRIT` from flat `per-level-stat-growth`.
5. **Slot 1 Basic Attack Resource Policy:** Confirming `0 STA / 0 MP` cost for Slot 1 basic attacks across all 4 classes (with small on-hit `STA` recovery for Vanguard and `MP` recovery for Arcanist/Warden) vs small `STA` cost per swing.
6. **Class Passives Persistence/Architecture:** Confirming M2.2 implements the 4 Class Passives in runtime combat memory (`UUID`-keyed, cleared on `PlayerQuitEvent` just like `CooldownManager`) with zero SQLite Schema v2 changes.
7. **PvP Scope (`PENDING_OWNER`):** Root (`Hunter Trap`), Stun (`Shield Bash`/`Counter Stance`), and `Guardian Bond` PvP rules assume reduced PvP CC durations + Diminishing Returns if PvP is enabled in Tower floors.
