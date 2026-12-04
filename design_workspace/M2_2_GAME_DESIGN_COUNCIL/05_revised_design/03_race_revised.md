# PHASE 5 REVISED DESIGN – SEVEN RACES & 28-COMBO SYNERGY SPECIFICATION
**Author:** Agent 03 – Race Designer (`race-designer`)  
**Milestone:** M2.2 – Combat & Skill Foundation (`ASHEN REALMS: THE ETERNAL TOWER`)  
**Status:** Phase 5 Final Revised Specification — **100% synchronized** with Phase 3 Locked Rulings (`DEC-01`–`DEC-09`), Phase 4 V2 Tuned Model (`balance_model.py`, `P5-01`–`P5-06`, `#32`/`#34`/`#35`), `skill_balance_calculated.csv`, and `balance_28_combos.csv`.  
**Deliverable Path:** `design_workspace/M2_2_GAME_DESIGN_COUNCIL/05_revised_design/03_race_revised.md`

---

## 0. Epistemic Classification & Baseline Provenance

- **`CONFIRMED`**: Frozen in M2.1 (`MILESTONE_2_1_BASELINE_FREEZE.md`, `Race.java`, `races.yml`, `CharacterStats.java`, `StatType.java`) or explicitly mandated by `MASTER_BLUEPRINT.md`.
- **`PROPOSED`**: Final M2.2 Council-converged mechanics, formulas, and numerical parameters ready for Project Owner approval.
- **`PENDING_OWNER`**: Specific open choices requiring formal Project Owner confirmation before M2.2 code/YAML implementation.
- **`Measured` / `Calculated` / `Estimated`**: All numerical outputs cited in Sections 3–4 are **`Calculated`** deterministically via `04_balance_analysis/balance_model.py` (V2 Tuned Run, pure Python 3 mirror of `CharacterStats.java`). **No live Paper 1.21.4 runtime simulation was executed.** Track B M3 gear budgets and real-player Dodge timing remain **`Estimated`**.

---

## 1. Locked M2.2 Racial Architecture & Global Guardrails (`DEC-01`–`DEC-09`, `P5-01`–`P5-06`)

1. **`races.yml` Stat & Resource Pipeline (`CONFIRMED`):**
   - `RaceModifierRegistry` applies racial `StatModifier` and `ResourceModifier` entries through `CharacterStats.calculate()`: `clamp((base + sumFlat) * max(0.0, 1.0 + sumPercent))`.
   - `StatConfig` base scaling (`DEC-01` `PROPOSED`): 8 rating stats `+2.0/lv`; **`CRIT` decoupled at `+0.10/lv`** (`G-12` fix — prevents Lv 50 `100%` CRIT saturation).
2. **Pre-Racial Hybrid Cost Scaling (`P5-06` + `#34` `PROPOSED`):**
   - **MP Skills (including `Elven Focus`, `Veil of Shadow`, `Celestial Blessing`):**
     $$\text{MP\_cost}(L) = \text{round}\Big(\text{baseCost} \times (1 + 0.030 \times (L - 1)) + 0.020 \times \max(0,\; \text{BaseClassMaxMP}(L) - 220)\Big)$$
     *Critical `#34` Guardrail:* Uses **pre-racial `BaseClassMaxMP`** (excluding `High Elf +5% MaxMP`) so `High Elf` is never taxed on its own racial bonus.
   - **STA Skills (including `Human Resolve`, `Mountain Stance`, `Dragon Roar`, `Predator Instinct`):**
     $$\text{STA\_cost}(L) = \text{round}\Big(\text{baseCost} \times (1 + 0.015 \times (L - 1))\Big)$$
     *(Soulslike Dodge remains fixed at `25.0 STA`, or `22.5 STA` for `Umbrakin` Option B.)*
3. **Damage & Healing Scaling (`DEC-02`, `P5-05` `PROPOSED`):**
   - Offensive Skill Base: $B_{\text{skill}}(L) = \text{baseB} \times (1 + 0.050 \times (L - 1))$.
   - Poise Damage Base: $\text{Poise}(L) = \text{basePoise} \times (1 + 0.030 \times (L - 1))$.
   - Healing/Shield Scaling: $B_{\text{heal}}(L) = \text{baseB} \times (1 + 0.030 \times (L - 1))$ (`Celestial Blessing` scales directly off `5% MaxHP + 0.70 × WIS`).
4. **Global Caps & Anti-Exploit Guardrails (`DEC-05`, `DEC-08`, `G-01`–`G-15`):**
   - **Hotbar Slot 6 Protection (`G-01`):** Bound to Hotbar index `5` (UI Slot 6), unlocked immediately after Race selection (active even during Floor 1 Tutorial before Class selection). Protected via `ashenrpg:protected` / `ashenrpg:skill_icon` PDC tags and Paper 1.21.4 `UseCooldownComponent` (`setCooldownGroup`) to prevent `ENDER_PEARL` / `IRON_SWORD` / `BLAZE_POWDER` material collisions.
   - **Multiplicative Buff-DR Cap (`G-07`):** `65%` Non-Ult / `75%` Ult (`1 - Π(1 - DR_i)`), paired with hyperbolic Armor `C(DEF/RES) = max(0.20, 150 / (150 + Stat_eff))` and combined floor `C × BuffDR >= 0.12`.
   - **Unified Shield Pool Cap (`G-09`):** Hard ceiling **`45% Max HP`** across all active Absorb Shields (no `Unbreakable 100%` override). Same-source recasts refresh/overwrite via `max(oldRemaining, newAmount)`.
   - **Global CDR Cap (`G-06`):** Multiplicative CDR capped at **`35%` max reduction** (`>= 65%` of base cooldown), absolute skill floor `>= 1.5s`.
   - **CC & Movement Floor (`G-10`):** `HARD_CC + ROOT` share one `12s` DR bucket (`100% -> 50% -> 25% -> Immune 3s`). Slows take **strongest only** (non-additive), capped `<= 50%` (and `<= 30%` on Bosses). Ground walk speed enforces a `>= 40%` floor; Dodge dash velocity is decoupled from racial move-speed modifiers (`Dwarf -3%`, `Beastfolk +4%`).
   - **Monotonic Timing & Relog Persistence (`G-04`, `G-14`):** All Slot 6 cooldowns and buff durations run on `CombatClock` (`System.nanoTime()`). Unexpired cooldowns persist in RAM across `PlayerQuitEvent` (Schema v2 compatible).

---

## 2. Synchronized 7-Race & Slot 6 Reference Table (V2 Tuned)

*(Exact parity with `skill_balance_calculated.csv` V2 and `balance_model.py` V2.)*

| Race (`CONFIRMED`) | Home Floor (`CONFIRMED`) | Final Passive Modifiers (`CONFIRMED` / `PROPOSED`) | Slot 6 Skill (`CONFIRMED`) | Base Cost & CD (`PROPOSED`) | Scaled Cost (`Lv5 / Lv25 / Lv50`) | Cast / Dur | Final V2 Mechanical Summary |
|---|---|---|---|---:|---:|---|---|
| **Human** (`human`) | F1 `Valthera` (Lv 1–8) | `+3% DEF, CRIT, RES` (`races.yml` `PENDING_OWNER`); **0 penalties** | `Human Resolve` | `12 STA`, `24.0s` (`0.25s` μGCD) | `13 / 16 / 21 STA` | `0s` / `5.0s` | `+8%` outgoing RPG DMG (`D_mod` additive bucket); snapshots at cast commit. |
| **High Elf** (`high_elf`) | F2 `Sylvaris` (Lv 9–16) | `+5% Max MP, -2% Max HP` (`CONFIRMED`) | `Elven Focus` | `10 MP`, `22.0s` (`0.25s` μGCD) | `11 / 21 / 34 MP` *(Arc)* | `0s` / `8.0s` win | `-15%` next Slot 2–5/7 skill CD (**Slot 7 Ult capped `-4.0s` max**); CD starts on consume/`8s` expiry; `35%` global CDR cap. |
| **Dwarf** (`dwarf`) | F3 `Khaz Drumm` (Lv 17–23) | `+5% DEF` (`CONFIRMED`), `-3% Move Speed` (`PROPOSED`) | `Mountain Stance` | `15 STA`, `25.0s` (`0.25s` μGCD) | `16 / 20 / 26 STA` | `0s` / `4.0s` | `-20%` incoming DMG (multiplicative, `65%/75%` cap). **No KB immunity** (preserves Vanguard identity). |
| **Drakari** (`drakari`) | F4 `Drak'Thar` (Lv 24–30) | `+4% Fire DMG`, `+3% Frost DMG taken` (`PROPOSED`) | `Dragon Roar` | `15 STA`, `24.0s` (`0.50s` GCD) | `16 / 20 / 26 STA` | `0.35s` / `3.0s` | `5.0m` Fire AoE: `B=14.0, M=1.15`, `S=max(STR,INT,DEX,WIS)`, `18` Poise, `-25%` Slow `3.0s`; no `Thermal Shatter`. |
| **Beastfolk** (`beastfolk`) | F5 `Fenrir` (Lv 31–37) | `-2% DEF` (`CONFIRMED`), `+4% Move Speed` (`PROPOSED`) | `Predator Instinct` | `14 STA`, `25.0s` (`0.25s` μGCD) | `15 / 19 / 24 STA` | `0s` / `6.0s` | `+12.0` **FLAT** `CRIT` (`StatModifierSource.BUFF`, clamped `<= 100.0%`). |
| **Umbrakin** (`umbrakin`) | F6 `Noctharis` (Lv 38–45) | **`-10%` Dodge STA (`22.5` vs `25.0`)** *(Opt B Primary)*; `-3%` active Healing Received | `Veil of Shadow` | `15 MP`, `28.0s` (`0.25s` μGCD) | `17 / 30 / 47 MP` *(Arc)* | `0s` / `3.0s` | `3.0s` Stealth (`0` ambush DMG); breaks on cast-start/`Dodge`/`Shadow Step`/`Hunter Trap`/attack/hit; **0 Boss reset**. |
| **Seraphim** (`seraphim`) | F7 `Aurelion` (Lv 46–50+) | `+4% RES` (`CONFIRMED`), `-0.03 CRIT DMG Mult` (`1.50x->1.47x`) | `Celestial Blessing` | `15 MP`, `30.0s` (`0.50s` GCD) | `17 / 30 / 47 MP` *(Arc)* | `0s` / `5.0s` | Shield **`5% MaxHP + 0.70×WIS`** (`45%` cap): `100%` Self (Solo) / `100%` Self + `50%` × up to `2` lowest-HP% allies (`10m`); `15s` lockout. |

---

## 3. Detailed Revised Specifications by Race

### 3.1. Human (`human`) — Floor 1: `Valthera` (Lv 1–8)
- **Passive (`PENDING_OWNER`):** Keeps `races.yml` `+3% DEF, CRIT, RES` (`0.03` percent) with **zero negative drawbacks**.
  - *Quantitative Verification (`Calculated`):* Without needing flat CRIT changes, Human ranks `#2` Early Arcanist (`101.92`), `#4` Early Ranger (`99.56`), `#3` Early Warden (`100.54`), and stays between `99.07` and `101.45 RPI` across Track A & Track B!
  - *Escalated `PENDING_OWNER` Option (`NUM R-02`):* Documented `+1.5` flat `CRIT` (instead of `+3%` CRIT) as an optional Owner tweak if stronger Lv 1 CRIT visibility is desired (adds `+0.12` to `+1.15 RPI`; unnecessary for parity).
- **Slot 6 – `Human Resolve` (`IRON_SWORD`):** `12 STA` (`13/16/21`), `24.0s` CD, Instant (`0.25s` micro-GCD), `5.0s` duration. Grants `+8%` outgoing RPG damage (`D_mod` additive bucket, snapshots at cast completion, excludes healing/shields/True damage).
- **Counterplay & Class Fit:** Visible golden determination aura during `5.0s` window. Strong across all 4 classes (`A` on Vanguard/Arcanist/Ranger, `A Solo / B Party` on Warden).

### 3.2. High Elf (`high_elf`) — Floor 2: `Sylvaris` (Lv 9–16)
- **Passive (`CONFIRMED`):** `+5% Max MP`, `-2% Max HP` (`races.yml`). Under `#34`, `MP_cost(L)` uses pre-racial `BaseClassMaxMP`, ensuring High Elf keeps a true `+5%` net MP pool advantage.
- **Slot 6 – `Elven Focus` (`AMETHYST_SHARD`):** `10 MP` (`11/21/34` Arcanist), `22.0s` CD, Instant (`0.25s` micro-GCD), `8.0s` ready window.
  - **Execution & Anti-Loop Rules (`G-06`):** Consumed atomically at **cast completion** of the next Slot 2–5 Class Skill or Slot 7 Ultimate (never wasted on Dodge-cancelled windups or Poise-break fizzles; excludes Slot 1, Dodge, and self). **`22.0s` cooldown starts only upon consumption or `8.0s` expiry** (blocking pre-pull double-dipping).
  - **Ultimate Cap & Global CDR:** Reduces target cooldown by `15%`, capped at **`-4.0s` max on Slot 7 Ultimates** (e.g. `60s -> 56.0s`, `50s -> 46.0s`), floored at `>= 1.5s`, and bounded by **`35%` max global multiplicative CDR**.
- **Quantitative Verification (`Calculated`):** Finishes 30s Early/Mid Arcanist rotation with `5.0% / 4.7%` MP remaining (vs Human `0.0%`). *Note (`#37`):* Lv 5 spam `T_OOM` sits at `10.2–10.9s` solely from casting `Elven Focus` faster in the first 10s; Mid/Late `T_OOM` passes cleanly at `16.3s` (Arcanist) / `20.9–21.4s` (Warden). Also cleared `Vanguard Iron Wall 22 MP` minority check (`High Elf Vanguard` ranks `#6` at `98.8–99.2 RPI`, zero dominance).

### 3.3. Dwarf (`dwarf`) — Floor 3: `Khaz Drumm` (Lv 17–23)
- **Passive (`CONFIRMED` + `PROPOSED`):** `+5% DEF` (`races.yml`) and **`-3.0%` Ground Movement Speed** (`Attribute.MOVEMENT_SPEED` `MULTIPLY_SCALAR_1 = -0.03`). Decoupled from Dodge dash velocity/`0.40s` i-frames; obeys `>= 40%` movement speed floor under enemy slows and windups.
- **Slot 6 – `Mountain Stance` (`ANVIL`):** `15 STA` (`16/20/26`), `25.0s` CD, Instant (`0.25s` micro-GCD), `4.0s` duration. Reduces all incoming RPG damage by **`-20%`** (multiplicative, obeying `65%` Non-Ult / `75%` Ult Buff-DR cap and `0.12` combined floor).
  - *Phase 3 Class-Identity Ruling:* **Knockback Immunity removed** from `Mountain Stance` (reserved for `Vanguard Iron Wall` / `Unbreakable` & `Warden Divine Sanctuary`).
- **Quantitative Verification (`Calculated`):** `Dwarf Vanguard` reaches `61.0%` peak Non-Ult / `74.6%` peak Ult DR (strictly `< 65%` / `< 75%` caps) and leads physical EHP (`3,678.9` Track A / `10,226.3` Track B Late) while ranking `#4–#5` overall (`99.37–99.84 RPI`) due to lower offense and `-3%` speed—textbook balanced Tank specialization.

### 3.4. Drakari (`drakari`) — Floor 4: `Drak'Thar` (Lv 24–30)
- **Passive (`PROPOSED`):** `+4.0%` (`×1.04`) outgoing `ElementType.FIRE` damage; `+3.0%` (`×1.03`) incoming `ElementType.FROST` damage taken in `DamageCalculator`.
- **Slot 6 – `Dragon Roar` (`BLAZE_POWDER`):** `15 STA` (`16/20/26`), `24.0s` CD, `0.35s` windup (`-30%` self-slow during windup), `5.0m` radius PBAoE (up to 8 targets, `CombatTargetFilter` PvE-safe).
  - **Scaling & Parameters (`V2 Locked`):** `ElementType.FIRE` (gains Drakari `+4%` across all 4 classes!), **Adaptive `S = max(STR, INT, DEX, WIS)`**, `B = 14.0` (`16.8 / 30.8 / 48.3` at Lv 5/25/50), `M = 1.15`, `Poise = 18.0` (`20.2 / 31.0 / 44.5` at Lv 5/25/50), and **`-25%` Slow for `3.0s`** (non-additive with `Frost Nova` Chill; `<= 30%` Boss Slow cap).
  - **Arcanist Guardrail:** Explicitly **excluded** from detonating or triggering `Arcanist Thermal Shatter` (`Frost Nova` → `Flame Burst`).
- **Quantitative Verification (`Calculated`) & `OPT-02` Owner Note:**
  - `S = max(STR, INT, DEX, WIS)` resolved the Phase 2 Ranger/Warden scaling trap completely (`Late Ranger` `101.67 RPI`, `Late Warden` `100.78 RPI`, `Late Arcanist` `103.61 RPI`).
  - *`OPT-02` (`PENDING_OWNER`):* Because `Dragon Roar` is the sole direct-damage Slot 6 skill, `Early Track A Arcanist` has `8.15%` RPI spread (only `1/24` cell above `7.0%`). If Owner desires strict `24/24 <= 7%`, micro-trimming `Dragon Roar` to `B = 11.0, M = 1.05` resolves it cleanly without changing mechanics.

### 3.5. Beastfolk (`beastfolk`) — Floor 5: `Fenrir` (Lv 31–37)
- **Passive (`CONFIRMED` + `PROPOSED`):** `-2% DEF` (`races.yml`) and **`+4.0%` Ground Movement Speed** (`Attribute.MOVEMENT_SPEED` `+0.04`, decoupled from Dodge dash velocity).
- **Slot 6 – `Predator Instinct` (`RABBIT_FOOT`):** `14 STA` (`15/19/24`), `25.0s` CD, Instant (`0.25s` micro-GCD), `6.0s` duration. Applies **`+12.0` FLAT `CRIT`** (`ModifierOperation.FLAT` via `StatModifierSource.BUFF`, clamped at `100.0%`).
  - *Notes:* Because `Ranger crit` is pure flat (`+6.0`, `percent: 0.0`), `Predator Instinct` adds an exact `+12.0%` CRIT chance without compounding. Healing and DoT ticks cannot crit (`DEC-02`), so `Beastfolk Warden` uses `Predator Instinct` purely for Slot 1 / `Purifying Wave` damage bursts and high-mobility kiting/triage.
- **Quantitative Verification (`Calculated`):** Under `P5-03` (`Rapid Volley 5×(6.5, 0.72)`, `Rain of Arrows 7×(9.5, 0.80)`), `Beastfolk Ranger` `5/5` point-blank `B5Ult` hits `83.5% <= 85%` EHP at Late Track A (`PASS`) with zero `Deadeye Rhythm` (`2.0s` ICD) multi-proc abuse.

### 3.6. Umbrakin (`umbrakin`) — Floor 6: `Noctharis` (Lv 38–45)
- **Passive (`DEC-07` `PROPOSED` Primary + `PENDING_OWNER` Alternative):**
  - **Council Primary — Option B (Zero-RNG Soulslike):** **`-10%` Dodge STA Cost (`22.5 STA` vs `25.0 STA`)** while keeping `0.40s` i-frames and `1.20s` base / `1.10s` AGI-floor Dodge CD strictly identical. Eliminates tank-skewed passive RNG (`Calculated` in V1/V2: Option A adds `+1.31–1.35 RPI` to Vanguard vs `-0.03` to Ranger, whereas Option B stays balanced at `99.0–101.6 RPI`!).
  - **Alternative (`PENDING_OWNER`):** **Option A (`+4.0%` Passive Evasion)** against direct non-True/non-Wipe hits (excluded from DoTs/environmental/Boss wipes; `<= 15%` global cap).
  - **Drawback (`CONFIRMED`):** **`-3.0%` (`×0.97`) Active Healing Received** across all healing skills, HoTs, potions, and active HP regen (Absorb Shields unaffected).
- **Slot 6 – `Veil of Shadow` (`ENDER_PEARL`):** `15 MP` (`17/30/47` Arcanist), `28.0s` CD, Instant (`0.25s` micro-GCD), `3.0s` duration.
  - **Anti-Exploit Rules (`G-08`):** **Zero `+15%` Ambush Bonus Damage.** Grants `INVISIBILITY` + hidden held/armor visuals (`0` i-frames: AoE/DoTs still damage and reveal). **Breaks immediately** on: starting any skill windup, `Dodge`, `Shadow Step`, `Hunter Trap`, Slot 1 attack, or taking direct hit damage. In Solo/Party Boss encounters, triggers `1.5s` "lost-sight/last-known-spot" targeting **without clearing Boss encounter state or resetting Boss HP**. Protected via `UseCooldownComponent` (`setCooldownGroup`) so Slots 8–9 Ender Pearls never collide.

### 3.7. Seraphim (`seraphim`) — Floor 7: `Aurelion` (Lv 46–50+)
- **Passive (`CONFIRMED` + `PROPOSED`):** `+4% RES` (`races.yml`) and **`-0.03` Crit Damage Multiplier** (`1.50x -> 1.47x`, floored `>= 1.10x`, unaffected by non-crit heals/shields).
- **Slot 6 – `Celestial Blessing` (`FEATHER`):** `15 MP` (`17/30/47` Arcanist), **`30.0s` CD**, Instant (`0.50s` GCD), `5.0s` shield duration.
  - **V2 Formula (`P5-04` + `#35`):** $\text{Shield} = \mathbf{5\% \text{ Caster MaxHP} + 0.70 \times \text{WIS}}$ (`30.2 / 81.4 / 145.4` at Lv 5/25/50 Warden), obeying the unified **`45% Max HP` Shield Cap**.
  - **Solo vs Party Fallback (`G-09`, `G-15`):**
    - **M2.2 Solo / Pre-`PartyManager` Mode:** Applies **`100%` shield to Caster (`Self`)** (no `1.25x` solo bolster). Never shields neutral/hostile non-party players.
    - **M6 `PartyManager` Mode:** Applies **`100%` shield to Caster + `50%` shield to up to `2` lowest-HP% party allies within `10.0m`** (honoring `MASTER_BLUEPRINT.md` L1183 party priority).
  - **Anti-Chain Lockout (`G-09`):** Recipients gain **`15.0s` `Celestial Grace` debuff**, blocking repeated `Celestial Blessing` shields from multiple Seraphim in a 5-player party.
- **Quantitative Verification (`Calculated`):** Cured the Phase 4 V1 `G1` outlier completely: Vanguard `RPI` spread dropped from `13.08% -> 3.98%–4.69%` (`PASS`), and Warden `RPI` spread dropped from `8.53% -> 1.95%–3.88%` (`PASS`, Party HPS spread down from `37.8% -> 6.2–9.9%`, Late `7.97%` `PASS`)!

---

## 4. Revised 28 Class × Race Quantitative Evaluation (`balance_28_combos.csv` V2)

All values below are **`Calculated`** from `balance_28_combos.csv` V2 (`TrackA_Naked` Early/Late & `TrackB_M3Est` Late). Every class achieves tight `RPI` parity (`<= 6.38%` across `23/24` cells; `1.95%–5.26%` across Vanguard/Ranger/Warden) with **zero mandatory race** and **zero dead combination**.

### 4.1. V2 Parity Summary Across All 4 Classes (`G1`)

| Class | Track A Early `RPI` Spread (`#1` / `#7`) | Track A Mid `RPI` Spread (`#1` / `#7`) | Track A Late `RPI` Spread (`#1` / `#7`) | Track B Late `RPI` Spread (`#1` / `#7`) | Parity Verdict |
|---|---:|---:|---:|---:|---|
| **Vanguard** | **`4.00%`** (`ser` 102.6 / `bea` 98.6) | **`4.69%`** (`ser` 103.0 / `bea` 98.3) | **`4.67%`** (`ser` 102.8 / `bea` 98.1) | **`3.98%`** (`ser` 102.0 / `bea` 98.0) | **`PASS`** |
| **Arcanist** | `8.15%` (`dra` 103.5 / `ser` 95.3) | **`6.38%`** (`dra` 103.6 / `he` 97.3) | **`6.24%`** (`dra` 103.6 / `he` 97.4) | **`4.18%`** (`dra` 102.7 / `he` 98.5) | **`PASS` (5/6)** / `OPT-02` Early |
| **Ranger** | **`5.17%`** (`dra` 101.9 / `dwa` 96.7) | **`5.26%`** (`dra` 102.2 / `dwa` 96.9) | **`3.51%`** (`dra` 101.7 / `bea` 98.2) | **`3.82%`** (`dra` 102.0 / `ser` 98.2) | **`PASS`** |
| **Warden** | **`3.23%`** (`ser` 100.9 / `he` 97.7) | **`3.60%`** (`ser` 102.3 / `he` 98.7) | **`3.14%`** (`ser` 101.9 / `he` 98.8) | **`3.44%`** (`ser` 102.2 / `he` 98.8) | **`PASS`** |

### 4.2. Full 28-Combo Role & Endgame `RPI` Assessment (`Track A Late` / `Track B Late`)

| Race \ Class | **Vanguard** (`STR, VIT, DEF`) | **Arcanist** (`INT, WIS`) | **Ranger** (`DEX, AGI, CRIT`) | **Warden** (`WIS, VIT, RES`) |
|---|---|---|---|---|
| **Human** | **A** (`99.7 / 100.0`) Balanced Bruiser; reliable `Resolve` threat & zero downside | **A** (`101.3 / 101.5`) All-Element Mage; `#2` Track A & Track B | **A** (`99.6 / 101.4`) `#2` Track B; stable CRIT/DEF/RES + `Resolve` burst | **A Solo / B Party** (`100.0 / 100.1`) Solves solo clear; neutral in M6 raids |
| **High Elf** | **B** (`99.0 / 99.2`) CDR Tank (`Unbreakable` `-4s`); `22 MP Iron Wall` safe | **S/A** (`97.4 / 98.5`) `+5% MP` weave longevity + faster `Meteor`/`Nova` | **B** (`100.6 / 98.3`) Tempo/Trap Ranger (`Rain` `-4s` / `Trap` `-15%`) | **S** (`98.8 / 98.8`) Mana-sustain healer (`Divine Sanctuary` `-4s`) |
| **Dwarf** | **S** (`99.4 / 99.8`) Physical Main-Tank (`3,679 / 10,226` active PhysEHP) | **B** (`99.3 / 99.1`) Durable Battlemage (`Mountain Stance` vs melee dive) | **B** (`98.5 / 99.8`) Turret Archer (`-3%` speed offset by `Shadow Step`) | **A** (`100.0 / 100.1`) Frontline Cleric (`#3` RPI; covers PhysDEF gap) |
| **Drakari** | **A** (`101.2 / 101.2`) `#2` AoE Bruiser (`Dragon Roar` scales `STR`, Fire) | **S** (`103.6 / 102.7`) `#1` Pyromancer (`+4%` Fire on `Flame`/`Meteor`/`Roar`) | **A/B** (`101.7 / 102.0`) `#1` Skirmish Ranger (`DEX`-scaled AoE peel + Slow) | **B** (`100.8 / 100.7`) `#2` Battle Support (`WIS`-scaled AoE clear + peel) |
| **Beastfolk** | **A/B** (`98.1 / 98.0`) Mobile Crit-Bruiser; fast gap-close, `-2%` DEF trade | **A** (`100.1 / 99.7`) Kite/Crit Mage (`+4%` speed spacing + `+12` CRIT) | **S** (`98.2 / 100.0`) Classic Hunter (kiting + `Rapid Volley`/`Rain` crit bursts) | **B** (`99.3 / 99.2`) Mobile Field Medic (`+4%` speed triage; no crit heals) |
| **Umbrakin** | **B** (`99.9 / 99.8`) Dodge-efficient Off-Tank (`22.5 STA`); `-3%` heal trade | **A** (`100.2 / 99.8`) Phantom Mage (`22.5 STA` Dodge + `Arcane Shield` ignores `-3%` heal) | **S** (`101.2 / 100.4`) `#2/#3` Assassin Sniper (`Veil` disengage + `22.5 STA` Dodge) | **C** (`99.2 / 99.0`) Shadow Cleric (`-3%` self-heal & aggro-drop friction, viable via shields) |
| **Seraphim** | **S/A** (`102.8 / 102.0`) `#1` Anti-Magic Tank (`+4% RES` + `WIS/HP` ward) | **A** (`98.1 / 98.7`) Ward Mage (`+4% RES` + double shield safety) | **C** (`100.2 / 98.2`) Sentinel Ranger (tanky vs mages, `-0.03` CRIT DMG trade) | **S** (`101.9 / 102.2`) `#1` Celestial Support (`+4% RES` + prioritized party shield) |

> **Why `Umbrakin Warden` and `Seraphim Ranger` (`C` Role-Friction Pairs) Remain Viable:** In `balance_28_combos.csv` V2, `Umbrakin Warden` scores `99.21 / 99.03 RPI` and `Seraphim Ranger` scores `100.24 / 98.19 RPI` (`Calculated`)—both within `~2%` of the class mean. Their `C` tag reflects thematic/stat friction (`-3%` healing / party aggro drop on a healer; `-0.03` crit mult on a CRIT class), **not** mathematical unplayability.

---

## 5. Escalated `PENDING_OWNER` Decisions (Race Scope)

1. **`Umbrakin +4% Né tránh`:** Council recommends **Option B (`-10%` Dodge STA = `22.5` vs `25.0 STA`, zero RNG)** over **Option A (`+4%` Passive Evasion on non-True/non-Wipe hits)**, as validated by V1/V2 RPI parity.
2. **`Human` `+3% chỉ số phụ` (`races.yml`):** Confirm `def: 0.03, crit: 0.03, res: 0.03` (`percent`) as final, or choose `NUM R-02` (`+1.5` flat `CRIT` instead of `+3%` CRIT).
3. **`OPT-02` (`Drakari Dragon Roar` Micro-Trim):** Confirm keeping `B=14.0, M=1.15` (Early Arcanist `RPI 8.15%`, Late `6.24%` `PASS`) vs trimming to `B=11.0, M=1.05` for strict `24/24` Early `RPI <= 7%`.
4. **`Elven Focus` Slot 7 Eligibility:** Confirm allowing Slot 7 Ultimates with `-4.0s` max reduction cap (recommended) vs restricting strictly to Slots 2–5.
5. **PvP Scope:** Confirm M2.2 is strictly PvE (`pvp-enabled: false`); `Veil of Shadow` PvP smoke-trail visibility and `Celestial Blessing` PvP boundaries defer to dedicated PvP milestone.
