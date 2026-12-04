# PHASE 5 – REVISED COMBAT FOUNDATION SPECIFICATION (M2.2)

**Document ID:** `01_combat_revised.md`  
**Author:** Agent 01 – Combat Designer (`combat-designer`)  
**Project:** ASHEN REALMS: THE ETERNAL TOWER — Milestone 2.2 (Combat & Skill Foundation)  
**Synchronized With:**
- Phase 3 Locked Rulings: `COUNCIL_DECISION_LOG.md` (`DEC-01` – `DEC-09`)
- Phase 4 V2 Verified Model: `04_balance_analysis/balance_model.py`, `BALANCE_MODEL_REPORT.md`, `balance_28_combos.csv`, `skill_balance_calculated.csv` (`P5-01` – `P5-06`, `#32`, `#34`, `#35`)
- QA Security Invariants: `01_independent_proposals/06_qa_threat_model_proposal.md` (`G-01` – `G-15`)
- Frozen M2.1 Baseline: `docs/MILESTONE_2_1_BASELINE_FREEZE.md`, `docs/MILESTONE_2_2_HANDOVER_NOTES.md`, `MASTER_BLUEPRINT.md`

> **Epistemic Discipline Notice:** All numerical verification figures cited in §6 are **`Calculated`** deterministically from `balance_model.py` V2 (`CharacterStats.java` bit-for-bit mirror + `dt = 0.05s` timeline engine, exit 0). No Paper 1.21.4 live runtime simulation or gameplay test was executed during this design-only council. Track B (M3 gear proxy), M4 Boss DPS, and human dodge timing remain explicitly **`Estimated`** / **`Unverified Hypotheses`**.

---

## Status Classification Legend

- **`CONFIRMED`:** Frozen in M2.1 baseline, Java contracts, or `MASTER_BLUEPRINT.md`.
- **`LOCKED_COUNCIL` (`PROPOSED` → Council Consensus):** Agreed across all 6 specialists (`DEC-01`–`DEC-09` + `P5-01`–`P5-06`), verified in `balance_model.py` V2, awaiting Project Owner sign-off.
- **`PENDING_OWNER`:** Requires explicit Project Owner approval prior to M2.2 implementation (including YAML edits and optional polish toggles `OPT-01`/`OPT-02`).

---

## 1. Unified `StatConfig` Progression & `CRIT` Cap Fix (`DEC-01`, `G-12`, `G-15`)

### 1.1 Single Source of Truth & Backward-Compatible `StatConfig` Fix
1. **Single Config Authority (`G-15`):** `src/main/resources/config/stats.yml` is the sole canonical source for `base-stats`, `base-resources`, and `scaling.*`. Deprecate duplicate `base-stats` inside `config.yml` (retaining `progression.*` only). All M2.2 combat modules read exclusively from `StatManager` (`CharacterStats`) and `ResourceManager` (`CharacterResources`).
2. **Decoupling `CRIT` from Flat Growth (`G-12` / `TM-C01`):** Update `StatConfig.baseStatsForLevel(int level)` backward-compatibly so legacy `scaling.per-level-stat-growth` applies ONLY to the 8 unbounded rating stats (`STR, INT, VIT, AGI, DEX, WIS, DEF, RES`), while `CRIT` (`[0.0, 100.0]`, `CONFIRMED` in `StatType.java` L19) reads an explicit **`scaling.per-level-crit-growth`** key (default `0.0` if omitted, preserving 100% of M2.1's `110/110` tests).

### 1.2 Locked M2.2 `config/stats.yml` Parameters (`LOCKED_COUNCIL` / `PENDING_OWNER`)

| Config Key (`config/stats.yml`) | Locked Value | Status | Verified Effect (`Calculated`) |
|---|---:|---|---|
| `base-stats.{str,int,vit,agi,dex,wis,def,res}` | `10.0` | `PENDING_OWNER` | Retains M1/M2.1 starter baseline (`Lv 50 naked = 108.0`). |
| `base-stats.crit` | `5.0` | `PENDING_OWNER` | `5.0%` starter crit chance. |
| `base-resources.hp` | `100.0` *(Owner `OPT-01`: `150.0`)* | `PENDING_OWNER` | Lv 1 `200 HP` (`OPT-01` lifts Lv 1–5 Early EHP floor by `+50 HP` to tighten Early `B5Ult`). |
| `base-resources.{mp,sta,poise}` | `50.0 / 100.0 / 50.0` | `PENDING_OWNER` | Clean Lv 1 tactical pools. |
| `scaling.per-level-stat-growth` | `2.0` | `PENDING_OWNER` | Applies to 8 rating stats only (`+98` Lv 1→50). |
| `scaling.per-level-crit-growth` | `0.10` | `PENDING_OWNER` | Lv 50 naked `CRIT = 9.9%`; Track B Geared Ranger peaks `44.3%` (`<< 100%` clamp). |
| `scaling.vit-to-hp` | `10.0` | `PENDING_OWNER` | Lv 50 naked `MaxHP = 1,180`; Geared Tank `~3,300+`. |
| `scaling.wis-to-mp` | `4.0` | `PENDING_OWNER` | Curbs Lv 50 MP inflation while preserving `WIS` caster depth. |
| `scaling.agi-to-sta` | `1.0` | `PENDING_OWNER` | Keeps Soulslike `STA` bounded (`110 → 208–320 STA`). |
| `scaling.def-to-poise` | `1.5` | `PENDING_OWNER` | Vanguard Poise `1.5–2.2×` DPS without unbreakable walls. |
| `resource-policy.max-change` | `"CLAMP_CURRENT"` | `CONFIRMED` | Frozen M2.1 baseline policy preserved untouched. |
| `resource-persistence.dirty-save-interval-seconds` | `30` | `CONFIRMED` | Frozen M2.1 Option A batch persistence preserved untouched. |

---

## 2. Canonical `DamageCalculator` & Combat Math Contract (`DEC-02`, `DEC-05`, `P5-01`, `P5-05`)

### 2.1 Master Damage Formula
Extending Blueprint's confirmed frame `Damage = B × (1 + S × R) × M × C` (`MASTER_BLUEPRINT.md` II.2, 100% independent of Minecraft Vanilla weapon/armor/enchantment math per `G-05`):

$$\text{FinalDamage} = \max\!\Big(1.0,\; B(L) \times (1 + S \times R) \times M \times C \times E_{\text{elem}} \times K_{\text{crit}} \times D_{\text{mod}}\Big)$$

| Term | Exact Canonical Definition (`LOCKED_COUNCIL`) | Status |
|---|---|---|
| **$B(L)$ (Base Power)** | **Skills:** `B_skill(L) = baseB × (1 + 0.050 × (L - 1))` (`Lv 1 = 1.00×`, `Lv 25 = 2.20×`, `Lv 50 = 3.45×`).<br>**Slot 1 Weapons (M2.2 Tier Table, level-clamped per tier):** Unarmed `6`, Tier 1 `10`, Tier 2 `13`, Tier 3 `18`, Tier 4 `24`, Tier 5 `30` (Lv 5 = `13`, Lv 25 = `18`, Lv 50 = `30`; overridden by M3 `RPGItem` PDC when M3 ships).<br>**Healing/Shield Base (`P5-05`):** `B_heal(L) = baseB × (1 + 0.030 × (L - 1))` (`2.47×` Lv 50).<br>**Poise Damage Base (`DEC-02`):** `PoiseDmg(L) = basePoise × (1 + 0.030 × (L - 1))` (`2.47×` Lv 50). | `LOCKED_COUNCIL` |
| **$R$ (Stat Scaling)** | Standard **`R = 0.025`** (`+2.5%` per stat point; allowed per-skill envelope `[0.015, 0.040]`). Healing uses identical `R_heal = 0.025`. | `LOCKED_COUNCIL` |
| **$S$ (Scaling Stat)** | `PHYSICAL` Melee → `STR` (`Shield Bash` verified safe on `DEF` at `B=10, M=1.05` per `P5-02`); `PHYSICAL` Ranged → `DEX`; `ARCANE/FIRE/FROST` → `INT`; `HOLY` / Heals → `WIS`; `Drakari Dragon Roar` → `max(STR, INT, DEX, WIS)` (`DEC-07`). | `LOCKED_COUNCIL` |
| **$C$ (Armor Mitigation)** | `TRUE` damage → `C = 1.0`.<br>`PHYSICAL` (`A = DEF`) or `MAGICAL` (`A = RES`):<br>$A_{\text{eff}} = \max(0,\; A \times (1 - \text{Pen}_{\%}) - \text{Pen}_{\text{flat}})$<br>$C = \max\!\left(0.20,\; \dfrac{150.0}{150.0 + A_{\text{eff}}}\right)$ *(Linear EHP scaling: `+150` stat = `+100%` EHP; hard cap **`80%` DR** at `A_eff >= 600`; never reaches `0`, per `G-11`).* | `LOCKED_COUNCIL` |
| **$K_{\text{crit}}$ (Critical Hit)** | `CRIT` chance ∈ `[0.0, 100.0]` (`CONFIRMED`). Non-crit = `1.0`. Crit:<br>$K_{\text{crit}} = \text{clamp}\!\left(1.50 + \sum \Delta_{\text{CritDmg}},\; 1.10,\; 2.25\right)$ (`G-11`).<br>**`Seraphim` Hook (`CONFIRMED`):** `deltaCritDmg = -0.03` (`1.47×` base crit). DoTs & Heals do NOT crit by default. | `LOCKED_COUNCIL` |
| **$E_{\text{elem}}$ (Elemental)** | 6 Tags: `PHYSICAL`, `ARCANE`, `FIRE`, `FROST`, `HOLY`, `SHADOW`.<br>$E_{\text{elem}} = \max\!\big(0.25,\; (1 + \text{ElemDmg}(e)) \times (1 - \text{clamp}(\text{ElemRes}(e), -0.50, 0.60))\big)$<br>**`Drakari` Hook (`CONFIRMED`):** `+4% Fire DMG` (`1.04×` Fire hits & Burn), `-3% Frost RES` (`1.03×` incoming Frost; zero divide-by-zero risk). | `LOCKED_COUNCIL` |
| **$D_{\text{mod}}$ (Buff/Debuff)** | Outgoing `%` damage buffs sum **additively** (`G-11`): $D_{\text{out}} = 1 + \sum \text{DmgDealtPct}$ (e.g., `Human Resolve +8%`, `Thermal Shatter +20%`, `Resolve` stacks).<br>Incoming Active Buff-DR stacks **multiplicatively** (`G-07`, `DEC-05`):<br>$D_{\text{in}} = \max\!\big(\text{DR\_Floor},\; \prod_i (1 - \text{DR}_i)\big)$ where **`DR_Floor = 0.35` (`65%` Non-Ult cap)** or **`0.25` (`75%` Ult cap)**.<br>**Two-Tier Combined Floor (`DEC-05`):** $C \times D_{\text{in}} \ge 0.12$ (max `88%` combined non-immune reduction). | `LOCKED_COUNCIL` |

### 2.2 Unified Slot-1 Left-Click Basic Attacks (`DEC-04`, `P5-01`, `#32`, `G-05`)
- All 4 classes use **Left-Click on Slot 1** (`0 MP / 0 STA` cost; Vanilla Bow right-click draw is removed from Slot 1 to honor Blueprint II.2 and prevent Hotbar input collision).
- **Server-Authoritative Monotonic Attack Cadence (`G-04`, `#34`):** Enforced per-UUID via `CombatClock.monotonicNanos()` (`nextBasicAttackNano`)—never trusting client swing spam:
  $$\text{Interval}(AGI) = \max\!\left(0.60\text{s},\; \frac{\text{BaseInterval}}{1 + \frac{0.45 \times \text{AGI}}{\text{AGI} + 150}}\right)$$
- **`DEX` Precision Hook:** Ranged `DEX` attacks ignore $\text{Pen}_{\%,\text{DEX}} = \min\!\big(0.15,\; \frac{0.18 \times \text{DEX}}{\text{DEX} + 200}\big)$ of target `DEF` (no frustrating RNG misses).
- **M2.2 Anti-Smuggling Guard (`#34`):** Vanilla material tiers for Slot 1 `B` are **clamped to player level tier** in M2.2 (`Lv 1–4: <=10`, `Lv 5–16: <=13`, `Lv 17–30: <=18`, `Lv 31–45: <=24`, `Lv 46+: <=30`) so a Lv 1 player cannot smuggle a Netherite sword for `B=30`.

| Class | Slot 1 Name | Base Interval | Range & Pattern | Stat / Category / Element | `M` | Base Poise | On-Hit Restore (`DEC-04`) |
|---|---|---:|---|---|---:|---:|---|
| **Vanguard** | `Broadsword Cleave` | `1.00s` | `3.2m` melee (primary + `0.40` splash max 2 secondary) | `STR` / `PHYSICAL` / `PHYSICAL` | `0.72` | `8.0` | `0` *(removed per `NUM-02`)* |
| **Arcanist** | `Arcane Focus Bolt` | `0.95s` | `12.0m` projectile | `INT` / `MAGICAL` / `ARCANE` | `0.65` | `4.0` | `0` *(`Arcane Mark` handles MP)* |
| **Ranger** | `Quick Arrow Shot` | `0.90s` | `20.0m` fast arrow (Left-Click) | `DEX` / `PHYSICAL` / `PHYSICAL` | `0.80` | `5.0` | `0` *(`Deadeye Rhythm` handles STA)* |
| **Warden** | `Radiant Strike` | `0.95s` | `3.5m` frontline melee | `WIS` / `MAGICAL` / `HOLY` | `0.75` | `5.0` | **`+3 MP` (`1.5s` monotonic ICD)** |

### 2.3 Deterministic 10-Step Damage Resolution Pipeline
1. **`CombatTargetFilter` (`G-15`):** Block friendly fire, `Citizens` NPCs, `ArmorStand`/invulnerables, `world_nexus` safe zones, and pre-race players (`!hasRace()`). Enforce PvE-default (`pvp-enabled: false`, `PENDING_OWNER`).
2. **Invulnerability & `0.40s` Dodge i-Frames (`G-03`, `G-04`):** Evaluated via `CombatClock.monotonicNanos() < iframeUntilNano` (whitelisted to combat hits only—excludes `VOID`, `FALL`, `DROWNING`, `SUFFOCATION`, `UNBLOCKABLE_WIPE`). If active → `0` damage, `0` Poise, `0` CC, `0` DoT.
3. **Optional Passive Evasion (only if Owner selects `Umbrakin Option A`):** Non-True, non-Wipe direct hits only.
4. **`Counter Stance` Parry Gate (`G-07`):** Max **1 direct hit** per stance (`0` DoT / `UNBLOCKABLE` procs), negates `75%` hit damage, triggers fixed `STR`-scaled Riposte (`B=13, M=1.55`) + `+9 STA`.
5. **Pre-Mitigation `Guardian Bond` Split (`DEC-05`, `G-09`):** If victim holds an active incoming `Guardian Bond` (and hit is NOT already flagged `REDIRECTED_BOND`), split raw damage **before armor mitigation**: `75%` continues on victim (`DEF/RES`), `25%` routes to Warden tagged `DamageFlag.REDIRECTED_BOND` (strict **1-hop**, mitigated by Warden's `DEF/RES`, zero mutual tether, `0` Poise break).
6. **Core `DamageCalculator` Evaluation:** Compute `FinalDamage` with `C`, `E_elem`, `K_crit`, `D_mod`, and combined floor `C × D_in >= 0.12`.
7. **Unified Shield Pool Absorption (`DEC-05`, `G-09`):** Drain active shields **Shortest-Remaining-Duration First** before HP.
8. **HP Consumption:** Call `ResourceManager.consume(targetUuid, ResourceType.HP, remainingDamage)` in RAM.
9. **Poise Damage, CC DR & DoTs (`DEC-06`, `G-10`):** Apply scaled Poise damage (halved if hit was fully absorbed by a shield; reduced by transient Hyper-Armor `%` DR). Trigger Stagger if `POISE == 0`. Apply CC through DR and DoTs via `cleanseable` registry. Refresh `6.0s` combat tag on attacker & target.
10. **Main-Thread HUD Sync & Atomic Death Routing (`DEC-09`, `G-13`, `G-14`):** Sync normalized Vanilla Hearts + ActionBar on Paper Main Thread. If `HP <= 0`, acquire per-UUID `deathLock` and route once to `DeathPenaltyListener`.

---

## 3. Monotonic `CombatClock`, Soulslike Dodge & Mobility (`DEC-07`, `DEC-08`, `G-02`–`G-04`, `G-08`)

### 3.1 Unified Monotonic `CombatClock` (`G-04`)
- **All** real-time combat timers (`CooldownManager`, `0.40s` Dodge i-frames, post-Dodge cast locks, cast windups, buff/debuff expiries, CC DR decay, passive ICDs, Slot-1 attack intervals, combat tags) MUST use a single injectable monotonic clock backed by **`System.nanoTime()`**—never mixing tick schedulers with `System.currentTimeMillis()`.
- Expiry is always checked lazily against `CombatClock.monotonicNanos()` at event evaluation time, guaranteeing that a `10 TPS` lag spike or NTP clock shift can NEVER stretch `0.40s` i-frames into `0.80s+` invulnerability (`TM-A04`).

### 3.2 Locked Soulslike Dodge Specification (`DEC-08`, `G-02`, `G-03`)

| Parameter | Locked Value | Status | Enforcement / Guardrail |
|---|---|---|---|
| **Triggers** | **`F` (Primary, `PlayerSwapHandItemsEvent` cancelled)** + **Double-Tap `Shift` (`300ms`, Secondary)**; `/ashen dodge <f\|double-shift\|both>` | `LOCKED_COUNCIL` / `PENDING_OWNER` | Single-hold `Shift` remains safe crouching on ledges; offhand gear managed via inventory / `/ashen offhand`. Atomic Main-Thread gate prevents dual-trigger race. |
| **i-Frames** | **`0.40s` (`400ms` monotonic)** | `CONFIRMED` | Combat hits/AoE/projectiles/Poise/new CC only. **Excludes** `FALL`, `VOID`, `DROWNING`, `SUFFOCATION`, `UNBLOCKABLE_WIPE`. Active DoTs keep ticking. |
| **STA Cost** | **`25.0 STA`** (Fixed all levels); **`22.5 STA`** for **Umbrakin** (`Option B`, `-10%`) | `LOCKED_COUNCIL` / `PENDING_OWNER` | Fails cleanly if `currentSTA < cost`. *(Option A `+4%` passive evasion retained as Owner Alternative per `DEC-07`.)* |
| **Cooldown** | Base **`1.20s`**, AGI-reduced to **`1.10s` hard floor** | `LOCKED_COUNCIL` | `max(1.10, 1.20 * (1 - 0.18 * AGI / (AGI + 180)))` — caps max i-frame uptime at `<= 36.4%`. |
| **Post-Dodge Cast Lock** | Full **`0.40s`** lockout on Slots 1–7 | `LOCKED_COUNCIL` | Eliminates casting AoE skills while still inside i-frames (`#15`). |
| **Dodge-Cancel Windup** | Allowed at `0` skill-cost; triggers **`1.5s` cancel mini-CD** on cancelled skill + **immediately strips windup Hyper-Armor** | `LOCKED_COUNCIL` | Smooth Soulslike responsiveness without free Hyper-Armor flickering (`#21`). |
| **Physics Vector** | Strictly XZ-flattened look direction `(look.x, 0, look.z).normalize()`; `1.15` horiz, `+0.15` Y grounded (`0.25s` coyote time) | `LOCKED_COUNCIL` | **Never** adds pitch vertical flight (`pitch = ±90°`), **never** resets `fallDistance`, blocked while climbing/swimming/gliding/airborne/rooted/stunned. Independent of racial move speed. |

### 3.3 `Shadow Step`, Movement Speed & `Elven Focus` Hooks (`DEC-07`, `DEC-08`, `G-06`, `G-08`)
- **`Shadow Step` Interaction:** **`0.0s` i-frames** (pure `7.0m` stepped horizontal LOS/bounding-box-validated blink, max vertical step `<= 1.5` blocks, arena-bounded, zero wall-phasing), **`0.80s` post-Dodge lockout**, `20 STA` scaled (`0.015/lv`). `Deadeye Rhythm` passive strictly capped at **`+4 STA`, `-0.5s` `Shadow Step` CD per crit/trapped hit, `2.0s` monotonic ICD (max `-3.0s`/cast)** — guarantees `5/5` `Rapid Volley` crits trigger strictly ONCE (`#34`).
- **Racial Movement Speed (`Attribute.MOVEMENT_SPEED`, Main Thread):** `Beastfolk = +4%` (`1.04×`, `CONFIRMED`), `Dwarf = -3%` (`0.97×`, `PENDING_OWNER`), global movement speed floor **`>= 40%`** so Dwarf never stalls during cast windups.
- **`Elven Focus` & Global CDR (`DEC-08`, `G-06`):** `10 MP` (`#34`/`#36`), `22.0s` CD starting strictly **on consumption or `8.0s` expiry**, consumed atomically at cast commit (never on failed/cancelled casts), Slot 7 Ultimate shave capped at **`-4.0s` max**; global multiplicative CDR hard-capped at **`35%`** (`>= 0.50s` absolute skill CD floor).

---

## 4. Healing, Shields, Vanilla HP Bridge, Poise, CC DR & DoTs (`DEC-05`, `DEC-06`, `DEC-09`)

### 4.1 Healing & Unified Shield Pool (`P5-04`, `P5-05`, `G-09`)
- **Healing Formula (`WIS` Scaling):**
  $$\text{FinalHeal} = B_{\text{heal}}(L) \times (1 + \text{WIS} \times 0.025) \times M_{\text{heal}} \times \big(1 + \sum \text{HealOutMod}\big) \times \max\!\big(0.10,\; 1 + \sum \text{HealInMod}\big)$$
  - `B_heal(L) = baseB × (1 + 0.030 × (L - 1))` (`P5-05`).
  - **`Umbrakin -3% Healing Received` (`CONFIRMED`):** `HealInMod -= 0.03` on all active heals, HoTs, and potions (excluding OOC passive regen).
  - Overheal clamped to `MaxHP`; `Divine Sanctuary` zones do **not** stack healing from multiple Wardens.
- **Unified Non-SQLite Shield Pool (`DEC-05`, `G-09`):**
  - Stored in volatile RAM per `UUID` (`List<ActiveShield>`, cleared on quit/death — **zero Schema v2 change**).
  - **Hard Cap = `45%` of target `MaxHP`** universally (**no** `100% Unbreakable` override!).
  - Same-source shield casts overwrite/refresh (`max(remaining, newVal)`); different sources stack up to `45% MaxHP` and drain **Shortest-Remaining-Duration First**.
  - Verified V2 shield formulas: `Arcane Shield = 12 + 0.9×INT + 0.6×WIS` (`~18–22% MaxHP`); `Seraphim Celestial Blessing = 5% MaxHP + 0.70×WIS` (`30.0s` CD, `15.0s Celestial Grace` per-target lockout, `100%` Self + `50%` × up to `2` lowest-HP% allies within `10m` in Party; `100%` Self in M2.2 Solo).

### 4.2 Vanilla HP ↔ RPG HP Bridge & M2.1 Thread-Safety (`DEC-09`, `G-03`, `G-05`, `G-13`)
1. **Normalized 10-Heart Display:** Lock Vanilla `Attribute.MAX_HEALTH = 20.0` (`setHealthScaled(true)`, `setHealthScale(20.0)`). Sync on Main Thread only:
   $$\text{VanillaHP} = \begin{cases} 0.0 \text{ (RPG Death)} & \text{if } \text{RPG\_HP} \le 0 \\ \text{clamp}\!\left(\dfrac{\text{RPG\_HP}}{\text{RPG\_MaxHP}} \times 20.0,\; 0.5,\; 20.0\right) & \text{if } \text{RPG\_HP} > 0 \end{cases}$$
   *(Lower clamp `0.5` prevents premature Vanilla rounding deaths at low RPG HP.)* Golden Absorption Hearts mirror `Shield / MaxHP × 20.0` (capped `20.0`).
2. **Total Vanilla Combat Isolation (`G-03`, `G-05`):** Cancel Vanilla weapon/armor/enchantment/jump-crit math, cancel Vanilla `noDamageTicks` swallowing RPG multi-hits (`Rapid Volley`, `Rain of Arrows`, 5-player parties), cancel Vanilla `EntityRegainHealthEvent` (`SATIATED`/`REGEN`), cancel Vanilla Totem (`EntityResurrectEvent`) and Golden Apple/Strength/Regen overrides in Tower worlds (`PENDING_OWNER` confirmation). Environmental hazards convert to `%MaxHP` RPG damage (Fall `3% MaxHP`/block beyond 3; Lava `8% MaxHP/s` `FIRE`; Drowning `5% MaxHP/s` `TRUE`; Void instant lethal).
3. **`G1` Main-Thread Listener Contract (`G-13`):** All Bukkit/Paper-facing `StatChangeListener` & `ResourceChangeListener` implementations MUST dispatch onto Paper Main Thread (`Bukkit.isPrimaryThread()` check + `player.isOnline()` guard), never acquiring DB/Resource locks inside listeners. Add pure-read `StatManager.calculateTransient(CharacterData)` for offline `/ashen admin info` lookups to eliminate offline `statsCache` leaks.
4. **ActionBar HUD (Main Thread, 4–5 tick throttle / on-change):**
   `♥ 185/200 (+40🛡)  |  ✦ 85/100 MP  |  ⚡ 90/110 STA  |  ⛨ 65/65 POISE`

### 4.3 Poise, `CLAMP_CURRENT`-Safe Hyper-Armor, Merged CC DR & DoTs (`DEC-06`, `G-10`)
- **Hyper-Armor Without `CLAMP_CURRENT` Breakage:** Never mutate `ResourceType.POISE` max for short combat buffs. Use transient monotonic `%` Poise Damage Reduction flags (`Heavy Strike` windup: `50%` Poise DR; `Arcane Shield`: `50%` Poise DR on shield-absorbed hits; `Unbreakable`: `Poise-Break Immunity` + instant `35%` Poise restore).
- **Poise Break (Stagger):** At `POISE == 0`, cancel active cast/channel and apply Stagger (`1.0s` Player, `1.5s` Mob, `2.0s` Boss with `+15%` Boss vulnerability). Immediately upon Stagger end, refill `POISE` to **`100% MaxPoise`** and grant **`2.5s` Stagger Immunity** (`4.0s` config option) to prevent stagger-locks. Boss Poise scales in Party by `BaseBossPoise × [1 + 0.50 × (N - 1)]`.
- **Merged CC Diminishing Returns (`DEC-06`):**
  - **`HARD_CC + ROOT`** share ONE **`12.0s` DR bucket** (`100% → 50% → 25% → IMMUNE 3.0s`) — closes `Frost Nova → Hunter Trap → Shield Bash` chain-locks!
  - **`SLOW`:** Never stacks additively; strongest active slow only, capped at **`<= 50%`** normal / **`<= 30%`** on Bosses.
  - **Boss CC Conversion:** Floor/Raid Bosses are immune to direct Stun, Root, and Knockback; skills convert those effects into scaled **Boss Poise Damage** while preserving secondary debuff marks (e.g., `Hunter Trap` `Trapped`/`Exposed` mark keeps `Precise Shot` synergy active on Bosses!).
- **Damage over Time (DoT):** `Burn` (`FIRE`, `RES`, `Drakari +4%`), `Bleed` (`PHYSICAL`, `50% DEF` penetration), `Poison` (`SHADOW`, `RES`). `1.0s` tick cadence, offensive stats snapshotted at application, defensive mitigation evaluated per tick, `0` Poise damage, no default crit, refresh-duration default (stackable only if explicitly declared `max-stacks`), tagged `cleanseable: true|false` so `Purifying Wave` cleanses strictly standard debuffs (max 2).

---

## 5. Resource Economy, Hybrid Cost Scaling & Death Penalty (`DEC-04`, `DEC-09`, `P5-06`, `G-14`)

### 5.1 Combat Tag & Passive Regeneration (M2.1 Option A Compatible)
- **Combat Tag:** `6.0s` (`6000ms` monotonic) on offensive/defensive combat action or healing an in-combat ally.
- **Centralized Main-Thread Regen Task:** Ticks `STA`/`POISE` every `5 ticks` (`0.25s`) and `HP`/`MP` every `20 ticks` (`1.0s`). **Strictly skips `ResourceManager.restore(...)` whenever `current >= max`** → zero idle dirty flags, zero tick-level SQLite writes (100% harmonious with M2.1 Option A `30s` `flushDirtyAsync()` and `CLAMP_CURRENT`!).

| Resource | Regen Delay | In-Combat Regen (`/sec`) | Out-of-Combat Regen (`/sec`) |
|---|---|---|---|
| **HP** | `6.0s` (OOC only) | **`0.0`** *(Pure Soulslike: active heals/potions only)* | `3.0% MaxHP` |
| **MP** | **`2.5s`** after spend | **`1.5 + 0.5% MaxMP`** | `6.0% MaxMP` |
| **STA** | **`1.2s`** Dodge / **`0.5s`** skill | **`8.0 + 2.5% MaxSTA`** | `25.0 + 10.0% MaxSTA` |
| **POISE** | `4.0s` after Poise hit | `12.0% MaxPoise` | `25.0% MaxPoise` |

### 5.2 Locked Hybrid Resource Cost Formulas (`P5-06` + `#34` High Elf Zero-Tax Fix)
- **MP Skills:**
  $$\text{MP\_cost}(L) = \text{round}\!\Big(\text{baseCost} \times \big(1 + 0.030 \times (L - 1)\big) + 0.020 \times \max\!\big(0,\; \text{BaseClassMaxMP}(L) - 220\big)\Big)$$
  *Crucial `#34` Invariant:* `BaseClassMaxMP(L)` is computed **pre-racially** (excluding `High Elf +5% MaxMP`), guaranteeing High Elf is NEVER taxed on its own racial bonus (`balance_model.py` self-test PASSED!).
- **STA Skills:**
  $$\text{STA\_cost}(L) = \text{round}\!\Big(\text{baseCost} \times \big(1 + 0.015 \times (L - 1)\big)\Big)$$
- **Dodge:** Strictly **fixed at `25.0 STA`** (`22.5 STA` Umbrakin Option B) across all levels for consistent muscle memory.

### 5.3 Death Penalty & Relog/Hook Architecture (`DEC-09`, `G-14`, `G-15`)
- **Confirmed Rule (`MASTER_BLUEPRINT.md` II.4):** Lose **`10%` of current-level XP** (`floor(currentXp × 0.10)`), **never level down** (`max(0, currentXp - lostXp)`).
- **Atomic `CharacterManager` XP API:** Add `applyDeathXpPenaltyAsync(UUID, 0.10)` mutating the live cached `CharacterData` + persisting asynchronously via `CharacterRepository.update(...)` on `ashen-db-worker` (Schema v2 unchanged; never mutates defensive copy from `getCached()`). Placeholder XP curve (`PENDING_OWNER`): `XpRequired(L) = round(100 × L^1.65)`.
- **Anti-Loop & Relog Safety (`G-14`):**
  - Per-UUID `deathLock` prevents double `-10% XP` on simultaneous lethal hits.
  - On `PlayerRespawnEvent` (AND alive-join with `RPG_HP <= 0.0` after death-screen disconnect), restore **`100%` HP/MP/STA/POISE** (`PENDING_OWNER`), purge DoTs/CC/DR/Shields, grant `3.0s` Respawn Grace (cancelled on attack).
  - Bounded RAM `CooldownManager` persists expiry timestamps across `PlayerQuitEvent` / rejoin (pruned lazily when expired; **cooldowns `> 15s` survive death** so suicide cannot reset Ultimates/Racials).
- **Decoupled Cross-Milestone Hooks (`PENDING_OWNER`):**
  - **M3 Durability (`DurabilityPenaltyHook`):** Default M2.2 = `NoOp` (config-optional `-5%` Vanilla durability clamped at min `1` so gear never shatters before M3 Blacksmith).
  - **M5 Sanctuary (`SanctuaryRespawnResolver`):** Config `sanctuary-spawns.floor_<N>` with fallback to `world_nexus` / world spawn.
  - **M6 Party (`AllyTargetResolver`):** Pre-M6 fallback targets Self + nearest eligible allies capped strictly at **`<= 5` total targets** (`Seraphim Celestial Blessing` caps at Self + `2` lowest-HP% allies).

---

## 6. Verified Progression Coherence & Phase 5 Sign-Off (`Calculated` — `balance_model.py` V2)

Cross-verified across all 4 revised classes, 7 races, 28 combos, and 27 skills via `BALANCE_MODEL_REPORT.md` V2 (`Track A` Naked M2.2 & `Track B` M3 Est):

| Metric / Guardrail | Early (Lv 5) | Mid (Lv 25) | Late (Lv 50) | Verdict |
|---|---|---|---|---|
| **Max `CRIT` (`G5`)** | `11.5%` | `14.1%` | `16.9%` Naked / `44.3%` Track B | **`PASS`** (`<< 100%`) |
| **Cross-Race `RPI` Spread (`G1 <= 7%`)** | Van `4.0%`, War `3.2%`, Ran `5.2%`, Arc `8.15%*` | `3.6% – 6.4%` (all 4) | `3.1% – 6.2%` Naked / `3.4% – 4.2%` Track B | **`PASS`** (`23/24`; `OPT-02` note for Early Arc) |
| **Class ST DPS% (`G4`)** | Van `74.0%`, Arc `96.3%`, Ran `103.7%`, War `60.6%` | Van `72.2%`, Arc `100.8%`, Ran `99.2%`, War `60.4%` | Van `72.7%`, Arc `98.8%`, Ran `101.2%`, War `60.7%` | **`PASS`** (`100%` in lane) |
| **Base EHP Ratio (`G4`)** | Van `154.9%`, War Mag `143.2%` | Van `150.1%`, War Mag `139.2%` | Van `150.5%`, War Mag `139.8%` | **`PASS`** (`100%` stable) |
| **Solo Boss TTK (`G4`)** | `115.9s – 198.4s` | `119.2s – 198.9s` | `118.7s – 197.8s` | **`PASS`** (`<= 210s` Warden!) |
| **Warden `SelfSustainRatio` (`G3 <= 0.65×`)** | `0.394×` | `0.421×` | `0.502×` Naked / `0.613×` Track B | **`PASS`** (`100%`) |
| **Spam `T_OOM` / `T_OOS` (`G3: 12–22s`)** | `STA 12.9–13.3s` / `MP 11.7–11.8s` | `STA 12.9–13.4s` / `MP 16.3–20.9s` | `STA 12.9–13.4s` / `MP 16.3–21.4s` | **`PASS`** (Mid/Late 100%; High Elf zero-tax verified) |
| **Late 5s Burst (`G2 <= 65% / 85%`)** | Early `85–121%*` (`OPT-01`) | `B5No 39–68%` | `B5No 36–64.9%` (`PASS`); Beastfolk PB `B5Ult = 83.5%` (`PASS`) | **`PASS`** Late (`OPT-01` for Early HP floor) |

### Mechanical Coherence Sign-Off & Residual `PENDING_OWNER` Items
- **Agent 01 (`combat-designer`) Formal Sign-Off:** **`APPROVED`** — all combat formulas, mitigation/shield/CDR caps, `CombatClock` invariants, Dodge/Poise/CC rules, hybrid cost scaling, and M2.1 persistence/thread-safety contracts are 100% coherent with the revised classes, races, skills, and `balance_model.py` V2.
- **Explicit `PENDING_OWNER` Decisions Carried Forward:**
  1. Approval of concrete `stats.yml` & `classes.yml` values (`DEC-01`, `DEC-03`) + optional **`OPT-01`** (`base-resources.hp: 100 → 150` to tighten Early Lv 5 `B5Ult`).
  2. **`Umbrakin +4% Né tránh` (`DEC-07`):** Option B (`22.5 STA` Dodge, Council Primary) vs Option A (`+4%` capped Passive Evasion).
  3. **PvP Scope (`DEC-09`):** Confirm M2.2 PvE-only default (`pvp-enabled: false`).
  4. **Vanilla Isolation, Respawn State & Hooks:** Confirm `100%` Sanctuary respawn resources, Totem/Gapple/Protection isolation in Tower worlds, `F` + Double-`Shift` Dodge trigger, `Dwarf -3%` move speed, `XpRequired(L)` curve, and M3 durability `NoOp` vs `5%` clamped-at-1.
  5. **Minority Note Logged (`DEC-04`):** `Vanguard Iron Wall` is locked on `22 MP` (verified mathematically safe in Phase 4: High Elf Vanguard ranks `#6/#7`, never dominates); original `20 STA` preference remains logged as a minor alternative.
