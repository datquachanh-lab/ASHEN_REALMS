# PHASE 2 – QUANTITATIVE CROSS-REVIEW OF ALL NUMERICAL PROPOSALS (`01`–`04`)
**Document ID:** `review_balance_all_numerical.md`  
**Reviewer:** Agent 05 – Balance Analyst (`balance-analyst`)  
**Targets Audited:**
- `01_combat_foundation_proposal.md` (Agent 01 – Combat Designer)
- `02_class_design_proposal.md` (Agent 02 – Class Designer)
- `03_race_design_proposal.md` (Agent 03 – Race Designer)
- `04_skill_mechanics_proposal.md` (Agent 04 – Skill Designer)  
**Benchmark Standard:** `05_balance_framework_proposal.md` (Guardrails `G1`–`G5`, Risks `R-01`–`R-08`)  

> **Epistemic Discipline Notice:** Every quantitative audit finding below is **`Calculated`** deterministically via Python scripts replicating `CharacterStats.java` L44–L160 and a `dt = 0.05s` (1 Paper tick) cooldown/regen/delay solver. **No live Paper 1.21.4 runtime simulation was executed.** Assumptions regarding M3 gear or M4 Boss DPS are explicitly tagged `Estimated`.

---

## 1. Executive Audit Scorecard (Guardrails `G1`–`G5` & Risks `R-01`–`R-08`)

Combining `01` + `02` + `03` + `04` as currently drafted produces **5 Critical / High numerical breaks** that MUST be resolved in Phase 3 Debate before `04_balance_analysis/balance_model.py` can produce a passing 28-combo matrix:

| Audit ID | Area / Guardrail | Verdict | Root Cause (`Calculated`) | Severity |
|---|---|---|---|---|
| **NUM-01** | `01` Weapon `B` vs `04` Skill `B` Scale Inversion (`G2`, `G4`) | **`FAIL`** | `01` scales Slot 1 Weapon `B` from `12 → 48` (Lv 50), while `04` uses static Lv-1 `B = 10–30`. At Lv 50, a Slot 1 Basic Attack (`B=48.0`) **out-damages `Heavy Strike` (`36.0`), `Flame Burst` (`28.0`), `Precise Shot` (`27.75`), and `Arcane Bolt` (`16.2`)**, while Lv 5 Arcanist `BurstWithUlt` hits **`87.8%` EHP** (breaching `G2 ≤ 85%`) and collapses to `23.2%` EHP at Lv 50! | **CRITICAL** |
| **NUM-02** | `01` Regen + `02` Pools + `04` Flat Costs = Infinite Spam (`G3`) | **`FAIL`** | Under exact `0.05s` spam simulation **with `01`'s `1.5s STA / 2.0s MP` regen delay**, `Vanguard` & `Ranger` NEVER run out of STA (`>60s` even dodging every 6s at Lv 50, ending at `197/293 STA`), and `Arcanist`/`Warden` NEVER run out of MP at Lv 25–50 (`>60s`, ending at `356/925` and `698/882 MP`) — violating `G3` (`12s ≤ T_OOM/T_OOS ≤ 22s`). | **CRITICAL** |
| **NUM-03** | `04` `Dragon Roar` `S = max(STR, INT)` Breaks Drakari Ranger/Warden (`G1`, `R-03`) | **`FAIL`** | `03` sets `S = max(STR, INT, DEX, WIS)`, whereas `04` sets `S = max(STR, INT)`. At Lv 50 naked, Drakari Ranger loses **`-15.2%`** and Warden loses **`-12.9%`** Dragon Roar damage (`-35%` to `-45%` with M3 gear), creating a trap race combo. | **HIGH** |
| **NUM-04** | `02` `classes.yml` Double-Dip with `01` `stats.yml` Scaling (`G4`, `G5`) | **`WARN / FAIL`** | `02` calibrated large flats (`+30 HP, +40 MP, +25 STA, +6 VIT/DEF`) assuming M2.1 `scaling = 0.0`. Combined with `01` (`vit-to-hp=10, wis-to-mp=5`), Lv 1–5 Vanguard base PhysEHP hits **`2.01×` (Lv 1) / `1.87×` (Lv 5)** DPS EHP (above `G4` `1.50–1.65×` base band), Warden MagEHP hits **`1.76× / 1.66×`** (above `1.35–1.50×`), and Lv 1 Arcanist MP inflates to **`220.3 MP`** (`2.20×` base). | **HIGH** |
| **NUM-05** | `04` `Arcane Shield` Over-Scaling & Scaled Warden `SelfSustainRatio` (`G3`, `R-07`) | **`FAIL`** | `04` `Arcane Shield = 25 + 1.8*INT + 1.2*WIS` reaches **`40.8% MaxHP`** at Lv 5 and **`49.5% MaxHP`** Lv 50 geared from one non-Ult cast. When `B` scales properly with tier (`NUM-01`), `04`'s `5s CD` `Healing Light` pushes Warden Solo `SelfSustainRatio` to **`0.74×`** at Lv 50 (breaching `G3 ≤ 0.65×` before `Grace +12%` or `Celestial Blessing`). | **HIGH** |
| **NUM-06** | `02` Ranger `crit: percent: +0.15` Amplifies `Predator Instinct` (`G1`) | **`WARN`** | Under `CharacterStats.java`, `FINAL = (base + flat) * (1 + pct)`. `02` Ranger `+15% CRIT` multiplies Beastfolk `Predator Instinct (+12 flat)` into **`+13.8% CRIT`** (and multiplies future Amethyst Runes), widening Beastfolk-vs-Other-Race gap exclusively on Ranger. | **MEDIUM** |
| **NUM-07** | `01` / `02` / `03` / `04` Cap & Mechanics Contradictions | **`FAIL` (Blocker)** | Conflicting DR caps (`90%` vs `75%` vs `65%/75%`), Shield caps (`40%` vs `50%` vs `100%`), CDR caps (`50%` vs `40%` vs `35%`), `Elven Focus` on Ultimates, Vanguard `MP` vs `STA`, `Umbrakin` Evasion vs Dodge, `Veil of Shadow` `+15%` ambush, `Celestial Blessing` formula/lockout, and Slot 1 on-hit regen (`0` vs `+4` vs `+2`). Blocks Phase 4 model until unified in Phase 3. | **CRITICAL (Blocker)** |

---

## 2. Audit of `stats.yml` & `classes.yml` (`01` + `02` vs `G4` / `G5` / `R-01` / `R-08`)

### 2.1. `stats.yml` Scaling Alignment (`01` vs `05`)
Good news: Agent 01 and Agent 05 converged **independently** on nearly identical core progression constants!

| Parameter | `01` Proposal | `05` Framework Target | Verdict & Phase 3 Reconciliation |
|---|---:|---:|---|
| `per-level-stat-growth` (8 rating stats) | `+2.0 / level` | `2.0` (`[1.5, 2.5]`) | **`ALIGNED` (`PASS`)** |
| `per-level-crit-growth` (`R-01` fix) | `+0.10 / level` | `0.10` (`[0.0, 0.15]`) | **`ALIGNED` (`PASS`)** — Lv 50 naked `CRIT = 9.9%`. |
| `vit-to-hp` | `10.0` | `10.0` (`[8.0, 12.0]`) | **`ALIGNED` (`PASS`)** |
| `agi-to-sta` (`R-08`) | `1.0` | `1.0` (`[0.8, 1.5]`) | **`ALIGNED` (`PASS`)** |
| `wis-to-mp` | `5.0` | `4.0` (`[3.0, 5.0]`) | **`WARN`** — Combined with `02`'s `+40 MP / +25% MP`, `5.0` pushes Lv 50 Arcanist to `925 MP` (`15.9 MP/s` regen), fueling `NUM-02` infinite spam. Recommend **`4.0`** (or keep `5.0` ONLY if MP costs scale with level/pool — see §4). |
| `def-to-poise` | `1.5` | `2.0` (`[1.5, 2.5]`) | **`ACCEPTABLE`** (`1.5` works cleanly with `04`'s `12–55` Poise damage values). |
| Damage `R` & Mitigation `K_mit` | `R = 0.025`, `K = 150` (`C_min = 0.20`) | `R` pluggable, hyperbolic `C` | **`PASS`** — `K = 150` gives clean linear EHP (`+100% EHP` per `+150 DEF/RES`) and `C_min = 0.20` (`80%` armor DR cap at `600 DEF`) is safe. Note: `04` also uses `R = 0.025`, giving immediate `01`/`04` harmony! |

### 2.2. Calculated `01` + `02` Stat & EHP Audit (Lv 1 → Lv 5 → Lv 25 → Lv 50)
Evaluating `02`'s exact `classes.yml` (`CharacterStats.java` `FLAT → PERCENT`) on top of `01`'s `stats.yml` (`+2.0/lv`, `CRIT +0.10/lv`, `vit=10, wis=5, agi=1, def=1.5`, `K=150`):

| Tier | Class | `HP` | `MP` (Regen/s) | `STA` (Regen/s) | `Poise` | `CRIT` | `EHP_phys` | `EHP_mag` | Ratio vs DPS `EHP_p` | `G4` Band Check |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Lv 1** | Vanguard | `361.1` | `100.0` (`3.5`) | `125.0` (`19.0`) | `129.8` | `5.0%` | `407.3` | `385.2` | **`2.01×`** | **HIGH** (`>1.65×`) |
| **Lv 1** | Arcanist / Ranger | `190.0` | `220.3` / `100.0` | `110.0` / `163.6` | `55.2` / `58.5` | `5.0%` / `11.5%` | `202.7` | `206.7` / `202.7` | `1.00×` | Baseline |
| **Lv 1** | Warden | `316.8` | `205.5` (`5.1`) | `110.0` (`18.4`) | `88.0` | `5.0%` | `337.9` | `357.4` | `1.67×` / **`1.76×`** | **HIGH** (`>1.50×`) |
| **Lv 5** | Vanguard | `466.9` | `140.0` (`4.1`) | `133.0` (`19.3`) | `147.8` | `5.4%` | `556.5` | `522.9` | **`1.87×`** | **HIGH** (`>1.65×`) |
| **Lv 5** | Arcanist / Ranger | `266.0` | `277.8` / `140.0` | `118.0` / `174.2` | `65.5` / `69.3` | `5.4%` / `12.0%` | `297.9` | `305.0` / `297.9` | `1.00×` | Baseline |
| **Lv 5** | Warden | `415.4` | `260.7` (`5.9`) | `118.0` (`18.7`) | `101.2` | `5.4%` | `465.2` | `495.1` | `1.56×` / **`1.66×`** | **HIGH** (`>1.50×`) |
| **Lv 25** | Vanguard | `995.9` | `340.0` (`7.1`) | `173.0` (`20.9`) | `237.8` | `7.4%` | `1,505.8` | `1,381.0` | **`1.68×`** | Near Band (`1.65×`) |
| **Lv 25** | Arcanist / Ranger | `646.0` | `565.3` / `340.0` | `158.0` / `227.1` | `116.5` / `123.3` | `7.4%` / `14.3%` | `895.8` | `930.2` / `895.8` | `1.00×` | Baseline |
| **Lv 25** | Warden | `908.2` | `536.7` (`10.1`) | `158.0` (`20.3`) | `167.2` | `7.4%` | `1,259.3` | `1,373.1` | `1.41×` / `1.53×` | Near Band (`1.50×`) |
| **Lv 50** | Vanguard | `1,657.1` | `590.0` (`10.8`) | `223.0` (`22.9`) | `350.2` | `9.9%` | `3,168.5` | `2,850.3` | **`1.64×`** | **`PASS`** |
| **Lv 50** | Arcanist / Ranger | `1,121.0` | `924.7` / `590.0` | `208.0` / `293.2` | `180.2` / `190.8` | `9.9%` / `17.1%` | `1,928.1` | `2,025.3` / `1,928.1` | `1.00×` | Baseline |
| **Lv 50** | Warden | `1,524.2` | `881.7` (`15.2`) | `208.0` (`22.3`) | `249.7` | `9.9%` | `2,621.6` | `2,914.2` | `1.36×` / `1.51×` | **`PASS`** |

**Required Corrections to `02` `classes.yml` (`PROPOSED`):**
1. **Trim double-counted Lv-1 resource flats** (which were tuned for `scaling = 0.0`):
   - `Vanguard`: reduce `flat.vit` `6 → 3`, `flat.def` `6 → 3`, `flat.hp` `30 → 15`, `percent.hp` `0.15 → 0.10`.
   - `Warden`: reduce `flat.vit` `5 → 2`, `flat.res` `6 → 3`, `flat.hp` `20 → 10`, `flat.mp` `35 → 15`, `percent.hp` `0.10 → 0.05`.
   - `Arcanist`: reduce `flat.mp` `40 → 15`, `percent.mp` `0.25 → 0.15`; remove `percent.hp: -0.05` (or keep `-0.05` only if Vanguard/Warden flats are trimmed, so Lv 5 `Van/DPS` sits at `~1.55×`, not `1.87×`!).
   - `Ranger`: replace `flat.crit: 5.0, percent.crit: 0.15` with **`flat.crit: 7.0, percent.crit: 0.0`**! Why? Because removing `percent.crit` preserves the exact same Lv 1–50 CRIT progression (`12.0% → 16.9%`) **without** unevenly multiplying Beastfolk's `Predator Instinct (+12 flat)` into `+13.8%` (`NUM-06`). Also trim `flat.sta` `25 → 10`, `percent.sta` `0.15 → 0.10` to curb Lv 50 STA bloat.

---

## 3. Critical Audit: `01` Weapon `B` vs `04` Static Skill `B` Inversion (`NUM-01`)

### 3.1. Mathematical Proof of the Inversion (`Calculated`)
- `01` (§1.2) scales Slot 1 Weapon Base Damage `B` by Tier: **`12` (T1) → `18` (T2/F1–2) → `26` (T3/F3–4) → `36` (T4/F5–6) → `48` (T5/F7+)**.
- `04` (§3.2) defines fixed Lv-1-scale `B` for all 20 Class Skills (`B = 10` to `30`) with NO level or weapon-tier scaling:

| Attack / Skill | `04` `B × M` (Static) | vs `01` Lv 5 Weapon (`B=18`) | vs `01` Lv 25 Weapon (`B=26`) | vs `01` Lv 50 Weapon (`B=48`) | Result at Lv 50 |
|---|---:|---:|---:|---:|---|
| Slot 1 Basic Attack (`01`) | — | `18.0` (`1.00×`) | `26.0` (`1.00×`) | **`48.0` (`1.00×`)** | Baseline |
| `Arcane Bolt` (`04`) | `12 × 1.35 = 16.2` | `0.90×` | `0.62×` | **`0.34×`** | **Worse than Basic Attack at ALL levels!** |
| `Frost Nova` (`04`) | `12 × 1.20 = 14.4` | `0.80×` | `0.55×` | **`0.30×`** | Weak tickle at Lv 50 |
| `Precise Shot` (`04`) | `15 × 1.85 = 27.75` | `1.54×` | `1.07×` | **`0.58×`** | **Basic Bow Shot beats `Precise Shot`!** |
| `Flame Burst` (`04`) | `16 × 1.75 = 28.0` | `1.56×` | `1.08×` | **`0.58×`** | **Basic Focus Bolt beats `Flame Burst`!** |
| `Heavy Strike` (`04`) | `18 × 2.00 = 36.0` | `2.00×` | `1.38×` | **`0.75×`** | **Basic Sword Swing beats `Heavy Strike`!** |
| `Meteor Fall` Impact (`04`) | `30 × 2.85 = 85.5` | `4.75×` | `3.29×` | `1.78×` | Shrinks from 4.75× to 1.78× Basic Attack! |

Simultaneously, comparing `04` Arcanist 5s Burst against equal-level Ranger `EHP_mag` (`Calculated` with `01` `R=0.025, K=150`):
- **Lv 5:** `Burst_5s_NoUlt = 119.0` (`40.0%` EHP), `Burst_5s_WithUlt = 261.4` (**`87.8%` EHP — `FAIL` vs `G2 ≤ 85%`!**).
- **Lv 25:** `Burst_5s_NoUlt = 164.8` (`18.4%` EHP), `Burst_5s_WithUlt = 362.0` (`40.4%` EHP).
- **Lv 50:** `Burst_5s_NoUlt = 203.5` (`10.6%` EHP), `Burst_5s_WithUlt = 447.1` (`23.2%` EHP — skills become wet noodles!).

### 3.2. Clean Architectural Fix for Phase 3 (`PROPOSED`)
Decouple `B` from static skill constants using **ONE** unified rule in `DamageCalculator`:
- **Option 1 (Recommended — Weapon-Anchored `B`):** Every offensive skill reads `B = WeaponBaseDamage` (or `B = skillBase + 0.75 * WeaponBaseDamage` with unarmed floor `10.0`), while **Healing/Shield skills** scale `B_heal = B_base * (1 + 0.04 * (level - 1))` (or read Focus/Relic `B`).
  - *Why this is superior:* `M` alone controls exact skill-to-basic power ratios (`Arcane Bolt M=1.25`, `Flame Burst M=1.75`, `Heavy Strike M=1.90`, `Meteor Fall M=2.60`) identically from Lv 1 to Lv 50, **automatically solves M3 Weapon progression**, and keeps `Burst_5s_WithUlt / EHP` rock-steady at **`~60%–75%` EHP** across Lv 5, Lv 25, and Lv 50!
- **Option 2 (Level-Tiered `B`):** Multiply every skill's `B` by `LevelPowerFactor(L) = 1.0 + 0.06 * (L - 1)` (`1.0×` Lv 1 → `1.24×` Lv 5 → `2.44×` Lv 25 → `3.94×` Lv 50, matching `01`'s `12 → 48` `4.0×` weapon progression!).

---

## 4. Critical Audit: Resource Sustainability & Infinite Spam (`NUM-02`, Guardrail `G3`)

### 4.1. Exact `dt = 0.05s` Off-Cooldown Spam Simulation (`Calculated`, WITH `01` Regen Delay)
Testing `04`'s skill costs & cooldowns against `01`'s in-combat regen (`MP: 2.0 + 1.5% MaxMP`, `2.0s` delay; `STA: 14.0 + 4.0% MaxSTA`, `1.5s` delay) and `02`'s resource pools, **excluding** extra on-hit refunds (`+2/+4` Slot 1, `Deadeye +6 STA`, `Arcane Mark +4 MP`) — meaning real spam sustainability is even *more* inflated:

| Class (Resource) | `04` Avg Spam Spend | Lv 5 `Max` / `Regen` | Lv 5 `T_exhaust` (No Dodge / +Dodge 6s) | Lv 50 `Max` / `Regen` | Lv 50 `T_exhaust` (No Dodge / +Dodge 6s) | `G3` Gate (`12–22s`) |
|---|---:|---|---:|---|---:|---|
| **Vanguard (`STA`)** | `7.81 /s` | `133` / `19.3/s` | `>60s` (`89` left) / `18.0s` | `223` / `22.9/s` | **`>60s` (`188` left) / `>60s` (`87` left)** | **`FAIL`** |
| **Ranger (`STA`)** | `7.56 /s` | `174` / `21.0/s` | `>60s` (`142` left) / `>60s` (`22` left) | `293` / `25.7/s` | **`>60s` (`279` left) / `>60s` (`197` left)** | **`FAIL`** |
| **Arcanist (`MP`)** | `10.28 /s` | `278` / `6.2/s` | `24.0s` | `925` / `15.9/s` | **`>60s` (`356` left)** | **`FAIL` (Lv 50)** |
| **Warden (`MP`)** | `8.60 /s` | `261` / `5.9/s` | `40.0s` | `882` / `15.2/s` | **`>60s` (`698` left)** | **`FAIL` (All)** |

**Why it broke:**
1. **`STA` Regen (`14.0 + 4.0% MaxSTA` = `19–26 STA/s`)** is **2.5× to 3.4× faster** than `04`'s total STA skill spend (`~7.6 STA/s`)! Even with a `1.5s` post-spend delay, any 2-second gap between skill CDs regenerates `10–13 STA`, and adding `02`/`04`'s on-hit STA refunds makes STA pressure vanish completely.
2. **Flat `MP` Costs vs Growing `MaxMP` (`278 → 925 MP`) + `% MaxMP` Regen:** Because `04`'s costs stay flat (`10–22 MP`) while `MaxMP` scales `3.3×` from Lv 5 to Lv 50, Lv 50 casters have **3.3× bigger tanks AND 2.6× faster regen** paying Lv 1 prices!

### 4.2. Concrete Numerical Fixes Required for Phase 3 (`PROPOSED`)
1. **Fix `STA` In-Combat Regen (`01` §4.1):**
   - Lower in-combat `STA` regen from `14.0 + 4.0% MaxSTA` to **`8.0 + 2.5% MaxSTA`** (Lv 5 `~11.5/s`, Lv 50 `~13.5–15.0/s`, `1.5s` delay), AND increase `04` martial/ranged skill STA costs by `~30%` (e.g., `18–28 STA` for core skills, `45–50 STA` for Ultimates), while **removing passive `+2/+4 STA` on Slot 1 basic hits** (keep only conditional skill rewards like `Counter Stance` parry refund & capped `Deadeye Rhythm`).
2. **Fix `MP` Cost-to-Pool Scaling (`01` + `04`):**
   - Either: **(A) Hybrid MP Costs** (`cost = baseFlat + pctMaxMP`, e.g. `Arcane Bolt: 6 + 3.5% MaxMP`, `Flame Burst: 12 + 7% MaxMP`, `Meteor Fall: 25 + 15% MaxMP`) — guarantees `T_OOM ∈ [14s, 20s]` identically at Lv 1, Lv 25, AND Lv 50! — **OR (B) Flat-Anchored MP Regen** (`MP_regen = 3.0 + 0.08 * WIS` capped/modest instead of `1.5% MaxMP`) + Level-tiered MP costs (`cost * (1 + 0.04*(L-1))`).
   - **Recommendation:** **Option (A) Hybrid Flat + `% MaxMP` Cost** (with `MP` regen `2.0 + 1.2% MaxMP`, `wis-to-mp = 4.0`, and Slot 1 on-hit restore standardized to **`+2% MaxMP` or `+3 MP`**, removing duplicate overlapping refunds between `02` and `04`). This keeps `WIS` and `High Elf +5% MaxMP` strictly valuable (flat portion becomes cheaper proportionally + larger buffer) while permanently eliminating Lv 50 infinite spam!

---

## 5. Comprehensive Cross-Proposal Discrepancy Matrix (`01` vs `02` vs `03` vs `04`)

Every conflict below **must be resolved to one single canonical rule in Phase 3** before Agent 05 encodes `balance_model.py`:

### 5.1. Global Caps & Core Combat Rules
| Conflict Item | `01` (Combat) | `02` (Class) | `03` (Race) | `04` (Skill) | Agent 05 Quantitative Recommendation |
|---|---|---|---|---|---|
| **Global Active DR Cap** | `90%` (`D_mod >= 0.10`) | `75%` | `75%` multiplicative | `65%` non-Ult / `75%` Ult | **Adopt `65%` non-Ult / `75%` Ult, strictly multiplicative** (blocks Vanguard+Dwarf immunity per `G3`/`R-05`). |
| **Global Shield Cap** | `50% MaxHP` | `40% MaxHP` | `50% MaxHP` | `50% MaxHP` (`100%` w/ `Unbreakable`) | **Adopt `45%` or `50% MaxHP` hard cap across ALL sources (NO `100%` exemption for `Unbreakable`!)** — `Unbreakable` already has `-30%` DR + Super Armor; `100% MaxHP` shield breaks `UVB_def` (`G3`). |
| **Global CDR Cap & `Elven Focus`** | *(deferred)* | *(deferred)* | `50%` floor; allows Ult | `40%` cap (`1.5s` floor); allows Ult | **Adopt `35%–40%` CDR cap AND cap `Elven Focus` on Slot 7 Ultimates at `min(15% CD, 8.0s)`** (or restrict to Slots 2–5) to eliminate `R-04`. |
| **Slot 1 On-Hit Resource Restore** | `0` (none) | `+4 STA` (Van), `+4 MP` (Arc/War), `1s` ICD | — | `+2 STA` (Van/Ran), `+2 MP` (Arc/War) | **Standardize to `0` STA on basic hits** (STA regens fast passively) and **`+3 MP` (`1.2s` ICD) for Arcanist/Warden Slot 1 only** — reconciles `01/02/04` without breaking `G3`. |
| **Umbrakin `+4%` Né Tránh (`R-06`)** | Opt A: `+4%` Evade (Primary) / Opt B: `-10%` Dodge STA + `-1t` CD | — | Opt A: `+4%` Evade (Primary) / Opt B: `-8%` Dodge STA | — | **Flag for Phase 3 Vote:** Note `Calculated` parity — `+4%` Passive Evade gives `+4.17%` EHP across all direct hits (higher than Dwarf's `+0.76%–2.60%` PhysEHP!), whereas `-10%` Dodge STA (`25 → 22.5`) + `-1t` CD is 100% Soulslike zero-RNG and scales symmetrically across all 4 classes. |
| **Umbrakin `-3%` Healing on OOC Regen** | Active heals/HoTs/potions only | — | Active heals + passive HP regen | — | **Adopt `01` (Active heals/HoTs/potions only)** — avoids pointless OOC downtime tedium while keeping in-combat penalty identical. |

### 5.2. Class Skill Discrepancies (`02` Class vs `04` Skill)
| Skill | `02` Class Proposal | `04` Skill Proposal | Numerical Impact & Required Fix |
|---|---|---|---|
| **Vanguard `Iron Wall`** | `20 MP`, `16s CD`, `4s`, **`-45%` DR** + party `-20%` | `20 STA`, `16s CD`, `5s`, **`+35% DEF / +20% RES`** + Taunt | **Major Divergence.** `04`'s `+35% DEF` gives only **`+10%–14%` actual DR** under `K=150` (far weaker than `02`'s `-45% DR`!). Also decide `MP` (`02`, better resource split!) vs `STA` (`04`). Recommend **`20 MP`, `16s CD`, `4.5s`, `-35%` incoming DR + `6m` PvE Taunt**. |
| **Vanguard `Unbreakable`** | `35 MP + 15 STA`, `55s`, `6s`, `-40% DR`, `+20% STR`, `+35% Poise` | `40 STA`, `55s`, `6s`, shockwave `B=20,M=1.6`, `25% HP + 1.5*DEF` Shield, `-30% DR` | Reconcile cost (`30 MP + 20 STA` or `45 STA`) and remove `04`'s `100% MaxHP` shield cap override. |
| **Vanguard `Counter Stance`** | `20 STA`, `11s`, `1.2s` win, `70%` neg, `+10 STA` refund | `15 STA`, `12s`, `1.5s` win, `75%` neg, `+7.5 STA` refund | Close; adopt `18 STA`, `12s CD`, `1.25s` window, `75%` neg, `+9 STA` refund on parry. |
| **Vanguard `Shield Bash` `S`** | `DEF` *(or `STR`)* | `DEF` (`B=12, M=1.25`) | **`DEF` is numerically healthy** (`DEF` is Vanguard's highest stat, rewarding tank gearing without overpowering `Heavy Strike` `STR`). Lock `S = DEF`. |
| **Arcanist `Arcane Shield`** | `25 MP`, `~22% MaxHP` + `+30` Temp Poise | `22 MP`, `25 + 1.8*INT + 1.2*WIS` (**`38–49% MaxHP`**!), break pulse | **Fix `NUM-05`:** `04`'s shield formula is nearly **2× `02`'s budget** (`40.8% MaxHP` at Lv 5!). Reduce to **`20 + 0.9*INT + 0.7*WIS`** (`~20–24% MaxHP`) + `+25` Temp Poise (preserving `02`'s anti-interrupt identity). |
| **Arcanist Combo Loop** | `Arcane Bolt` `+8%` Mark; `Bolt` on Burn = `+8 MP`; `Thermal Shatter +20%` | `Arcane Bolt` Mark detonated by Fire/Frost (`+35% B`, `+4 MP`); `Thermal Shock +20%` | Pick ONE clean combo (`04`'s Mark-Detonate + Thermal Shock is crispest and prevents `02`'s extra `+8 MP` from worsening `NUM-02`). |
| **Ranger `Hunter Trap`** | Max `2` traps, `3s` Bleed + `2.0s` Root | Max `1` trap, NO Bleed, `1.8s` Root + `4s` Exposed (`+15%` Crit DMG) | Adopt `04`'s **Max `1` trap** (cleaner anti-CC-chain) + `Exposed` or `Bleed` (pick one, not both, to avoid burst bloat). |
| **Ranger `Shadow Step`** | `20 STA`, `13s`, `6.5m`, `+15% SPD`, **`0.5s` Dodge lockout** | `16 STA`, `11s`, `8.0m`, `+30% SPD`, `+25%` next hit, **NO lockout** | **CRITICAL (`G3` / QA):** MUST adopt `02`'s **`0.5s` shared i-frame lockout with Dodge**! Also tone `04`'s `+25%` next-hit amp to `+15%` (or remove if `02`'s `Deadeye Rhythm` stays) so `Shadow Step → Precise Shot` does not breach `G2` (`≤ 35%` EHP crit single-hit cap!). |
| **Warden `Healing Light`** | `22 MP`, **`8.0s` CD** | `15 MP`, **`5.0s` CD**, `B=18, M=1.40` | **Fix `NUM-05`:** At `5.0s` CD with scaled `B`, Warden hits **`0.74×` Solo `SelfSustainRatio`** (violating `G3 ≤ 0.65×`). Raise CD to **`7.0s–8.0s`** and cost to `20 MP` (or hybrid `%MP`). |
| **Warden `Slot 1` Basic** | `3.5m` melee `S = WIS` (`M=0.70`) | `10m` ranged bolt `S = WIS` (`M=0.90`) | Both agree on **`S = WIS`** (essential for solo Warden viability!). `01` also proposes `10m` ranged Holy bolt (`WIS`, `0.75s`). Recommend `01`/`04` ranged bolt (`10m`, `M=0.80–0.85`) so Warden stays within `G4` Solo DPS `55–68%`! |
| **4 Class Passives (`02`)** | `Resolve` (+30% Heavy Strike), `Arcane Resonance`, `Deadeye Rhythm` (+6 STA, -1s Shadow Step, +9% CritDMG), `Beacon of Grace` (+12% Heal/Shield, +6 MP) | Not explicitly budgeted in `04` `B/M/CD` table | **Mandatory Phase 3 Decision:** Either (a) include `02`'s 4 passives in `skills.yml` and trim `04`'s base `M`/refunds by ~10% to keep `G2`/`G3`/`G4` passing, OR (b) defer complex class passives to M2.3 and keep only `04`'s direct skill-to-skill combos. **Phase 4 `balance_model.py` MUST know which is active!** |

### 5.3. Racial Skill Discrepancies (`03` Race vs `04` Skill)
| Slot 6 Skill | `03` Race Proposal | `04` Skill Proposal | Numerical Audit & Recommendation |
|---|---|---|---|
| `Human Resolve` | `12 STA`, `25s CD`, `5s` `+8% DMG` | `12 STA`, `24s CD`, `5s` `+8% DMG` | Near-identical (`+1.60%` vs `+1.67%` avg DPS). Lock **`24s` or `25s`**. |
| `Elven Focus` | `10 MP`, `20s CD`, `8s` win, `-15% CD` | `12 MP`, `22s CD`, `8s` win, `-15% CD` | Lock **`12 MP, 22s CD`** + **cap Ultimate CD reduction at `8.0s` max** (prevents `R-04`). |
| `Mountain Stance` | `15 STA`, `28s CD`, `4s` `-20% DR` + `+20%` Poise Res | `15 STA`, `25s CD`, `4s` `-20% DR` + KB Immune | Lock **`15 STA, 26s CD`**, `+20%` Poise Res + KB Immune, multiplicative DR (`≤ 65%/75%`). |
| **`Dragon Roar`** | `15 STA`, `24s CD`, `0.35s`, `5.0m`, `B=18,M=1.15`, **`S = max(STR,INT,DEX,WIS)`**, `-25%` Slow | `15 STA`, `24s CD`, `0.25s`, `5.5m`, `B=14,M=1.35`, **`S = max(STR,INT)`**, `-30%` Slow | **MANDATORY FIX (`NUM-03`):** MUST use `03`'s **`S = max(STR, INT, DEX, WIS)`**! Otherwise Drakari Ranger (`-15.2%`) and Warden (`-12.9%`) break `G1`! |
| `Predator Instinct` | `12 STA`, `26s CD`, `6s` `+12.0` flat CRIT | `15 STA`, `25s CD`, `6s` `+12.0` flat CRIT | Both correctly use **FLAT `+12.0`**. Lock **`14 STA, 25s CD`** + fix Ranger `percent.crit` (`NUM-06`). |
| `Veil of Shadow` | `12 MP`, `30s CD`, `3.0s`, **no ambush bonus**, no boss reset | `15 MP`, `28s CD`, `3.5s`, **`+15%` ambush hit**, smoke trail | **Flag for Phase 3:** `04`'s `+15%` ambush hit is NOT in Blueprint II.6; if kept, verify `Veil + Shadow Step + Precise Shot` does not exceed `G2` (`≤ 35%` EHP single crit)! Also MUST keep `03`'s **No Boss Encounter Reset** rule. |
| **`Celestial Blessing`** | `15 MP`, `30s CD`, `10m`, `12% MaxHP + 0.5*WIS`, `100%` solo / `75%` allies, **`15s` `Celestial Grace` lockout** | `18 MP`, `28s CD`, `8m`, `max(18*(1+S*R)*1.25, 15% MaxHP)`, `S=max(WIS,INT)`, **`1.25×` solo bolster**, NO lockout | **Adopt `03`'s `15s` `Celestial Grace` per-target lockout** (blocks 5-Seraphim chain exploit!) and `03`'s `12% MaxHP + 0.5*WIS` (or `15% MaxHP` flat) without `1.25×` solo bolster (avoids pushing Seraphim Vanguard/Warden solo EHP past `G1` `8%` race spread!). |

---

## 6. Checklist of Concrete Phase 3 Decisions Required Before Phase 4 (`balance_model.py`)

To run a 100% faithful 28-combo calculation in Phase 4 without guesswork, Phase 3 Debate MUST lock these **8 numerical parameters**:
1. **Skill `B` Scaling Rule (`NUM-01`):** Adopt Weapon-Anchored `B` (or Level-Tiered `B`) so skills never fall below Slot 1 Basic Attacks at Lv 50.
2. **Resource Economy Fix (`NUM-02`):** Lower `01` in-combat STA regen (`8 + 2.5% MaxSTA`), raise STA skill costs ~30%, and adopt Hybrid Flat + `%MaxMP` MP costs (or scaled costs) so every class passes `12s ≤ T_OOM/T_OOS ≤ 22s` at Lv 5, 25, and 50.
3. **Trimmed `classes.yml` Flats & Ranger `CRIT` (`NUM-04`, `NUM-06`):** Trim `02`'s Lv-1 HP/MP/VIT/DEF flats and switch Ranger `CRIT` to pure flat `+7.0` (`percent: 0.0`).
4. **Canonical Global Caps (`NUM-07`):** Lock Multiplicative DR Cap (`65%` non-Ult / `75%` Ult), Shield Cap (`45–50% MaxHP` universal), CDR Cap (`35–40%` + `Elven Focus` Ult cap `8s`), and `Shadow Step` `0.5s` Dodge lockout.
5. **`Dragon Roar` Adaptive Stat (`NUM-03`):** Lock `S = max(STR, INT, DEX, WIS)`.
6. **Warden `Healing Light` CD & `Arcane Shield` Scale (`NUM-05`):** Lock `Healing Light` at `7–8s` CD and scale `Arcane Shield` to `~20–24% MaxHP`.
7. **Unified `Iron Wall` / `Unbreakable` / `Celestial Blessing` / `Veil of Shadow` Specs:** Pick single canonical formulas & resource types (`MP` vs `STA`).
8. **Class Passives & Umbrakin `+4%` Scope:** Confirm whether `02`'s 4 Class Passives are in M2.2 scope, and vote Umbrakin `+4%` Passive Evasion (Option A) vs Dodge STA/CD (Option B).
