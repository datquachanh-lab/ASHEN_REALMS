# PHASE 1 – INDEPENDENT PROPOSAL: COMBAT FOUNDATION (M2.2)

**Document ID:** `01_combat_foundation_proposal.md`  
**Author:** Agent 01 – Combat Designer (`combat-designer`)  
**Project:** ASHEN REALMS: THE ETERNAL TOWER — Milestone 2.2 (Combat & Skill Foundation)  
**Phase:** Phase 1 – Independent Proposal (Isolated from other specialists' proposals)  
**Baseline Citations (Read-Only):**
- `MASTER_BLUEPRINT.md` (Parts I.5, II.1–II.6, IV.2, VI.4)
- `docs/MILESTONE_2_1_BASELINE_FREEZE.md` (F1–F7)
- `docs/MILESTONE_2_2_HANDOVER_NOTES.md` (§1–§8)
- `design_workspace/M2_2_GAME_DESIGN_COUNCIL/00_project_baseline/PROJECT_BASELINE_AUDIT.md`
- `src/main/resources/config/stats.yml`, `config.yml`, `config/races.yml`, `config/classes.yml`
- `StatType.java`, `StatConfig.java`, `CharacterStats.java`, `ResourceType.java`

---

## Status & Epistemic Classification Legend

| Tag | Meaning |
|---|---|
| `CONFIRMED` | Frozen in M2.1 baseline (`MILESTONE_2_1_BASELINE_FREEZE.md`), M2.1 Java contracts, or explicitly fixed in `MASTER_BLUEPRINT.md`. |
| `PROPOSED` | New M2.2 combat rule, formula, or parameter proposed by Combat Designer for Council debate & owner sign-off. |
| `PENDING_OWNER` | Requires explicit Project Owner approval before implementation or cross-milestone binding. |
| `Calculated` | Exact mathematical output derived deterministically from the proposed formulas (no live server simulation). |
| `Estimated` | Projected value incorporating unfinalized assumptions (e.g., future M3 gear budgets or Class modifiers owned by Agent 02). |
| `Unverified Hypothesis` | Gameplay feel / pacing claim requiring live playtesting on Paper 1.21.4 after implementation. |

> **Epistemic Honesty Notice:** All numerical tables in this document are **Calculated** analytically from formulas or **Estimated** from target envelopes. No Paper runtime simulation, JUnit combat test, or live playtest has been executed in Phase 1.

---

## 1. Stat Progression Fix & `DamageCalculator` Specification

### 1.1 Fixing `StatConfig.baseStatsForLevel` (Critical `CRIT` Clamp Bug)

- **Baseline Observation (`CONFIRMED`, `StatConfig.java` L169–181; `StatType.java` L19):**
  - `StatConfig.baseStatsForLevel(int level)` currently computes `bonus = (level - 1) * perLevelStatGrowth` and adds `bonus` uniformly to **all 9 `StatType`s**, including `CRIT` (whose hard clamp is `[0.0, 100.0]`).
  - If `per-level-stat-growth >= 2.0`, any Lv 50 character reaches `CRIT = 5.0 + 49 * 2.0 = 103.0 -> 100.0%` automatically, destroying Ranger's `CRIT` identity, Amethyst Runes, and Beastfolk's `Predator Instinct (+12% CRIT)`.
- **Dual-Config Conflict (`CONFIRMED`, Phase 0 Addendum #3):** Both `config.yml` and `config/stats.yml` currently declare `base-stats`.
- **M2.2 Fix (`PROPOSED` / `PENDING_OWNER`, Backward-Compatible with M2.1):**
  1. **Single Source of Truth:** `config/stats.yml` becomes the sole authoritative source for `base-stats`, `base-resources`, and `scaling.*`. Deprecate `base-stats` inside `config.yml` (retaining `progression.*` only).
  2. **Per-Stat Growth Table in `config/stats.yml`:** Replace uniform growth application with a `scaling.per-level-growth` map (keeping `per-level-stat-growth` only as legacy fallback for the 8 non-percentage stats `STR, INT, VIT, AGI, DEX, WIS, DEF, RES`, and **strictly excluding `CRIT`** from legacy flat growth).
  3. **Proposed Universal Level-1 Base Stats & Growth (`PROPOSED` / `PENDING_OWNER`):**

| Stat / Resource | Lv 1 Base (`stats.yml`) | Per-Level Base Growth (`PROPOSED`) | Lv 50 Naked Base (`Calculated`) | Resource Scaling Factor (`PROPOSED`) |
|---|---:|---:|---:|---|
| `STR`, `INT`, `VIT`, `AGI`, `DEX`, `WIS`, `DEF`, `RES` | `10.0` | `+2.0 / level` | `108.0` | See below |
| `CRIT` (`[0.0, 100.0]`) | `5.0` (%) | `+0.10 / level` | `9.9` (%) | Critical Hit Chance (%) |
| `HP` (`base-resources.hp`) | `100.0` | via `VIT` | `1,180.0` | `vit-to-hp: 10.0` |
| `MP` (`base-resources.mp`) | `50.0` | via `WIS` | `590.0` | `wis-to-mp: 5.0` |
| `STA` (`base-resources.sta`) | `100.0` | via `AGI` | `208.0` | `agi-to-sta: 1.0` |
| `POISE` (`base-resources.poise`) | `50.0` | via `DEF` | `212.0` | `def-to-poise: 1.5` |

> **Why `agi-to-sta = 1.0` is intentionally conservative:** In Soulslike combat, Stamina must remain a bounded tactical resource from Lv 1 (`110 STA` = 4 dodges) to Lv 50 (`208–320 STA` = 8–12 dodges before cooldown/regen gates) rather than inflating 10x like HP.

---

### 1.2 Expanded `DamageCalculator` Formula

- **Baseline Frame (`CONFIRMED`, `MASTER_BLUEPRINT.md` II.2):**
  $$\text{Damage} = B \times (1 + S \times R) \times M \times C$$
  RPG damage is computed **completely independently** of Minecraft Vanilla weapon/armor math.

- **Expanded M2.2 Operational Formula (`PROPOSED`):**
  $$\text{FinalDamage} = \max\!\Big(D_{\min},\; B \times (1 + S \times R) \times M \times C \times E_{\text{elem}} \times K_{\text{crit}} \times D_{\text{mod}}\Big)$$
  where $D_{\min} = 1.0$ for any non-dodged, non-invulnerable, non-zero-base hit (before Shield absorption).

#### Component Definitions

1. **$B$ — Base Damage (`double >= 0`):**
   - **Skills (Slots 2–7):** Configured per skill in `config/skills.yml` (`base-damage`).
   - **Basic Attack (Slot 1, Left-Click) — M2.2 Weapon Tier Table (`PROPOSED`, forward-compatible with M3 `RPGItem`):**
     - Checks PDC key `ashen_weapon_base_damage` first (M3 `RPGItem` override); falls back in M2.2 to equipped Vanilla item tier:
       - Unarmed / Non-weapon: `B = 6.0`
       - Tier 1 (Starter / Wood / Stone / Bow Starter / Focus Stick): `B = 12.0`
       - Tier 2 (Iron / Floor 1–2): `B = 18.0`
       - Tier 3 (Enhanced / Gold / Crossbow T2 / Floor 3–4): `B = 26.0`
       - Tier 4 (Diamond / Floor 5–6): `B = 36.0`
       - Tier 5 (Netherite / Floor 7+): `B = 48.0`

2. **$S$ — Scaling Stat Mapping (`PROPOSED`):**

| Attack / Skill Archetype | Scaling Stat ($S$) | Damage Category | Default Element | Mitigation Stat |
|---|---|---|---|---|
| Melee Physical Weapon (Sword/Axe/Mace, Vanguard, Classless) | `STR` | `PHYSICAL` | `PHYSICAL` | `DEF` |
| Ranged Physical Weapon (Bow/Crossbow, Ranger) | `DEX` | `PHYSICAL` | `PHYSICAL` | `DEF` |
| Arcane / Elemental Spell & Arcanist Focus Basic Attack | `INT` | `MAGICAL` | `ARCANE` / `FIRE` / `FROST` | `RES` |
| Holy / Support-Offensive Skill & Warden Relic Basic Attack | `WIS` | `MAGICAL` | `HOLY` | `RES` |
| Hybrid Skill (optional in `skills.yml`) | $w_1 S_1 + w_2 S_2$ ($w_1+w_2=1$) | Per skill tag | Per skill tag | Per category |
| True Damage Effect (bleed-bypass / raid wipe / fall) | Per skill (or `%MaxHP`) | `TRUE` | `NONE` | Ignores `DEF`/`RES` ($C = 1.0$) |

- **Basic Attack (Slot 1) Anti-Spam & Class Feel (`PROPOSED`):**
  - **Melee Swing Charge:** Uses Paper `Player#getAttackCooldown()` ($q \in [0, 1]$):
    $$M_{\text{swing}} = 0.25 + 0.75 \times q^2$$
    At full swing ($q = 1.0$) → `1.00x`; spam-clicking ($q < 0.35$) deals minimal damage (`< 0.34x`) and **`0` Poise damage**.
  - **Ranged Bow/Crossbow Charge:** Uses bow pull force $f \in [0, 1]$: $M_{\text{draw}} = 0.20 + 0.80 \times f^2$ (Crossbow loaded = `1.00x`).
  - **Arcanist & Warden Slot-1 Basic Attack:** Since mages/healers should not be forced to punch mobs with sticks, equipping a Class Focus/Relic in Slot 1 triggers a **0-MP Basic Bolt** (raycast/fast projectile, range `14` blocks for Arcanist `ARCANE` / `INT`; `10` blocks for Warden `HOLY` / `WIS`, internal CD `0.75s` scaled by `AGI` attack speed).
  - **`AGI` Attack Speed Hook (`CONFIRMED` role in Blueprint II.1; `PROPOSED` curve):**
    $$\Delta \text{AttackSpeed} = \frac{0.45 \times \text{AGI}}{\text{AGI} + 150}$$
    *(Applied via `Attribute.ATTACK_SPEED` on Paper Main Thread: Lv 1 `AGI=10` → `+2.8%`; Lv 30 `AGI=68` → `+14.0%`; Lv 50 Ranger `AGI=220` → `+26.8%`; asymptotic cap `+45%`.)*
  - **`DEX` Accuracy Hook (`CONFIRMED` role in Blueprint II.1; `PROPOSED` rule):** Rather than frustrating RNG "misses" on aimed Soulslike attacks, `DEX` grants **Precision Armor Penetration** on ranged/DEX hits:
    $$\text{Pen}_{\%,\text{DEX}} = \min\!\left(0.15,\; \frac{0.18 \times \text{DEX}}{\text{DEX} + 200}\right)$$
    *(Lv 1 `DEX=10` → `0.86%`; Lv 50 Ranger `DEX=320` → `11.1%` DEF bypass; also reduces passive Evasion of targets by `0.5 × Pen_%_DEX`.)*

3. **$R$ — Stat Scaling Coefficient (`PROPOSED` / `PENDING_OWNER`):**
   - **Standard Default:** **`R = 0.025`** (`+2.5%` damage per `1` point of $S$; `+100%` at `S = 40`; `8.50x` at Lv 50 geared `S = 300`).
   - **Allowed Per-Skill Envelope (`skills.yml`):** `R ∈ [0.015, 0.040]` (`0.020` utility/tank skills, `0.025` standard/basic attacks, `0.030–0.035` high-scaling bursts/Ultimates).

4. **$M$ — Skill Multiplier (`PROPOSED` target envelopes for Skill Designer alignment):**
   - Basic Attack (Slot 1): `M = 1.00 * M_swing`
   - Light / Low-CD Skills (3–6s): `M = 1.15 – 1.50`
   - Core Skills (8–14s): `M = 1.60 – 2.20`
   - Heavy / High-Cost Skills (15–20s): `M = 2.20 – 2.80`
   - Ultimates (Slot 7, 45–90s): `M = 3.20 – 4.50` (total burst or multi-hit sum)

---

### 1.3 `DEF` & `RES` Mitigation Curve ($C$)

- **Formula (`PROPOSED` / `PENDING_OWNER`):** Hyperbolic diminishing-returns curve with constant **`K_mit = 150.0`**:
  $$A_{\text{eff}} = \max\!\Big(0,\; A \times (1 - \text{Pen}_{\%}) - \text{Pen}_{\text{flat}}\Big)$$
  $$C = \begin{cases} 1.0 & \text{if DamageCategory = TRUE} \\ \max\!\left(0.20,\; \dfrac{150.0}{150.0 + A_{\text{eff}}}\right) & \text{if PHYSICAL }(A=\text{DEF})\text{ or MAGICAL }(A=\text{RES}) \end{cases}$$

- **Key Mathematical Properties (`Calculated`):**
  - **Linear EHP Scaling:** Every `+150` `DEF` (or `RES`) adds exactly `+100%` Effective HP against that damage type—eliminating both armor uselessness and asymptotic 100% immunity cliffs.
  - **Mitigation Hard Cap:** `C_min = 0.20` (**80% maximum DR** from `DEF`/`RES`, reached at `A_eff = 600`).

| Effective `DEF` or `RES` ($A_{\text{eff}}$) | Mitigation Multiplier ($C$) | Damage Reduction (%) | EHP Multiplier ($1/C$) | Typical Progression Context |
|---:|---:|---:|---:|---|
| `10` | `0.9375` | `6.25%` | `1.07x` | Lv 1 Starter |
| `25` | `0.8571` | `14.29%` | `1.17x` | Lv 8 Floor 1 |
| `50` | `0.7500` | `25.00%` | `1.33x` | Lv 16 Floor 2 |
| `100` | `0.6000` | `40.00%` | `1.67x` | Lv 30 DPS / Lv 23 Tank |
| `150` | `0.5000` | `50.00%` | `2.00x` | Lv 50 DPS / Lv 30 Tank |
| `300` | `0.3333` | `66.67%` | `3.00x` | Lv 50 Geared Vanguard |
| `450` | `0.2500` | `75.00%` | `4.00x` | Endgame Mythic Vanguard + Buffs |
| `>= 600` (Cap) | `0.2000` | `80.00%` | `5.00x` | Hard Mitigation Cap |

---

### 1.4 Critical Hits ($K_{\text{crit}}$) & Seraphim Racial Hook

- **Crit Chance (`CONFIRMED` range, `StatType.java` L19):** `CRIT ∈ [0.0, 100.0]` (%).
  - Effective chance: `critChance = clamp(stats.getFinal(CRIT) + skillCritBonus, 0.0, 100.0)`.
  - Roll: `ThreadLocalRandom.current().nextDouble(100.0) < critChance`.
- **Crit Damage Multiplier (`PROPOSED` / `PENDING_OWNER`):**
  $$K_{\text{crit}} = \begin{cases} 1.0 & \text{if non-crit} \\ \max\!\Big(1.10,\; 1.50 + \sum \Delta_{\text{CritDmg}}\Big) & \text{if crit} \end{cases}$$
  - Base Crit Multiplier = **`1.50x`** (`+50%` bonus damage) — keeps Soulslike encounters readable and avoids sudden RNG spikes.
- **Seraphim Racial Hook (`CONFIRMED` in Blueprint II.6 & `races.yml` `deferred-combat-notes`):**
  - Passive `-3% CRIT DMG` maps to **`deltaCritDmg = -0.03`** → Seraphim base crit multiplier = **`1.47x`** (additive in the Crit Damage pool so future M3 gear/runes combine linearly without quadratic penalty).
- **Crit Eligibility:** Direct Weapon & Skill hits CAN crit. DoT ticks and Healing skills do **NOT** crit by default (optional boolean override `can-crit` reserved in `skills.yml`).

---

### 1.5 Elemental System ($E_{\text{elem}}$) & Drakari Racial Hook

- **Six Elemental Tags (`PROPOSED`, aligned with Blueprint Classes, Races & Tower Lore):**
  1. `PHYSICAL` (Vanguard, Ranger, weapon hits → `DEF`)
  2. `ARCANE` (Arcanist `Arcane Bolt`, neutral magic → `RES`)
  3. `FIRE` (Arcanist `Flame Burst`, `Meteor Fall`, Drakari `Dragon Roar` → `RES`; pairs with `Burn`)
  4. `FROST` (Arcanist `Frost Nova` → `RES`; pairs with `Slow`)
  5. `HOLY` (Warden `Purifying Wave`, `Divine Sanctuary`, Seraphim → `RES`)
  6. `SHADOW` (Umbrakin ambush bonuses, Noctharis enemies, Poison/Curse → `RES`)

- **Elemental Multiplier Formula (`PROPOSED`):**
  $$E_{\text{elem}} = \max\!\Big(0.25,\; \big(1.0 + \text{AttackerElemDmg}(e)\big) \times \big(1.0 - \text{clamp}(\text{TargetElemRes}(e), -0.50, 0.60)\big)\Big)$$
  - Using multiplicative vulnerability `(1 - TargetElemRes)` rather than subtracting from `DEF`/`RES` guarantees **zero divide-by-zero risk** even at low `RES`.
- **Drakari Racial Hook (`CONFIRMED` in Blueprint II.6 & `races.yml`):**
  - `+4% Fire DMG` → `AttackerElemDmg(FIRE) += 0.04` (`1.04x` on Fire skills and Fire `Burn` DoT ticks).
  - `-3% Frost RES` → `TargetElemRes(FROST) -= 0.03` (`1.03x` incoming Frost damage).
- **Floor Affinity Guardrail (`PROPOSED`):** Future MythicMobs floor enemies may carry mild thematic elemental affinities (recommended bounds `[-15%, +20%]`), never full elemental immunities that lock out Arcanist sub-elements.

---

### 1.6 General Modifiers ($D_{\text{mod}}$) & Deterministic Resolution Pipeline

- **Formula (`PROPOSED`):**
  $$D_{\text{mod}} = \max\!\Big(0.10,\; \big(1.0 + \sum \text{DamageDealtPct}\big) \times \prod_i \big(1.0 - \text{DamageTakenDR}_i\big)\Big)$$
  - `Human Resolve` (`+8% DMG`, 5s, `CONFIRMED`) → `DamageDealtPct += 0.08`.
  - `Mountain Stance` (`-20%` dmg taken, 4s, `CONFIRMED`) → `DamageTakenDR` factor `0.80x`.
  - Multiplicative stacking of DR buffs + hard floor `0.10` (`90%` combined DR cap) prevents non-ultimate buff stacking from reaching 100% immortality.

- **10-Step Damage Resolution Pipeline (`PROPOSED`):**
  1. **Target & PvP Validation:** Reject friendly-fire in Party; enforce PvE-default guard (PvP scope `PENDING_OWNER`).
  2. **Invulnerability / Dodge i-Frames Check (`0.4s`):** If active → cancel hit (`0` HP, `0` Poise, `0` CC, `0` DoT), play dodge-success feedback.
  3. **Passive Evasion Check (if enabled, e.g., Umbrakin Option A):** Non-True direct hits only.
  4. **Parry / Counter Stance Check:** Trigger `Counter Stance` mitigation/retaliation hook if active.
  5. **Core Formula Calculation:** Compute `B * (1 + S * R) * M * C * E_elem * K_crit * D_mod`, enforce `D_min = 1.0`.
  6. **Shield Absorption:** Subtract damage from active Shields (Shortest-Remaining-Duration First).
  7. **HP Consumption:** Call `ResourceManager.consume(targetUuid, ResourceType.HP, remainingDamage)`.
  8. **Poise Damage & Stagger Check:** Apply Poise damage (`50%` reduced if hit was fully absorbed by a Shield); trigger Stagger if `POISE == 0`.
  9. **Combat Tag & Secondary Effects:** Refresh `6.0s` combat tag on attacker & victim; apply on-hit CC (through DR) and DoTs.
  10. **HUD Sync & Death Routing (Main Thread):** Sync normalized Vanilla Hearts + ActionBar; if `HP <= 0`, invoke `DeathPenaltyListener`.

---

## 2. Soulslike Dodge, i-Frames & Movement Hooks

### 2.1 Resolving the `Shift` / `F` Input Conflict (Paper 1.21.4)

- **Baseline (`CONFIRMED`, `MASTER_BLUEPRINT.md` II.3):** Dodge triggers via `Shift` (sneak) or `F` (swap hand), dashes in look direction, spends `STA`, grants **`0.4s` (8 ticks) i-frames**, and has an anti-spam cooldown.
- **Technical Conflict Identified (Phase 0 #4):** Binding raw single-tap `Shift` to dash causes fatal cliff falls when players crouch near ledges, interferes with sneaking, and clashes with inventory shift-clicking. Conversely, raw `F` swaps Hotbar Slot 1 weapon into offhand.
- **Proposed Resolution (`PROPOSED` / `PENDING_OWNER`):**
  1. **Primary Bind — `F` Key (`PlayerSwapHandItemsEvent`):** Always cancelled during normal gameplay and bound directly to **Instant Dodge**. Offhand items (e.g., Vanguard shields) remain equippable via inventory GUI or `/ashen offhand`.
  2. **Secondary Bind — Double-Tap `Shift` (`PlayerToggleSneakEvent`):** Two sneak presses within **`300ms` (6 ticks)** trigger Dodge. Single-hold `Shift` stays safe vanilla crouching on Tower ledges!
  3. **Per-Player Toggle:** `/ashen dodge <f|double-shift|both>` (default: `both`), persisted in player preferences or default session setting.

### 2.2 Concrete Dodge Parameters (`PROPOSED` / `PENDING_OWNER`)

| Parameter | Proposed Value | Status | Notes / Technical Justification |
|---|---|---|---|
| **i-Frame Duration** | **`0.40s` (`8 ticks`)** | `CONFIRMED` | Immune to incoming direct/AoE/projectile damage, Poise damage, and new CC/DoT applications. Existing ticking DoTs still tick. |
| **Stamina Cost** | **`25.0 STA`** | `PROPOSED` | Lv 1 (`110 STA`) = 4 dodges; Lv 50 (`208–320 STA`) = 8–12 max before regen pause. Fails with audio/ActionBar cue if `STA < 25`. |
| **Base Cooldown** | **`1.20s` (`24 ticks`)** | `PROPOSED` | `0.80s` vulnerable gap after i-frames (`33.3%` max i-frame uptime). |
| **AGI Cooldown Scaling** | `max(0.85s, 1.20s * (1 - 0.30*AGI/(AGI+180)))` | `PROPOSED` | Rewards `AGI` (`1.18s` at Lv 1 → `1.00s` at Lv 50 Ranger, `40%` max uptime; never infinite). |
| **Anti-Spam Gate** | `1.50s` STA regen delay + `0.25s` attack/cast lock during dash | `PROPOSED` | Classic Soulslike stamina discipline; allows canceling basic-attack recovery into Dodge, blocks simultaneous attack+dodge macro. |
| **Dash Direction** | Horizontal unit vector of look direction `(look.x, 0, look.z).normalize()` | `PROPOSED` | Honors Blueprint "theo hướng nhìn" while preventing downward camera angle from killing horizontal distance. |
| **Dash Velocity** | Ground: `1.15` horiz, `+0.15` Y (`~4.5–5.0` blocks); Ground-only + `0.25s` coyote time | `PROPOSED` | Clears carpet/slab seams without launching players vertically or allowing mid-air chasm-skip exploits. |
| **Feedback & Safety** | `CLOUD` + `SWEEP_ATTACK` particles, pitched sweep sound, UUID velocity-whitelist tag (`0.5s`) | `PROPOSED` | Clear visual telegraph + anti-cheat / `allow-flight` kick safety. |

### 2.3 Umbrakin `+4% Né Tránh` Interpretation (Resolving Phase 0 Conflict #2)

- **Critical 20-TPS Constraint:** `4%` of `0.40s` i-frames equals `0.016s` (`0.32 ticks`), which **cannot be represented** on a 20 TPS (`50ms/tick`) Paper server without distorting it to `+1 tick` (`+12.5%` i-frames, over triple the racial budget).
- **Primary Proposal — Option A (`PROPOSED`, Literal Blueprint Match):**
  - Umbrakin gains **`+4.0%` Passive Evasion** against non-True direct attacks (dealing `0` damage with a shadowy `"EVADED"` particle/text cue).
  - **Math Symmetry:** `+4.0%` expected hit avoidance (~`+4.17%` EHP) symmetrically balances Umbrakin's `-3.0%` Healing Received penalty.
  - **Soulslike Anti-Cheese Rule:** Passive Evasion **cannot** evade Boss Raid Wipe / `TRUE` damage mechanics or already-active DoT ticks—Umbrakin must still actively Dodge telegraphed boss slams.
- **Alternative for Phase 3 Debate — Option B (`PROPOSED`, Zero-RNG Soulslike Purist):**
  - If the Council/Owner forbids any RNG evasion, map `+4% Né tránh` to **Active Dodge Efficiency**: `-10% Dodge STA Cost` (`25.0 → 22.5 STA`) and `-1 tick Dodge CD` (`1.20s → 1.15s`, `-4.17%`).

### 2.4 Movement Speed Racial Hooks (`races.yml` `deferred-combat-notes`)

- Applied to Paper `Attribute.MOVEMENT_SPEED` (base `0.10`) via Main Thread `StatChangeListener`:
  - **Beastfolk (`CONFIRMED`):** `+4.0%` Move Speed (`+0.04` scalar → `0.104`).
  - **Dwarf (`PROPOSED` / `PENDING_OWNER`):** **`-3.0%` Move Speed** (`-0.03` scalar → `0.097`) — noticeable thematic heaviness balancing `+5% DEF` without breaking Tower parkour or boss AoE escapes.

---

## 3. Healing, Vanilla HP Bridge, Poise/Stagger, CC & DoT

### 3.1 Healing & Shield Absorption Rules (`PROPOSED`)

- **Active Healing Formula (`WIS` Scaling, Blueprint II.1):**
  $$\text{FinalHeal} = B_{\text{heal}} \times (1 + \text{WIS} \times R_{\text{heal}}) \times M_{\text{heal}} \times \big(1 + \sum \text{HealOutMod}\big) \times \max\!\Big(0.10,\; 1 + \sum \text{HealInMod}\Big)$$
  - Default `R_heal = 0.025` (scales in lockstep with damage `R = 0.025`).
  - **Umbrakin `-3% Healing Received` (`CONFIRMED`):** `HealInMod -= 0.03` (`0.97x`) on all active heals, HoTs, and potions. *(Proposed: does NOT penalize passive out-of-combat regen to avoid downtime tedium; flagged for Phase 2 review.)*
  - **Overheal:** Clamped to `MaxHP` (excess discarded unless a skill explicitly specifies shield conversion).
- **Shield / Absorption Rules (`Arcane Shield`, `Sacred Shield`, `Celestial Blessing`):**
  - Stored in-memory per `UUID` as `List<ActiveShield>` (`id`, `remaining`, `expiresAtTick`); transient (cleared on logout/death, **zero SQLite schema change**).
  - **Stacking Cap:** Different shield sources stack up to **`50%` of target `MaxHP`**; re-casting the same shield refreshes to `max(existing, newAmount)` and resets duration.
  - **Absorption Priority:** Absorbed **before HP**, draining shields in **Shortest-Remaining-Duration First** order.
  - **Visual Mapping:** Synced to Minecraft Golden Absorption Hearts (`Player#setAbsorptionAmount`, proportional `Shield / MaxHP * 20.0`, capped at `20.0` visual absorption points = 10 golden hearts).

### 3.2 Vanilla HP ↔ RPG HP Bridge (Paper 1.21.4)

- **Design Problem:** RPG `MaxHP` spans `200` (Lv 1) to `4,500+` (Lv 50 Tank); raw Vanilla hearts would flood the screen.
- **Proposed Bridge Contract (`PROPOSED` / `PENDING_OWNER`):**
  1. **Normalized 10-Heart Display:** Lock Vanilla `Attribute.MAX_HEALTH = 20.0` (`player.setHealthScaled(true)`, `player.setHealthScale(20.0)`).
  2. **Sync Formula (Main Thread only):**
     $$\text{VanillaHP} = \begin{cases} 0.0 \text{ (trigger RPG Death)} & \text{if } \text{RPG\_HP} \le 0 \\ \text{clamp}\!\left(\dfrac{\text{RPG\_HP}}{\text{RPG\_MaxHP}} \times 20.0,\; 0.5,\; 20.0\right) & \text{if } \text{RPG\_HP} > 0 \end{cases}$$
     *Lower clamp `0.5` prevents false Vanilla rounding deaths when `0 < RPG_HP < 0.025 * MaxHP`.*
  3. **Vanilla Authority Override:**
     - Cancel Vanilla `EntityRegainHealthEvent` for `SATIATED` / `REGEN` (AshenRPG `ResourceRegenTask` is the single HP authority).
     - Intercept `EntityDamageEvent`: combat damage goes through `DamageCalculator`; environmental hazards convert to `%MaxHP` RPG damage (e.g., Fall = `3% MaxHP` per block beyond 3; Lava = `8% MaxHP/tick-sec` `FIRE` damage mitigated by `RES`; Drowning = `5% MaxHP/s` `TRUE`; Void = instant lethal).
  4. **Primary Numeric HUD (ActionBar, updated on change / 5-tick throttle on Main Thread):**
     `♥ 185/200 (+40🛡)  |  ✦ 85/100 MP  |  ⚡ 90/110 STA  |  ⛨ 65/65 POISE`
  5. **Thread-Safety (`G1` Handover Constraint):** All `ResourceChangeListener` / `StatChangeListener` callbacks touching Bukkit API, Attributes, or ActionBar **must** check `Bukkit.isPrimaryThread()` and dispatch to Main Thread if invoked from `ashen-db-worker`.

### 3.3 Poise & Stagger Mechanics (`PROPOSED`)

- **Role (`CONFIRMED`, Blueprint II.1):** `POISE` = resistance to cast/action interruption.
- **Poise Damage Budget:**
  - Full-charge Basic Attack: `8` (Ranged/Focus) to `12` (Melee); Spam-click (`q < 0.35`): `0`.
  - Light Skills: `12 – 18` Poise damage.
  - Heavy / Impact Skills (`Shield Bash`, `Heavy Strike`, `Meteor Fall`): `30 – 55` Poise damage.
  - DoT Ticks: `0` Poise damage.
  - Active Shield Protection: Hits fully absorbed by a Shield deal **`50%` reduced Poise damage**.
- **Hyper-Armor:** Designated heavy/tank skills grant `50%` Poise damage reduction or temporary Poise-break immunity during cast windup.
- **Poise Break (Stagger) Rules:**
  - Triggered when `currentPoise` hits `0.0`:
    1. Immediately **interrupts** any active cast/channel.
    2. Applies **`Stagger`**: **`1.0s` (20 ticks)** on Players, **`1.5s`** on Normal/Elite Mobs, **`2.0s`** on Bosses (Bosses take **`+15%` bonus damage** while Staggered!).
    3. While Staggered: cannot attack, cast, or dodge; `-70%` move speed; audio/particle cue (`ITEM_SHIELD_BREAK` + `[STAGGERED!]`).
    4. **Anti-Stagger-Lock Reset:** Immediately after Stagger ends, `POISE` resets to **`100% MaxPoise`** with **`2.5s` Poise-Break Immunity**.
- **Boss Poise Scaling (Party):** `BossPoise = BaseBossPoise * [1 + 0.50 * (N - 1)]`, recovering after `6.0s` without Poise hits.

### 3.4 Crowd Control (CC) & Diminishing Returns (`PROPOSED`)

| CC Type | Mechanical Effect | DR Category | Boss Rule |
|---|---|---|---|
| **Stun** | Cannot move, attack, cast, or dodge | `HARD_CC` | Immune (Poise Break Stagger only) |
| **Silence / Interrupt** | Cancels cast; blocks Slots 2–7; movement/basic/dodge allowed | `HARD_CC` | Interrupts non-unstoppable casts; immune to Silence lock |
| **Root** | Move speed `0`, blocks jump & Dodge dash; attacking/casting allowed | `ROOT` | Immune |
| **Slow** | Move speed `-X%` (hard stack cap `-65%`) | `SLOW` | `50%` intensity & `50%` duration |
| **Knockback** | Directional impulse (`1 - KBResist`; blocked by Hyper-Armor) | `KNOCKBACK` | Immune |

- **Diminishing Returns (DR) Tiers (`12.0s` reset window after previous CC of same category ends):**
  - 1st hit: **`100%`** duration → 2nd hit: **`50%`** → 3rd hit: **`25%`** → 4th+ hit: **`IMMUNE` (0%)** until `12.0s` clean window passes.
  - Elite Mobs start at Tier 2 (`50%` Hard CC duration).

### 3.5 Damage over Time (DoT) Rules (`PROPOSED`)

| DoT Type | Element / Category | Tick Cadence | Typical Duration | Mitigation / Special Rule |
|---|---|---|---|---|
| **Burn** | `FIRE` (`MAGICAL`) | `1.0s` (`20 ticks`) | `4s – 6s` | Mitigated by `RES` + Fire mods (`Drakari +4%` applies). |
| **Bleed** | `PHYSICAL` | `1.0s` (`20 ticks`) | `5s – 8s` | Mitigated by `50%` effective `DEF` (`Pen_% = 0.50` anti-armor niche). |
| **Poison** | `SHADOW` (`MAGICAL`) | `1.0s` (`20 ticks`) | `6s – 10s` | Mitigated by `RES`; skill-optional `-15%` Healing Received debuff. |

- **Snapshot & Stacking:** Offence stats snapshot on application; target's `DEF`/`RES`/`D_mod` evaluate per tick. Default per `(Target, Attacker, SkillID)` is **Refresh Duration**; stackable skills declare `max-stacks` (max `3`–`5`). `0` Poise damage; no crit by default; cleansable via `Purifying Wave`.

---

## 4. Resource Economy, Regeneration & Death Penalty

### 4.1 Combat Tag & Passive Regeneration (`PROPOSED` / `PENDING_OWNER`)

- **Combat Tag:** Dealing/taking damage, casting offensive skills, or healing an in-combat ally sets `inCombat = true` for **`6.0s` (`120 ticks`)**.
- **Regeneration Schedule:** Single centralized Paper Main Thread task (`STA`/`POISE` at `5 ticks` = `0.25s`; `HP`/`MP` at `20 ticks` = `1.0s`).

| Resource | Delay Before Regen | In-Combat Regen (`/sec`) | Out-of-Combat Regen (`/sec`) | Full Recovery Time (OOC) |
|---|---|---|---|---|
| **HP** | `6.0s` (OOC only) | **`0.0`** *(Pure Soulslike: heals/potions only!)* | `3.0% MaxHP` | `~33s` |
| **MP** | `2.0s` after spend | `2.0 + 1.5% MaxMP` | `6.0% MaxMP` | `~16.7s` |
| **STA** | `1.5s` after spend | `14.0 + 4.0% MaxSTA` | `25.0 + 10.0% MaxSTA` | `~3.0s` |
| **POISE** | `4.0s` after Poise hit | `12.0% MaxPoise` | `25.0% MaxPoise` | `~4.0s` |

- **M2.1 Option A & `CLAMP_CURRENT` Compatibility (`CONFIRMED` Baseline Integrity):**
  1. **Zero Idle Dirty Churn:** Regen loop **skips** calling `ResourceManager.restore(...)` whenever `current >= max`, preventing idle full-bar players from flagging dirty every tick.
  2. **Zero Tick-Level SQLite I/O:** Active combat/regen updates RAM (`ManagedEntry`) in O(1); only M2.1's existing `30s` `flushDirtyAsync()` batches dirty rows to SQLite on `ashen-db-worker`.
  3. **`CLAMP_CURRENT` Preserved:** Equipping higher-VIT gear or logging in never auto-fills HP/MP; OOC regen refills naturally when safe.
  4. **Zero Schema v2 Changes:** All regen timers, combat tags, DR windows, Shields, and DoTs are transient RAM state keyed by `UUID` and cleaned up on `PlayerQuitEvent`.

### 4.2 Death Penalty Rules (M2.2 Scope + M3/M5 Hooks)

- **Confirmed Rules (`CONFIRMED`, `MASTER_BLUEPRINT.md` II.4):**
  - Lose **`10%` of current-level XP** (`lostXp = (long) Math.floor(currentXp * 0.10)`).
  - **No level-down** (`newXp = Math.max(0L, currentXp - lostXp)`, `level` unchanged).
  - Equipment durability loss (M3 dependency) & respawn at current Floor Sanctuary (M5 dependency).
- **Required M2.2 `CharacterManager` XP Contract (`PROPOSED`, resolves Handover Addendum #2):**
  - Add async-persisted `applyDeathXpPenalty(UUID)` and `addXp(UUID, long)` in `CharacterManager` using existing `CharacterRepository.update(...)` (Schema v2 `players.xp` column unchanged!).
  - Placeholder XP-to-next-level curve for M2.2 validation (`PROPOSED` / `PENDING_OWNER`): `XpRequired(L) = Math.round(100 * Math.pow(L, 1.65))` (`Lv 1→2 = 100`, `Lv 10→11 = 4,467`, `Lv 30→31 = 27,366`, `Lv 49→50 = 61,440`).
- **Respawn Resource & State Reset (`PROPOSED` / `PENDING_OWNER`):**
  - Respawn at **`100%` HP, MP, STA, POISE** (Soulslike Bonfire/Sanctuary full reset; avoids idle waiting inside safe Sanctuary).
  - Purge all DoTs, CCs, DR trackers, Shields, and combat tag; grant **`3.0s` Respawn Grace Invulnerability** (cancelled on offensive action).
- **Cross-Milestone Decoupled Hooks (`PROPOSED` / `PENDING_OWNER`):**
  - **M3 Durability Hook (`DurabilityPenaltyHook`):** Default M2.2 = `NoOp` (or config-toggleable `-5%` Vanilla durability clamped at minimum `1` durability so items never shatter before M3 Blacksmith repair exists).
  - **M5 Sanctuary Hook (`SanctuaryRespawnResolver`):** Reads `combat.yml` `sanctuary-spawns.floor_<N>` with safe fallback to `world_nexus` / current world spawn.

---

## 5. Progression Curves: Early, Mid & Late Game Verification

### 5.1 Naked Universal Baseline Curve (`Calculated` — Exact M2.2 `stats.yml` Math, No Class/Gear)

Assumptions: `Stat(L) = 10 + 2*(L-1)`, `CRIT(L) = 5.0 + 0.1*(L-1)`, `R = 0.025`, `K_mit = 150`, `CritMult = 1.50`, Target mob `DEF` matched to level tier.

| Stage & Level | Base Stat | `CRIT` (%) | `MaxHP` | `MaxMP` | `MaxSTA` | `MaxPoise` | Self `C` (DR%) | Phys EHP | Weapon `B` | Basic Hit vs Equal Mob (Exp. Avg) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Early – Lv 1** (F1 Start) | `10` | `5.0%` | `200` | `100` | `110` | `65` | `0.9375` (`6.3%`) | `213` | `12` | `14.4` (`mob DEF 10`) |
| **Early – Lv 8** (F1 Boss) | `24` | `5.7%` | `340` | `170` | `124` | `86` | `0.8621` (`13.8%`) | `394` | `18` | `25.5` (`mob DEF 24`) |
| **Early – Lv 16** (F2 Boss) | `40` | `6.5%` | `500` | `250` | `140` | `110` | `0.7895` (`21.1%`) | `633` | `22` | `35.9` (`mob DEF 40`) |
| **Mid – Lv 23** (F3 Boss) | `54` | `7.2%` | `640` | `320` | `154` | `131` | `0.7353` (`26.5%`) | `870` | `26` | `46.3` (`mob DEF 55`) |
| **Mid – Lv 30** (F4 Boss) | `68` | `7.9%` | `780` | `390` | `168` | `152` | `0.6881` (`31.2%`) | `1,134` | `30` | `56.1` (`mob DEF 75`) |
| **Late – Lv 40** (F6 Mid) | `88` | `8.9%` | `980` | `490` | `188` | `182` | `0.6303` (`37.0%`) | `1,555` | `38` | `73.3` (`mob DEF 110`) |
| **Late – Lv 50** (F7 Endgame) | `108` | `9.9%` | `1,180` | `590` | `208` | `212` | `0.5814` (`41.9%`) | `2,030` | `48` | `93.2` (`mob DEF 150`) |

### 5.2 Geared Role Divergence & Endgame Sanity Check (`Estimated` — Illustrative Class + M3 Gear)

*(Note: Final Class stat modifiers belong to Agent 02; values below test formula stability under realistic Lv 50 geared builds.)*

| Lv 50 Geared Archetype (`Estimated`) | Primary Offense | `VIT` / `DEF` / `RES` | `CRIT` | `MaxHP` | `Phys EHP` / `Mag EHP` | `MaxPoise` | Exp. Basic Hit (`DEF 150`) | Core Skill (`B=75, M=1.8`) |
|---|---|---|---:|---:|---|---:|---:|---:|
| **Vanguard (Tank)** | `STR 220` | `320 / 320 / 160` | `15%` | `3,300` | `10,340` / `6,820` | `530` | `167.7` | `471.7` |
| **Ranger (Single-Target DPS)** | `DEX 320` | `180 / 140 / 150` | `40%` | `1,900` | `3,673` / `3,800` | `260` | `259.2` *(+`11.1%` pen)* | `729.0` |
| **Arcanist (AoE Magic DPS)** | `INT 320` | `160 / 120 / 200` | `20%` | `1,700` | `3,060` / `3,967` | `230` | `237.6` (`RES 150`) | `668.3` |
| **Warden (Healer/Support)** | `WIS 300` | `260 / 180 / 280` | `12%` | `2,700` | `5,940` / `7,740` | `320` | `216.2` (`RES 150`) | Heal `B=70, M=1.6`: `952 HP` |

### 5.3 Target PvE TTK & Encounter Pacing Envelopes (`PROPOSED` / `Unverified Hypothesis`)

| Encounter Type | Target TTK | Lv 1–8 Target HP | Lv 30 Target HP | Lv 50 Solo Target HP | Lv 50 Party-5 HP (`3.60x`, `CONFIRMED`) | Soulslike Pacing Goal |
|---|---|---|---|---|---|---|
| **Trash Mob** | `4 – 7s` | `80 – 160` | `550 – 750` | `2,000 – 2,800` | N/A | 3–5 basic hits + 1–2 skills |
| **Elite Mob** | `12 – 20s` | `250 – 500` | `1,700 – 2,300` | `6,500 – 8,500` | N/A | 1–2 dodges + 1 Poise Break |
| **Floor Boss** | `90 – 180s` | `3,500 – 4,500` | `22,000 – 28,000` | `70,000 – 90,000` | `252,000 – 324,000` | 2–3 Ult cycles; DPS dies in 3–4 un-dodged hits / 1–2 telegraphed slams; Tank survives 8–10 hits |

- **Resource Economy Check (`Calculated`):**
  - At Lv 1 (`100 MP`, `3.5 MP/s` in-combat regen), a mage casting `20 MP` skills every `3s` (`6.7 MP/s` spend vs `3.5 MP/s` regen) runs dry after ~`31s` of nonstop casting—enforcing basic-attack weaving (`Arcane Bolt` / Slot-1 Focus).
  - At Lv 50 (`1,350 MP`, `22.3 MP/s` in-combat regen), casting a full rotation (`~35–40 MP/s` burst) still drains MP over `~60–80s`, keeping `WIS` and `High Elf +5% Max MP` relevant in 3-minute boss fights!

---

## 6. Key Assumptions & Open Conflicts Requiring Council Debate (Phase 2–3)

1. **Conflict #1 — Umbrakin `+4% Né Tránh` (RNG vs Active Dodge):**
   - Option A (`+4%` Passive Evasion, blocked on True/Boss Wipe) matches literal Blueprint wording and 20-TPS exactness, whereas Option B (`-10%` STA cost + `-1 tick` Dodge CD) preserves 100% zero-RNG Soulslike purity. Needs Phase 3 Council alignment with Race Designer & Balance Analyst.
2. **Conflict #2 — `StatConfig.baseStatsForLevel` Fix Scope:**
   - Separating `CRIT` from flat per-level growth requires a small backward-compatible update to `StatConfig.java` in M2.2. Needs Technical Architect sign-off (`110/110` M2.1 test preservation).
3. **Conflict #3 — Dodge `Shift` / `F` Binding vs Offhand Shields:**
   - Cancelling `F` for instant Dodge and using Double-Tap `Shift` prevents cliff accidents, but requires inventory/command management for Vanguard offhand shields. Needs UX alignment with Class Designer & Skill Systems Designer.
4. **Conflict #4 — Warden & Arcanist Slot-1 Basic Attacks:**
   - Proposed 0-MP Focus/Relic ranged basic attacks (`INT` / `WIS`) so non-melee classes remain functional while skills are on cooldown or soloing. Needs alignment with Class Designer & Skill Designer (ensure Slot-1 Focus bolt does not overshadow Slot-2 `Arcane Bolt`).
5. **Conflict #5 — Umbrakin `-3% Healing Received` on OOC Regen:**
   - Proposed applying `-3%` to active heals/HoTs/potions only (not OOC passive regen). Needs Race Designer sign-off.
6. **Pending Owner Decisions (`PENDING_OWNER`):**
   - Approval of `stats.yml` concrete scaling values (`+2.0/lvl`, `CRIT +0.10/lvl`, `vit-to-hp=10`, `wis-to-mp=5`, `agi-to-sta=1`, `def-to-poise=1.5`).
   - Approval of `R = 0.025`, `K_mit = 150.0`, `BaseCritMult = 1.50`, `Dodge = 25 STA / 1.20s CD`.
   - PvP policy (Open-world PvP OFF by default in Tower floors vs dedicated Duel/Arena).
   - Death Penalty M2.2 fallback choices (`100%` respawn resources, M3 durability `NoOp` vs `5%` Vanilla clamp-at-1, XP curve formula).
