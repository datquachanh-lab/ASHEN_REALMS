# PHASE 1 – INDEPENDENT PROPOSAL: QUANTITATIVE BALANCE FRAMEWORK & GUARDRAILS
**Document ID:** `05_balance_framework_proposal.md`  
**Author:** Agent 05 – Balance Analyst  
**Project:** ASHEN REALMS: THE ETERNAL TOWER — Milestone 2.2 (Combat & Skill Foundation)  
**Phase:** Phase 1 (Independent Proposal — authored strictly from M2.1 baseline sources prior to cross-review)  

---

## 0. Epistemic Classification & Baseline Provenance

To maintain strict mathematical honesty, every value, formula, and claim in this document is explicitly tagged under two independent axes:

### 0.1. Evidence Status (Epistemic Discipline)
- **`Measured`**: Directly observed from live Paper `1.21.4` runtime execution or executed tests. **Currently NONE for M2.2 combat**, as no M2.2 combat/skill code exists yet. Only M2.1 structural facts (`110/110` tests, Schema v2, code contracts) are verified runtime facts.
- **`Calculated`**: Deterministic algebraic outputs verified via Python computation under explicitly stated baseline or proposed parameter sets. **Not a live gameplay simulation.**
- **`Estimated`**: Design assumptions standing in for unbuilt downstream milestones (M3 Equipment/Runes, M4 MythicMobs/Bosses, human player dodge accuracy, overheal rates, combat uptime).
- **`Unverified Hypothesis`**: Behavioral or meta predictions (e.g., player rotation choices, perceived "mandatory race" meta, PvPTTK feel) that require live playtesting in M2.2/M4 to confirm.

### 0.2. Baseline Governance Status
- **`CONFIRMED`**: Frozen in M2.1 codebase / `MILESTONE_2_1_BASELINE_FREEZE.md` / `MASTER_BLUEPRINT.md`.
- **`PLACEHOLDER`**: Existing YAML/Java key currently set to temporary defaults or `0.0` (`TODO/UNCONFIGURED`).
- **`PROPOSED`**: New quantitative benchmark, metric, guardrail, or parameter range proposed by Agent 05 for council debate.
- **`PENDING_OWNER`**: Requires explicit Project Owner approval prior to M2.2 implementation.

### 0.3. Verified Read-Only Baseline Sources
1. `MASTER_BLUEPRINT.md` (Part I.5 7-Floor progression; Part II.1–II.6 Stats, Combat, Dodge, Death Penalty, 4 Classes, 7 Races; Part III.2 Rarity; Part IV.2 Dynamic Boss Scaling).
2. `docs/MILESTONE_2_2_HANDOVER_NOTES.md` (§1–§7 API contracts, Option A `30s` dirty flush, `CLAMP_CURRENT`, open decisions).
3. `design_workspace/M2_2_GAME_DESIGN_COUNCIL/00_project_baseline/PROJECT_BASELINE_AUDIT.md`.
4. `src/main/resources/config/stats.yml`, `races.yml`, `classes.yml`, `config.yml`.
5. `StatConfig.java` (L169–L181), `CharacterStats.java` (L44–L160), `StatType.java` (L12–L20), `ResourceType.java` (L12–L15), `ClassModifierRegistry.java`, `RaceModifierRegistry.java`.

---

## 1. Progression Tiers & Benchmark Assumptions (Early / Mid / Late)

### 1.1. Canonical Evaluation Tiers (`CONFIRMED` Floors / `PROPOSED` Benchmark Levels)
Anchored to `MASTER_BLUEPRINT.md` Part I.5:

| Tier | Benchmark Level | Floor & World ID (`CONFIRMED`) | Level Band (`CONFIRMED`) | Floor Boss (`CONFIRMED`) | Role in Balance Model |
|---|---:|---|---|---|---|
| **Early** | **Lv 5** | Floor 1 – `floor_01_valthera` (Valthera) | Lv 1–8 | *The Fallen Guardian* | Post-tutorial class identity check; verifies Lv 1–8 onboarding is fair without gear crutches. |
| **Mid** | **Lv 25** | Floor 4 – `floor_04_drakthar` (Drak'Thar) | Lv 24–30 | *Crimson Dragon Lord* | Mid-tower inflection check; verifies stat scaling, resource loops, and party/elemental divergence (e.g., Fire/Frost). |
| **Late** | **Lv 50** | Floor 7 – `floor_07_aurelion` & Endgame `world_eternal_nexus` | Lv 46–50+ | *Celestial Sentinel* / *Aetherion* (3-Phase Raid) | Endgame cap check; detects `CRIT` saturation, DEF/DR runaway, and late-game race dominance. |

### 1.2. Dual-Track Gear Normalization Assumption (`Estimated` / `PROPOSED`)
Because **Milestone 3 (Equipment, Enhancement `+0..+10`, Runes)** is not yet implemented, Phase 4 (`balance_model.py`) MUST evaluate all 28 `(Class × Race)` combinations across **two parallel, strictly separated tracks** so M2.2 is simultaneously testable naked and safe against M3 power inflation:

| Track | Purpose | Early (Lv 5) Assumption | Mid (Lv 25) Assumption | Late (Lv 50) Assumption | Evidence Tag |
|---|---|---|---|---|---|
| **Track A: M2.2 Naked Baseline** | Validates pure M2.2 `stats.yml` + `classes.yml` + `races.yml` + `skills.yml` math with zero M3 gear stat bonuses. | `0` gear stats; Standard Tier-1 Weapon `B_ref` only. | `0` gear stats; Standard Tier-4 Weapon `B_ref` only. | `0` gear stats; Standard Tier-7 Weapon `B_ref` only. | `Calculated` (pure M2.2) |
| **Track B: Projected M3 Gear Envelope** | Stress-tests soft caps, `CRIT` headroom, and `DEF/RES` scaling under Blueprint III.2 Rarity multipliers (`Common 1.00x` → `Mythic 1.75x`) & `+0..+10` Enhancement. | Common (`1.00x`) +0 gear: `+10%` effective stat budget over naked base (`+2` flat primary, `+1` DEF/RES, `+0` CRIT). | Rare (`1.18x`) +4 gear + T2 Runes: `+45%` primary stat, `+35%` VIT/DEF/RES, `+8` flat CRIT. | Epic/Legendary (`1.32x–1.50x`) +8 gear + T4 Runes: `+110%` primary stat, `+90%` VIT/DEF/RES, `+20` flat CRIT. | `Estimated` (M3 proxy, `PENDING_OWNER`) |

> **Design Rule:** All 28 combos within a given `(Tier, Track)` MUST receive the **exact same gear stat budget** (allocated to each Class's `CONFIRMED` primary stats) so cross-race and cross-class comparisons remain strictly controlled.

### 1.3. Target Time-to-Kill (TTK) Benchmarks (`PROPOSED` / `Estimated`)
Calibrated for **High Fantasy Soulslike MMORPG** pacing: combat must feel deliberate (requiring positioning, weaving, and `0.4s` Dodge i-frames), neither 1-shot arcade spam nor tedious damage-sponge grinding.

| Enemy Archetype | Pure DPS (`Arcanist`, `Ranger`) Target TTK | Tank (`Vanguard`) Target TTK | Support Solo (`Warden`) Target TTK | 5-Man Balanced Party (`N=5`) Target TTK | Design Rationale |
|---|---:|---:|---:|---:|---|
| **Normal Mob** (Same Level) | **6 – 10 s** | **10 – 15 s** | **12 – 18 s** | N/A (open-world pull) | Long enough to execute 1–2 skills + basic weave; fast enough for tower grinding. |
| **Elite Mob** (Same Level) | **18 – 28 s** | **26 – 40 s** | **32 – 48 s** | **10 – 16 s** | Forces 1 full rotation + resource management + at least 1–2 Dodges. |
| **Floor Boss (Solo, `N=1`)** | **90 – 150 s** (1.5–2.5 min) | **120 – 180 s** (2.0–3.0 min) | **150 – 210 s** (2.5–3.5 min) | — | Blueprint IV.1 guarantees Solo Bosses are clearable by all 4 classes, including Warden. |
| **Floor Boss (Party, `N=5`)** | — | — | — | **150 – 240 s** (2.5–4.0 min) | Anchored to Blueprint IV.2 `CONFIRMED` HP formula `Base HP × [1 + 0.65 × (N - 1)] = 3.60× Base HP`. |
| **Endgame Raid (*Aetherion*, 3 Phases, `N=5`)** | — | — | — | **360 – 540 s** (6.0–9.0 min) | 3-phase climax (`Estimated`, M4 scope; used only as Lv 50 sustained resource endurance check). |

**Blueprint IV.2 Party Scaling Consistency Check (`Calculated`):**
- `CONFIRMED` Boss HP at `N=5`: $1 + 0.65 \times (5 - 1) = \mathbf{3.60\times}$ Solo Base HP.
- `CONFIRMED` Boss Damage at `N=5`: $1 + 0.15 \times (5 - 1) = \mathbf{1.60\times}$ Solo Base Damage.
- A canonical 5-player balanced party (`1 Vanguard + 1 Warden + 3 DPS`) deals approximately $0.72 + 0.62 + 3.00 = \mathbf{4.34\times}$ Single-DPS output (minus `~15–20%` uptime loss from `N >= 3` AoE & Adds mechanics per Blueprint IV.2 → effective `~3.5×` Single-DPS output).
- Resulting Party TTK $\approx (3.60 / 3.50) \times \text{Solo DPS TTK} \approx 1.03\times$ Solo DPS TTK (plus Adds/Phase downtime → `150–240s`). This confirms that Blueprint IV.2's `0.65` HP scaling factor mathematically harmonizes with a `0.65–0.78` Tank DPS ratio and `0.55–0.68` Support DPS ratio!

### 1.4. Enemy HP, Defensive Stats & Incoming Damage Benchmarks (`PROPOSED` / `Estimated`)
To keep benchmarks invariant if Combat Designer (Agent 01) shifts global base damage scaling `B`, enemy pools are defined **first as dimensionless ratios** to Reference Pure DPS (`DPS_ref`) and Reference Pure DPS Physical EHP (`EHP_ref`), and **second as concrete Track A numerical anchors** using our illustrative baseline from Section 3.5.

#### A. Dimensionless Scaling Rules (`PROPOSED`)
- **Enemy DEF / RES (Same Level):** Equal to `1.00×` Naked Base Stat at that level for Normal Mobs, `1.20×` for Elites, and `1.35×` for Floor Bosses (prevents late-game armor penetration collapse while keeping `C` meaningful).
- **Normal Mob HP:** $8.0 \times \text{DPS}_{\text{ref}}$
- **Elite Mob HP:** $23.0 \times \text{DPS}_{\text{ref}}$
- **Solo Floor Boss HP (`N=1`):** $120.0 \times \text{DPS}_{\text{ref}}$
- **Party Floor Boss HP (`N=5`, `3.60×`):** $432.0 \times \text{DPS}_{\text{ref}}$

#### B. Incoming Damage Benchmarks vs Player EHP (`PROPOSED` / `Estimated`)
Measured as **Pre-Mitigation Raw Damage** divided by Player `EHP_ref` (which equals % of Player Max HP lost per hit when player DEF/RES equals tier baseline):

| Threat Source | Raw Hit (% of `EHP_ref` Glass-Cannon DPS) | Raw Hit (% of Tank `EHP_phys`) | Hits-to-Die (DPS, No Dodge/Heal) | Expected Sustained Incoming Raw DPS (% of `EHP_ref` / sec) | Soulslike Counterplay Intent |
|---|---:|---:|---:|---:|---|
| **Normal Mob Basic Hit** (1 hit / 2.0s) | `10% – 14%` | `6% – 9%` | 7 – 10 hits | `5.0% – 7.0% / s` | Punishes standing AFK; safe for solo farming. |
| **Elite Mob Heavy Hit** (1 hit / 2.5s) | `22% – 30%` | `13% – 18%` | 3.3 – 4.5 hits | `8.8% – 12.0% / s` | Encourages dodging telegraphs or kiting/CC. |
| **Solo Boss Standard Attack** (1 hit / 2.2s) | `18% – 25%` | `11% – 15%` | 4.0 – 5.5 hits | `8.2% – 11.4% / s` | Consistent pressure; fatal if player ignores healing/blocks. |
| **Solo Boss Telegraphed Slam** (`≥ 0.8s` windup, every ~8s) | **`45% – 60%`** | `26% – 36%` | **2 hits** (NEVER 1-shot at full HP) | `5.6% – 7.5% / s` (additional) | Primary skill check for `0.4s` Dodge i-frames or `Iron Wall` / `Arcane Shield`. |
| **Party Boss (`N=5`, `1.60×` DMG) Standard Hit** | `29% – 40%` | `18% – 24%` | 2.5 – 3.5 hits | `13.1% – 18.2% / s` | Enforces Vanguard aggro/mitigation and Warden healing. |
| **Party Boss (`N=5`, `1.60×` DMG) Telegraphed Slam** | **`72% – 96%`** | `42% – 58%` | **1–2 hits** (lethal if damaged) | `9.0% – 12.0% / s` | Mandatory Dodge or Warden `Sacred Shield` / `Celestial Blessing`! |

#### C. Concrete Reference Anchor Table — Track A (M2.2 Naked Baseline) (`Calculated` from §3.5 Target Curve + `Estimated` `DPS_ref`)
Using illustrative Track A naked baseline (`EHP_ref` = Arcanist/Ranger `EHP_phys`: `330.4` at Lv 5, `1,074.4` at Lv 25, `2,454.4` at Lv 50; reference sustained `DPS_ref` anchored at `~12%` of `EHP_ref` per second so PvE pacing and Burst-to-EHP stay synchronized):

| Metric (Track A Naked Reference) | Early (Lv 5, F1) | Mid (Lv 25, F4) | Late (Lv 50, F7) | Classification |
|---|---:|---:|---:|---|
| Reference Glass-Cannon `MaxHP` / `EHP_ref` | `280` / `330` | `680` / `1,074` | `1,180` / `2,454` | `Calculated` (per §3.5) |
| Reference Pure DPS Sustained (`DPS_ref`) | `~40 DPS` | `~130 DPS` | `~300 DPS` | `PROPOSED` / `Estimated` |
| Enemy Benchmark `DEF` / `RES` (Normal / Boss) | `18` / `24` | `58` / `78` | `108` / `146` | `PROPOSED` |
| Normal Mob HP (`8 × DPS_ref`) | `320` | `1,040` | `2,400` | `Calculated` (from `PROPOSED` ratio) |
| Elite Mob HP (`23 × DPS_ref`) | `920` | `2,990` | `6,900` | `Calculated` |
| Solo Floor Boss HP (`120 × DPS_ref`, `N=1`) | `4,800` | `15,600` | `36,000` | `Calculated` |
| Party Floor Boss HP (`432 × DPS_ref`, `N=5`) | `17,280` | `56,160` | `129,600` | `Calculated` |
| Solo Boss Raw Standard Hit (`22% EHP_ref`) | `73` | `236` | `540` | `Calculated` |
| Solo Boss Raw Telegraphed Slam (`52% EHP_ref`) | `172` | `559` | `1,276` | `Calculated` |

*(Note: When Agent 01 & Agent 04 publish exact `B`, `R`, `M`, `C` values in Phase 2/3, `DPS_ref` is computed directly from their formulas and all Enemy HP / Damage benchmarks automatically scale proportionally via the dimensionless rules in §1.4.A–B.)*

---

## 2. Exact Analytical Metrics Definitions & Formulas

Every metric below is defined unambiguously for deterministic execution in `04_balance_analysis/balance_model.py`.

### 2.1. Stat & Resource Resolution Mirror (`CONFIRMED` M2.1 Parity)
From `CharacterStats.java` (L44–L160), for every stat $t \in \{\text{STR, INT, VIT, AGI, DEX, WIS, DEF, CRIT, RES}\}$ and resource $r \in \{\text{HP, MP, STA, POISE}\}$:
$$\text{FinalStat}(t) = \text{clamp}_{[t_{\min},\, t_{\max}]}\!\left( \left(\text{BaseStat}(t, L) + \sum \text{Flat}_t\right) \times \max\!\left(0.0,\, 1.0 + \sum \text{Pct}_t\right) \right)$$
$$\text{MaxRes}(r) = \text{clamp}_{[r_{\min},\, r_{\max}]}\!\left( \left(\text{BaseRes}(r) + \text{StatScale}(r) + \sum \text{Flat}_r\right) \times \max\!\left(0.0,\, 1.0 + \sum \text{Pct}_r\right) \right)$$
where $\text{StatScale}$ maps `VIT → HP`, `WIS → MP`, `AGI → STA`, `DEF → POISE`, and `CRIT` is strictly clamped to $[0.0, 100.0]$ (`StatType.java` L19).

### 2.2. Expected Single-Hit Damage (`E[Dmg]`)
Anchored to `MASTER_BLUEPRINT.md` Part II.2 (`CONFIRMED` skeleton) with M2.2 hooks for Critical Hits, Elemental affinity, and active damage buffs:
$$E[\text{Dmg}_k] = B_k \times (1 + S_k \cdot R_k) \times M_k \times C(\text{TargetDefOrRes}) \times E[\text{CritMult}] \times \mathcal{E}_{\text{elem}} \times \mathcal{B}_{\text{dmg}}$$
where:
- $E[\text{CritMult}] = 1 + \frac{\text{clamp}(\text{CRIT}_{\text{eff}},\, 0,\, 100)}{100} \times (\text{CritDmgMult}_{\text{eff}} - 1)$
  - Incorporates `Seraphim` `-3% CRIT DMG` (`races.yml` L53) and `Beastfolk` `Predator Instinct (+12% CRIT, 6s)`.
  - **Audit Flag:** Phase 2 must confirm whether Seraphim `-3% CRIT DMG` is subtractive ($\text{CritDmgMult} - 0.03$, e.g., `1.50 → 1.47`) or multiplicative ($\text{CritDmgMult} \times 0.97$, e.g., `1.50 → 1.455`). Both are small (`-0.16%` to `-0.42%` DPS on base crit), and `balance_model.py` will match the exact rule finalized in Phase 3.
- $\mathcal{E}_{\text{elem}}$: Elemental damage/resistance multiplier (incorporates `Drakari` `+4% Fire DMG` when skill tag is `FIRE`, and `-3% Frost RES` on incoming `FROST` damage).
- $\mathcal{B}_{\text{dmg}}$: Active outgoing damage multiplier (e.g., `Human Resolve +8% DMG` for `5s`).
- $C(\cdot)$: Pluggable mitigation function owned by Combat Designer (Agent 01). **Reference mathematical boundary condition:** $C(x)$ MUST be strictly positive and monotonically decreasing with diminishing returns (e.g., hyperbolic $C(x) = \frac{K}{K + x}$, $K > 0$) so armor/resistance can never produce `0` damage or negative damage.

### 2.3. Burst DPS — 5.0-Second Window (`DPS_burst`)
Measures maximum legal front-loaded damage inside $t \in [0.0\text{s},\, 5.0\text{s}]$ starting from full resources and all cooldowns ready:
$$\text{DPS}_{\text{burst}}(5\text{s}) = \frac{1}{5.0} \sum_{i \in W_{5.0}} E\!\left[\text{Dmg}_i\big(\text{buffs}(t_i)\big)\right]$$
Tracked as **two distinct metrics**:
1. **`DPS_burst_5s_NoUlt`**: Slots 1–6 only (evaluates everyday burst & elite-killing speed).
2. **`DPS_burst_5s_WithUlt`**: Slots 1–7 (evaluates full cooldown dump & 1-shot safety guardrail G2).
- **Execution Constraints:** Respects exact cast/windup times, animation lock / Global Cooldown (`GCD`), DoT ticks that actually land within `t ≤ 5.0s`, and requires retaining enough `STA` for **1 emergency Dodge** (`ReserveSTA ≥ DodgeCost`).

### 2.4. Sustained DPS — 30.0-Second Rotation (`DPS_sustained`) & Basic Attack Share
Evaluated via deterministic discrete-time event simulation over $t \in [0.0\text{s},\, 30.0\text{s}]$ (tick resolution $\Delta t = 0.05\text{s} = 1$ Paper tick) using a fixed deterministic priority rotation:
$$\text{DPS}_{\text{sustained, 30s}} = \frac{1}{30.0} \sum_{t_i \in [0, 30]} E[\text{Dmg}_i]$$
Tracked under **three standardized views**:
1. **`DPS_sust_30s_NoUlt`**: Pure repeatable 30s loop (Slots 1–6, weaving Basic Attack when skills are on CD or below resource threshold), reserving **2 Dodges / 30s** (Standard PvE) and **5 Dodges / 30s** (High-Pressure Boss).
2. **`DPS_sust_30s_AmortUlt`**: Long-fight boss DPS adding amortized Ultimate contribution:
   $$\text{DPS}_{\text{sust, boss}} = \text{DPS}_{\text{sust, 30s, NoUlt}} \times \left(1 - \frac{t_{\text{cast, ult}}}{\text{CD}_{\text{ult}}}\right) + \frac{E[\text{Dmg}_{\text{ult}}]}{\text{CD}_{\text{ult}}}$$
3. **`BasicAttackShare`**:
   $$\text{BasicAttackShare} = \frac{\text{Dmg}_{\text{Slot1}}(30\text{s})}{\text{TotalDmg}(30\text{s})}$$
   - **Healthy Target Band (`PROPOSED`):** `20% – 45%` for martial/ranged classes (`Vanguard`, `Ranger`); `10% – 25%` for primary casters (`Arcanist`, `Warden`). Prevents both "basic attack is useless" and "skills don't matter".
4. **AoE Context Split:** Computed separately for **Single Target (`ST`, 1 target)** and **AoE Cleave (`AoE_3`, 3 targets)** so `Arcanist` (AoE specialist) vs `Ranger` (ST specialist) are evaluated fairly per `MASTER_BLUEPRINT.md` Part II.5.

### 2.5. Effective Durability (`EHP_phys`, `EHP_mag`, `EHP_frost`, `EHP_dodge_adj`)
1. **Static Base EHP (Passive stats only):**
   $$\text{EHP}_{\text{phys, base}} = \frac{\text{MaxHP}}{C_{\text{phys}}(\text{DEF})}, \qquad \text{EHP}_{\text{mag, base}} = \frac{\text{MaxHP}}{C_{\text{mag}}(\text{RES})}, \qquad \text{EHP}_{\text{frost, base}} = \frac{\text{MaxHP}}{C_{\text{frost}}(\text{RES}, \text{FrostMod})}$$
2. **Active-Mitigation-Adjusted EHP (`EHP_active`, 30s average):**
   Incorporates active DR buffs (`Iron Wall`, `Counter Stance`, `Mountain Stance`, `Unbreakable`) and self-shields (`Arcane Shield`, `Sacred Shield`, `Celestial Blessing`) weighted by sustainable uptime $u_j = \min\!\left(1,\, \frac{\text{Dur}_j}{\text{CD}_j}\right)$:
   $$\text{DR}_{\text{avg}} = \min\!\left(\text{DR}_{\text{cap}},\; 1 - \prod_{j} (1 - u_j \cdot \text{dr}_j)\right)$$
   $$\text{EHP}_{\text{active, phys}} = \frac{\text{MaxHP} + \text{AvgActiveShield}}{C_{\text{phys}}(\text{DEF}) \times (1 - \text{DR}_{\text{avg}})}$$
3. **Dodge & Evasion-Adjusted Survivability (`EHP_dodge_adj`):**
   - Passive evasion probability $p_{\text{evade}}$ (if Umbrakin `+4%` is resolved as passive evade): multiplies EHP by $\frac{1}{1 - p_{\text{evade}}}$. (If resolved as Dodge STA/CD/i-frame bonus, enters via $f_{\text{dodge}}$ below.)
   - Active Soulslike Dodge (`0.4s` i-frames `CONFIRMED`): parameterized across three explicit skill tiers (`Estimated`, never presented as measured):
     - $\eta_{\text{dodge}} = 0.00$ (Zero-Dodge / Face-tank floor — used for hard EHP guardrails)
     - $\eta_{\text{dodge}} = 0.35$ (Average Player dodging ~35% of incoming telegraphed hits)
     - $\eta_{\text{dodge}} = 0.70$ (High-Skill Soulslike Player dodging ~70% of telegraphed hits)
     - Effective incoming damage multiplier: $M_{\text{dodge}}(\eta) = 1 - \eta \cdot s_{\text{telegraph}} \cdot \min\!\left(1,\, \frac{\text{AvailableDodges}_{30\text{s}}}{\text{RequiredDodges}_{30\text{s}}}\right)$ where $s_{\text{telegraph}} \approx 0.40$ (`Estimated` share of boss damage from dodgeable telegraphs).
4. **Poise Stability Index (`PSI`):**
   $$\text{PSI} = \frac{\text{MaxPoise}}{\text{RefBossPoiseDmgPerHit}}$$
   Tracks how many un-dodged heavy hits a character can endure before stagger/cast-interrupt.

### 2.6. Healing & Shielding Output (`HPS_eff`, `SPS_eff`, `SelfSustainRatio`)
1. **Raw & Effective Healing per Second:**
   $$\text{HPS}_{\text{raw}} = \frac{1}{30.0} \sum_{i \in [0,30]} E[\text{Heal}_i(\text{WIS})] \times (1 + \text{HealRecvMod})$$
   *(where `HealRecvMod = -0.03` for Umbrakin targets per `races.yml` L46).*
2. **Effective Shielding per Second:**
   $$\text{SPS}_{\text{eff}} = \frac{1}{30.0} \sum_{j \in [0,30]} \text{Shield}_j \times \alpha_{\text{shield}}$$
   *(where $\alpha_{\text{shield}} = 0.85$ `Estimated` represents realistic shield absorption efficiency before expiry/cap).*
3. **Combined Effective Sustain (`HPS_eff`):**
   $$\text{HPS}_{\text{eff}}(N) = \left[\text{HPS}_{\text{raw}} \times (1 - \omega_{\text{overheal}}) + \text{SPS}_{\text{eff}}\right] \times \text{TargetMult}(N)$$
   - Evaluated separately for **Solo (`N=1`, $\omega_{\text{overheal}} = 0.15$ `Estimated`)** and **Party (`N=5`, $\omega_{\text{overheal}} = 0.25$ `Estimated`)**.
4. **Solo Self-Sustain Ratio (Anti-AFK-Facetank Metric):**
   $$\text{SelfSustainRatio} = \frac{\text{HPS}_{\text{eff}}(\text{Solo})}{\text{IncomingBossDPS}_{\text{solo, post-mit}}}$$

### 2.7. Resource Efficiency & Sustainability (`RE`, `T_OOM`, `T_OOS`, `NetBalance_30s`)
For each primary spendable resource $R \in \{\text{MP, STA}\}$:
1. **Per-Skill Resource Efficiency:**
   $$\text{RE}_{\text{dmg}}(k) = \frac{E[\text{Dmg}_k]}{\text{Cost}_k(R)}, \qquad \text{RE}_{\text{heal}}(k) = \frac{E[\text{HealOrShield}_k]}{\text{Cost}_k(R)}$$
2. **30-Second Net Resource Balance (Weave + 2 Dodges Mode):**
   $$\text{NetBalance}_{30\text{s}}(R) = \text{Max}(R) + 30 \cdot \text{Regen}_{\text{combat}}(R) - \text{TotalSpend}_{30\text{s}}(R)$$
   $$\text{WeaveSustainRatio}(R) = \frac{30 \cdot \text{Regen}_{\text{combat}}(R)}{\text{TotalSpend}_{30\text{s}}(R)}$$
3. **Spam Exhaustion Time (`T_OOM` / `T_OOS`):**
   Exact timestamp $t^*$ (in seconds, simulated up to `60s`) when $R(t)$ first drops below the minimum cost of the next off-cooldown rotation skill under **Pure Off-Cooldown Spam** (0 intentional pauses; basic attacks only fill cooldown gaps).
   - If $R(t)$ never depletes within `60s`, record `T_OOM = INF` → **automatic Guardrail G3 failure** (infinite spam loop detected).

### 2.8. Cooldown Efficiency (`CDE`)
1. **Damage Cooldown Efficiency:** $\text{CDE}_{\text{dmg}}(k) = \frac{E[\text{Dmg}_k]}{\text{CD}_k}$ (isolated DPS ceiling per slot).
2. **Defensive/Buff Uptime Ratio:** $\text{CDE}_{\text{uptime}}(k) = \frac{\text{Duration}_k}{\text{CD}_k}$.
3. **Stacked Defensive Uptime Audit (Anti-Immunity Loop):**
   $$\text{Uptime}_{\text{def, total}} = \min\!\left(1.0,\; \sum_{k \in \text{DefSkills}} \frac{\text{Duration}_k}{\text{CD}_k}\right)$$
   Explicitly audits `Vanguard (Iron Wall + Counter Stance + Unbreakable)` + `Dwarf (Mountain Stance)` chaining!
4. **High Elf `Elven Focus` Effective CDR Gain:**
   $$\Delta\text{CD}_{\text{saved}} = 0.15 \times \text{CD}_{\text{target}}, \qquad \text{EffectiveCDR}_{\text{avg}} = \frac{\Delta\text{CD}_{\text{saved}}}{\max(\text{CD}_{\text{ElvenFocus}},\, \text{CD}_{\text{target}})}$$

### 2.9. Mobility Score (`M_score`, Normalized 0–100 Scale)
Normalized to a baseline Lv 25 Human non-mobility character = `50.0`:
$$M_{\text{score}} = 0.40 \cdot \left(50 \cdot \frac{v_{\text{move}}}{v_{\text{base}}}\right) + 0.35 \cdot \left(50 \cdot \frac{D_{\text{dodge, 30s}}}{D_{\text{dodge, ref}}}\right) + 0.25 \cdot \left(50 \cdot \frac{D_{\text{skill, 30s}} + D_{\text{disengage, 30s}}}{D_{\text{skill, ref}}}\right)$$
- $v_{\text{move}} / v_{\text{base}}$: Captures `Beastfolk (+4%)` and `Dwarf (-MoveSpeed)`.
- $D_{\text{dodge, 30s}}$: Sustainable dodge distance over 30s given `MaxSTA`, `STA` regen, `DodgeCost`, and `DodgeCD` (plus any `Umbrakin` dodge-cost/CD passive if chosen).
- $D_{\text{skill, 30s}}$: Displacement distance from movement skills (`Ranger Shadow Step`, `Umbrakin Veil of Shadow` disengage bonus).

### 2.10. Crowd-Control Score (`CC_score`)
Weighted effective CC uptime over 30s incorporating **Diminishing Returns (DR)** (e.g., 1st = `100%`, 2nd = `50%`, 3rd = `25%`, 4th = `0%` within DR window) and Boss CC Resistance:
$$\text{CC}_{\text{score, 30s}} = \frac{1}{30.0} \sum_{i \in [0,30]} \text{Dur}_i \times w_{\text{type}(i)} \times \text{DR}_i \times \text{TargetFactor}$$
- **Severity Weights (`PROPOSED`):** Hard CC (`Stun`, `Freeze`, `Knockdown`, `Interrupt`) = `1.00`; `Root`/`Snare` = `0.65`; `Slow` = `0.35 × SlowPct`; `Stealth/Threat Drop` = `0.40`.
- **Target Factors (`Estimated`):** Normal/Elite Mob = `1.00`; Boss = `0.35` (or Poise-break gated).
- **Anti-CC Value (Cleanse):** `Warden Purifying Wave` scored separately as `CleanseValue = CleanseCount_30s × 1.0`.

### 2.11. Ultimate Value Budget (`UVB`, Slot 7)
1. **Burst Compression Ratio (Offensive Ultimates — `Meteor Fall`, `Rain of Arrows`):**
   $$\text{UVB}_{\text{burst}} = \frac{E[\text{Dmg}_{\text{ult}}]}{\text{DPS}_{\text{sust, NoUlt}}}$$
   *(Measured in "seconds of sustained DPS compressed into one Ultimate cast". Target: **`4.0s – 8.0s`** of sustained DPS on a `45–75s` CD, i.e., `1.8×–3.0×` a normal 5s burst window, never a 1-shot nuke.)*
2. **Boss DPS Share:**
   $$\text{UVB}_{\text{share}} = \frac{E[\text{Dmg}_{\text{ult}}] / \text{CD}_{\text{ult}}}{\text{DPS}_{\text{sust, boss}}} \in [\mathbf{12\%},\, \mathbf{22\%}] \quad (\text{PROPOSED})$$
3. **Defensive/Support Ultimate Swing (`Unbreakable`, `Divine Sanctuary`):**
   $$\text{UVB}_{\text{def}} = \frac{\text{EffectiveDmgPreventedOrHealed}}{\text{EHP}_{\text{base}}} \in [\mathbf{0.60},\, \mathbf{1.20}], \qquad \text{Uptime}_{\text{ult}} = \frac{\text{Dur}_{\text{ult}}}{\text{CD}_{\text{ult}}} \le \mathbf{10\%}$$

### 2.12. Within-Class Composite Role Power Index (`RPI`)
Used **strictly to compare the 7 Races within the SAME Class** (never across different roles). Each metric $X$ is normalized by the class's 7-race mean $\bar{X}_c$:
$$\text{RPI}(c, r) = \sum_{m} W_{c, m} \cdot \frac{X_m(c, r)}{\bar{X}_{c, m}}$$

| Class | `DPS_sust` Weight | `DPS_burst` Weight | `EHP_active` Weight | `HPS_eff` Weight | `Resource / Utility / M / CC` Weight | Sum |
|---|---:|---:|---:|---:|---:|---:|
| **Vanguard** (Tank/Bruiser) | `0.25` | `0.10` | `0.40` | `0.05` | `0.20` (Poise + CC + Mobility) | `1.00` |
| **Arcanist** (AoE/Control Mage) | `0.40` (ST+AoE) | `0.25` | `0.15` | `0.00` | `0.20` (MP Sustain + CC) | `1.00` |
| **Ranger** (ST/Mobile DPS) | `0.45` (ST) | `0.25` | `0.10` | `0.00` | `0.20` (Mobility + STA + CC) | `1.00` |
| **Warden** (Support/Healer) | `0.15` (Solo) | `0.05` | `0.25` | `0.40` (Party+Solo) | `0.15` (MP Sustain + Cleanse) | `1.00` |

---

## 3. Proposed Guardrails & Acceptance Thresholds (Part VII Criteria)

All Phase 3 consolidated specs and Phase 4/5 `balance_model.py` outputs MUST pass the following quantitative gates before approval.

### 3.1. Guardrail G1 — Cross-Race Parity (Preventing Mandatory Race)
Evaluated independently for each of the 4 Classes across all 7 Races, at **Early (Lv 5)**, **Mid (Lv 25)**, and **Late (Lv 50)** (both Track A & Track B):

| Metric | Target Optimal (`PASS`) | Acceptable (`WARN`) | Hard Rejection (`FAIL`) |
|---|---:|---:|---:|
| Primary Role Output Spread $\frac{\max - \min}{\text{mean}}$ (`DPS` for DPS, `EHP` for Tank, `HPS` for Support) | `≤ 6.0%` | `6.1% – 8.0%` | **`> 8.0%`** (Hard ceiling `10.0%` for extreme elemental-niche scenarios only) |
| Composite Role Power Index (`RPI`) Spread $\frac{\max - \min}{\text{mean}}$ | `≤ 5.0%` | `5.1% – 7.0%` | **`> 7.0%`** |
| **Anti-Dominance Rule** | No single Race ranks `#1` in `RPI` for `≥ 3` of the 4 Classes at any tier. | Ranks `#1` in `3` classes by `< 1.0%` margin. | Ranks `#1` in all `4` classes OR `#1` in `3` classes by `> 2.5%`. |
| **Anti-Trap Rule** | No single Race ranks `#7` (worst) in `RPI` for `≥ 3` of the 4 Classes at any tier. | Ranks `#7` in `3` classes within `2%` of mean. | Ranks `#7` in all `4` classes OR sits `> 5%` below class mean. |

### 3.2. Guardrail G2 — Burst-to-EHP Cap (Anti-One-Shot PvE / PvP Safety)
*(PvP scope is `PENDING_OWNER` per Phase 0 Audit, but enforcing Burst-to-EHP ceilings guarantees safe future PvP duels and healthy PvE boss/elite pacing.)*

| Burst Metric vs Equal-Level, Equal-Track Target | vs Glass-Cannon EHP (`Arcanist`/`Ranger`) | vs Tank EHP (`Vanguard`) | Enforcement Rule |
|---|---:|---:|---|
| Single Non-Ultimate Skill Hit ($E[\text{Dmg}]$ / Crit Hit) | `≤ 25%` (`≤ 35%` on Crit) | `≤ 15%` (`≤ 22%` on Crit) | Prevents random lucky-crit 2-taps. |
| Single Ultimate Hit (Slot 7) | `≤ 45%` (Crit `≤ 60%`) | `≤ 28%` (Crit `≤ 38%`) | Must have `≥ 0.8s` telegraph/windup so `0.4s` Dodge provides counterplay. |
| **5.0s Burst Window (No Ultimate)** | **`≤ 65%` EHP** | **`≤ 40%` EHP** | Prevents uncounterable burst deletes in normal skirmishes. |
| **5.0s Burst Window (With Ultimate + Racial Buff)** | **`≤ 85%` EHP** | **`≤ 52%` EHP** | **Hard Anti-One-Shot Gate**: No legal 5s combo may deal `≥ 100%` equal-level EHP! |

### 3.3. Guardrail G3 — Resource Sustainability & Anti-Infinite-Loop Caps

| Dimension | Threshold (`PROPOSED`) | Rationale |
|---|---|---|
| **Spam Exhaustion (`T_OOM` / `T_OOS`)** | **`12.0s ≤ T_OOM/T_OOS ≤ 22.0s`** under zero-weave off-cooldown spam | Prevents mindless skill-bar mashing (`> 25s` = infinite spam; `< 10s` = unfun resource starvation). |
| **Weave Rotation Sustainability (30s)** | `NetBalance_30s ≥ 35%` of Max Pool when weaving Basic Attacks + 2 Dodges/30s (sustains `≥ 45–60s`) | Rewards Soulslike pacing and Slot 1 weaving during 2–3 min boss fights. |
| **Dodge STA Reserve Floor** | Full `MaxSTA` supports **`3` to `5` consecutive Dodges** at Early Lv 5, and **`≤ 8` Dodges** at Late Lv 50 (further gated by Dodge CD) | Guarantees Dodge is always reactive, never infinitely spammable via late-game `AGI -> STA` bloat. |
| **Passive Regen vs M2.1 Option A (`30s` Flush)** | Combat regen MUST halt dirty-flagging once `current == max` (`restore()` no-op when full) | Prevents idle players from causing unnecessary SQLite dirty flushes every `30s`. |
| **Additive DR / Invulnerability Cap** | Active DR buffs MUST stack **multiplicatively** ($1 - \prod(1-\text{dr}_i)$) with a **Hard Cap `≤ 75%` total DR** (excluding `0.4s` Dodge i-frames & `Unbreakable` peak window); **Max Invulnerability/≥80% DR Uptime `≤ 12%`** over 60s | Blocks `Vanguard (Iron Wall + Counter Stance + Unbreakable)` + `Dwarf (Mountain Stance)` permanent-immunity chains. |
| **Effective CDR Cap & `Elven Focus` Rule** | Global CDR **Hard Cap `≤ 35%`**; `Elven Focus (-15% CD)` SHOULD either exclude Slot 7 Ultimate OR cap at `min(15% CD, 10s)` | Prevents High Elf from becoming mandatory for Ultimate-centric classes (`Arcanist`, `Warden`). |
| **Concurrent Shield Cap** | Active shield pool (`Arcane Shield + Sacred Shield + Celestial Blessing`) capped at **`≤ 50%` of target `MaxHP`** | Blocks infinite Warden + Seraphim shield stacking. |
| **Solo Self-Sustain Ceiling** | `Warden` / `Vanguard` `SelfSustainRatio ≤ 0.65` vs Solo Boss raw post-mit DPS (Zero-Dodge) | Forces Soulslike dodging even for Tank/Healer; prevents AFK-facetanking bosses. |

### 3.4. Guardrail G4 — Class Role Differentiation Envelopes (`PROPOSED`)
Normalized against Reference Pure DPS (`Arcanist`/`Ranger` mean ST DPS = `100%`, `Arcanist`/`Ranger` mean Physical EHP = `100%`):

| Class | ST Sustained DPS | AoE (3-Target) DPS | Physical EHP (Base / Active) | Magical EHP (Base / Active) | Solo Boss TTK (`N=1`) | Party Support (`HPS_eff`, `N=5`) |
|---|---:|---:|---:|---:|---:|---|
| **Ranger** | **`100% – 108%`** | `75% – 95%` | `95% – 105%` | `95% – 105%` | `90 – 140s` | None |
| **Arcanist** | **`90% – 98%`** | **`130% – 160%`** | `90% – 100%` / `110% – 125%` (Shield) | `100% – 115%` | `95 – 150s` | Self-shield + CC |
| **Vanguard** | **`65% – 78%`** | `75% – 95%` | **`150% – 165%` / `185% – 220%`** | `125% – 145%` / `150% – 175%` | `120 – 180s` | Frontline peel + CC + Poise `≥ 150%` |
| **Warden** | **`55% – 68%`** | `60% – 80%` | `120% – 135%` | **`135% – 150%` / `160% – 185%`** | `150 – 210s` | Covers **`60% – 80%`** of unavoidable `N=5` party incoming DPS |

### 3.5. Guardrail G5 — Stat Growth Targets & Fix for `StatConfig.baseStatsForLevel` `CRIT` Bug

#### A. Diagnosis of the M2.1 Baseline Bug (`CONFIRMED` from `StatConfig.java` L169–L181 & `StatType.java` L19)
`StatConfig.baseStatsForLevel(int level)` currently executes:
```java
double bonus = effectiveExtraLevels * perLevelStatGrowth;
for (StatType type : StatType.values()) {
    double raw = baseStats.get(type) + bonus;
    scaled.put(type, type.clamp(Double.isFinite(raw) ? raw : type.getMaxValue()));
}
```
Because `CRIT` is a percentage clamped to `[0.0, 100.0]` while the other 8 stats are uncapped ratings `[0.0, 1_000_000.0]`:
- **`Calculated` Failure:** At Lv 50 (`effectiveExtraLevels = 49`), setting `per-level-stat-growth = 2.0` yields `CRIT = min(100.0, 5.0 + 49 × 2.0) = 100.0%` for **every class and race naked**! Even `per-level-stat-growth = 1.0` yields `54.0%` naked CRIT, destroying Ranger's `CRIT` primary stat identity, Beastfolk's `Predator Instinct (+12% CRIT)`, Human's `+3% CRIT`, and M3 Amethyst Runes.

#### B. Proposed Backward-Compatible Fix for `stats.yml` (`PROPOSED`, `PENDING_OWNER`)
1. **Separate `CRIT` from linear rating growth:** Update `StatConfig` in M2.2 to read an optional `scaling.per-level-stat-growth-overrides` (or `per-level-growth.<stat>`) map, falling back to `scaling.per-level-stat-growth` for the 8 rating stats (`STR, INT, VIT, AGI, DEX, WIS, DEF, RES`) while defaulting `CRIT` growth to `0.10` (or `0.0`) per level!
   - **Target `CRIT` Progression Envelope:** Naked base `CRIT` at Lv 50 MUST remain **`≤ 15%`** (e.g., `5.0 + 49 × 0.10 = 9.9%`), Ranger Class + Lv 50 naked **`≤ 25%`**, and fully geared Late-Game Ranger (Track B + Runes + `Predator Instinct`) **`≤ 75% – 85%`** (never passively hitting the `100%` hard clamp without extreme min-maxing).
2. **Resolve `config.yml` vs `config/stats.yml` duplication:** Designate `config/stats.yml` as the single source of truth for base stats/resources (deprecating duplicate keys in `config.yml` L13–L26).

#### C. Proposed Target Ranges for `stats.yml` Scaling & `classes.yml` Modifiers (`PROPOSED`, `PENDING_OWNER`)

| `config/stats.yml` Key | Current M2.1 (`PLACEHOLDER`) | Proposed Target Value (Acceptable Band) | Mathematical Effect Across Lv 1 → Lv 5 → Lv 25 → Lv 50 |
|---|---:|---:|---|
| `base-stats` (8 rating stats / `crit`) | `10.0` / `5.0` | Keep **`10.0` / `5.0`** | Preserves M1/M2.1 defaults cleanly. |
| `base-resources` (`hp/mp/sta/poise`) | `100/50/100/50` | Keep **`100/50/100/50`** | Preserves M1/M2.1 defaults cleanly. |
| `scaling.per-level-stat-growth` (8 rating stats) | `0.0` | **`2.0`** (`[1.5, 2.5]`) | Rating stats grow `10 → 18 → 58 → 108` (`6.0×` from Lv 5 to Lv 50). |
| `scaling.per-level-crit-growth` *(NEW key)* | *(missing)* | **`0.10`** (`[0.0, 0.15]`) | Naked CRIT grows `5.0% → 5.4% → 7.4% → 9.9%` (zero clamp collision). |
| `scaling.vit-to-hp` | `0.0` | **`10.0`** (`[8.0, 12.0]`) | Naked HP grows `200 → 280 → 680 → 1,180` (`4.21×` from Lv 5 to Lv 50). |
| `scaling.wis-to-mp` | `0.0` | **`4.0`** (`[3.0, 5.0]`) | Naked MP grows `90 → 122 → 282 → 482` (`3.95×` from Lv 5 to Lv 50). |
| `scaling.agi-to-sta` | `0.0` | **`1.0`** (`[0.8, 1.5]`) | Naked STA grows `110 → 118 → 158 → 208` (prevents late-game infinite dodge!). |
| `scaling.def-to-poise` | `0.0` | **`2.0`** (`[1.5, 2.5]`) | Naked Poise grows `70 → 86 → 166 → 266` (`3.09×` from Lv 5 to Lv 50). |

#### D. `classes.yml` Modifier Structure Recommendation (100% M2.1 Compatible!)
Because `ClassModifierRegistry.java` ALREADY loads `stat-modifiers.{flat, percent}` and `resource-modifiers.{flat, percent}` with `final = (base + sumFlat) * (1 + sumPercent)`:
- **Avoid flat-only modifiers** (strong at Lv 5, irrelevant at Lv 50) and **avoid percent-only on `CRIT`** (`+20%` of `5.0` is only `+1.0%` CRIT!).
- **Recommended Hybrid Pattern (`PROPOSED` Target Envelopes for Phase 2/3 calibration):**
  - **Vanguard (`STR, VIT, DEF`):** Small flat Lv 1 identity (`+2 STR, +3 VIT, +3 DEF`, `+20 HP, +15 POISE`) + scaling percent (`+15% STR, +20% VIT, +25% DEF`, `+10% HP, +15% POISE`).
  - **Arcanist (`INT, WIS`):** Flat (`+3 INT, +2 WIS`, `+15 MP`) + percent (`+22% INT, +18% WIS`, `+15% MP`).
  - **Ranger (`DEX, AGI, CRIT`):** Flat (`+3 DEX, +2 AGI, +7.0 CRIT`, `+10 STA`) + percent (`+20% DEX, +18% AGI`, `+10% STA`). *(Flat `+7.0` CRIT guarantees meaningful crit identity from Lv 1 to Lv 50!)*
  - **Warden (`WIS, VIT, RES`):** Flat (`+3 WIS, +2 VIT, +3 RES`, `+15 MP, +10 HP`) + percent (`+22% WIS, +15% VIT, +25% RES`, `+15% MP, +5% HP`).

#### E. Verification of Reference Progression Stability (`Calculated`, Track A Naked, $K=100$)
*(Verified deterministically via Python against `CharacterStats.java` order-of-operations)*:

| Class | Lv 5 `HP` / `EHP_p` / `EHP_m` | Lv 25 `HP` / `EHP_p` / `EHP_m` | Lv 50 `HP` / `EHP_p` / `EHP_m` | Lv 50 `MP` / `STA` / `Poise` / `CRIT` | Ratio Stability (Lv 5 → Lv 50) |
|---|---|---|---|---|---|
| **Vanguard** | `409` / `517` / `483` | `937` / `1,652` / `1,481` | `1,597` / `3,813` / `3,322` | `482` / `208` / `394` / `9.9%` | `EHP_p / DPS` stays **`1.56× → 1.54× → 1.55×`**! |
| **Arcanist** | `280` / `330` / `330` | `680` / `1,074` / `1,074` | `1,180` / `2,454` / `2,454` | `672` / `208` / `266` / `9.9%` | `MP` stays **`1.39×–1.50×`** base across all tiers. |
| **Ranger** | `280` / `330` / `330` | `680` / `1,074` / `1,074` | `1,180` / `2,454` / `2,454` | `482` / `264` / `266` / `16.9%` | `CRIT` stays **`+7.0%`** ahead; `STA` **`1.25×`** base. |
| **Warden** | `357` / `421` / `451` | `840` / `1,327` / `1,481` | `1,444` / `3,003` / `3,447` | `698` / `208` / `266` / `9.9%` | `EHP_m / DPS` stays **`1.36× → 1.38× → 1.40×`**! |

---

## 4. Reproducible Python Model Architecture Plan (`04_balance_analysis/balance_model.py`)

In Phase 4 (and re-executed on every Phase 5 revision), Agent 05 will implement a self-contained, zero-dependency Python 3 script at `design_workspace/M2_2_GAME_DESIGN_COUNCIL/04_balance_analysis/balance_model.py`.

### 4.1. Design Principles
- **Zero External Dependencies:** Pure Python 3 standard library (`dataclasses`, `enum`, `math`, `csv`, `json`, `argparse`, `pathlib`, `statistics`) — guaranteed deterministic execution on Windows without `pip` fragility.
- **Single Source of Truth Config:** All consolidated Phase 3/5 parameters (`stats.yml`, `races.yml`, `classes.yml`, `skills.yml`, `combat_params`) stored in structured dataclasses / embedded JSON manifest with explicit provenance tags (`CONFIRMED` / `PROPOSED` / `Estimated`).
- **Bit-for-Bit Java Formula Parity:** `StatEngine` replicates `CharacterStats.java` L44–L160 (including modifier ID deduplication, `FLAT → PERCENT` order, `Math.max(0.0, 1.0 + sumPercent)`, and `StatType`/`ResourceType` clamps).
- **Epistemic Tagging in Outputs:** Every generated CSV header and report table explicitly marks outputs as `Calculated` (deterministic analytical math), never `Measured`.

### 4.2. Module Architecture Inside `balance_model.py`
```text
balance_model.py
├── 1. Schema & Config Layer
│   ├── StatType, ResourceType, ElementType, TargetType (Enums)
│   ├── StatConfigSpec, ClassSpec, RaceSpec, SkillSpec, CombatRulesSpec
│   └── GearTrackSpec (Track A: Naked M2.2 | Track B: Projected M3)
├── 2. StatEngine (Exact M2.1 CharacterStats.java mirror + CRIT growth fix)
│   └── compute_character_stats(class_id, race_id, level, gear_track) -> ComputedProfile
├── 3. CombatEngine (Exact M2.2 DamageCalculator mirror)
│   ├── mitigation_c(def_or_res, level, element_mod) -> float
│   ├── expected_crit_mult(crit_pct, crit_dmg_mult) -> float
│   └── expected_skill_effect(profile, skill, target_spec, active_buffs) -> EffectBreakdown
├── 4. DeterministicTimelineEngine (dt = 0.05s = 1 Paper tick)
│   ├── simulate_burst_5s(profile, include_ult: bool) -> BurstResult
│   ├── simulate_sustained_30s(profile, mode: "WEAVE_PVE"|"WEAVE_BOSS"|"SPAM", targets: int) -> SustainedResult
│   └── compute_spam_exhaustion_time(profile) -> (t_oom, t_oos)
├── 5. SurvivabilityAndUtilityEngine
│   ├── compute_ehp_suite(profile, active_rotation) -> EHPResult (phys, mag, frost, active, dodge_adj[0/0.35/0.70], poise)
│   ├── compute_sustain_suite(profile, sustained_res) -> SustainResult (Solo N=1 & Party N=5 HPS/SPS/SelfSustainRatio)
│   └── compute_scores(profile, burst, sustained, ehp) -> UtilityResult (RE, CDE, M_score, CC_score, UVB, RPI)
├── 6. GuardrailAuditor (Automated Part VII Gate Engine)
│   ├── audit_g1_race_parity(results_by_tier_class) -> List[AuditFinding]
│   ├── audit_g2_burst_to_ehp(results) -> List[AuditFinding]
│   ├── audit_g3_resource_and_loops(results) -> List[AuditFinding]
│   ├── audit_g4_class_envelopes(results) -> List[AuditFinding]
│   └── audit_g5_stat_caps(results) -> List[AuditFinding]
└── 7. Verification & Exporters
    ├── run_self_tests() (asserts Java parity, CRIT <= 100, no NaN/Inf, deterministic repeatability)
    ├── export_csv("balance_results_28_combos.csv")  # 28 combos × 3 tiers × 2 tracks = 168 rows
    └── emit_markdown_summary() -> feeds QUANTITATIVE_BALANCE_ANALYSIS.md
```

### 4.3. Standardized Output Schema (`balance_results_28_combos.csv`)
Each row represents one deterministic evaluation tuple `(tier, level, gear_track, class, race)`:
- **Identifiers:** `tier`, `level`, `gear_track`, `class`, `race`
- **Final Stats & Resources:** `str`, `int`, `vit`, `agi`, `dex`, `wis`, `def`, `res`, `crit_pct`, `max_hp`, `max_mp`, `max_sta`, `max_poise`
- **Offense:** `dps_burst_5s_noult`, `dps_burst_5s_ult`, `dps_sust_30s_st`, `dps_sust_30s_boss_ult`, `dps_sust_30s_aoe3`, `basic_attack_share`, `ttk_mob_s`, `ttk_elite_s`, `ttk_boss_solo_s`
- **Defense:** `ehp_phys_base`, `ehp_mag_base`, `ehp_frost_base`, `ehp_phys_active`, `ehp_dodge_avg`, `max_dr_stacked_pct`, `def_uptime_pct`, `poise_stability_idx`
- **Sustain & Resource:** `hps_eff_solo`, `hps_eff_party5`, `self_sustain_ratio`, `t_oom_spam_s`, `t_oos_spam_s`, `net_mp_30s_pct`, `net_sta_30s_pct`, `avg_re_dmg`, `max_consec_dodges`
- **Utility & Composite:** `mobility_score`, `cc_score_mob`, `cc_score_boss`, `uvb_burst_s`, `uvb_dps_share`, `rpi_score`, `rpi_rank_in_class`, `burst5s_to_glass_ehp_pct`, `guardrail_status`, `guardrail_flags`

---

## 5. Early Numerical Risks Flagged from Baseline Audit

Before reading any other specialist proposal, deterministic baseline analysis already reveals **8 concrete numerical risks** that Phase 2 Cross-Review MUST interrogate:

| ID | Risk | Severity | Baseline Evidence & Quantitative Proof (`Calculated`) | Required Phase 2/3 Resolution |
|---|---|---|---|---|
| **R-01** | **`StatConfig` Uniform `CRIT` Level Growth Bug** | **CRITICAL** | `StatConfig.java` L176 adds `(level-1) * perLevelStatGrowth` to `CRIT`. Any growth `≥ 2.0` hits `CRIT = 100.0%` clamp at Lv 50. | Separate `CRIT` growth (`0.0–0.15/lv`) in M2.2 `StatConfig` proposal (§3.5.B). |
| **R-02** | **`Human` Multiplicative `+3% CRIT` Dilution** | **HIGH** | Under `CharacterStats.java`, `Human` `+3%` on `CRIT=5.4%` (Lv 5) → `5.56%` (**`+0.079%` DPS**); at Lv 50 `9.9%` → `10.20%` (**`+0.141%` DPS**). Meanwhile `DEF/RES +3%` gives `+0.46%` to `+1.56%` EHP. | Either rely on `Human Resolve` (`+8% DMG, 5s`) with a crisp CD to carry Human's offensive parity, OR escalate to Owner whether Human "+3% secondary stats" should use flat/alternate stats. |
| **R-03** | **`Drakari` Cross-Class Passive Asymmetry (`+4% Fire DMG / -3% Frost RES`)** | **HIGH** | In Blueprint II.5, only `Arcanist` has Fire-named skills (`Flame Burst`, `Meteor Fall`). On `Vanguard`/`Ranger`/`Warden`, `+4% Fire DMG` yields **`0.0%`** DPS gain while `-3% Frost RES` still penalizes EHP — risking G1 Anti-Trap failure unless `Dragon Roar` carries strong universal value or Fire imbues/tags exist. | Audit `Dragon Roar` scaling/CD carefully in Phase 2; verify Drakari `RPI` across all 4 classes stays within `≤ 7%` spread. |
| **R-04** | **`High Elf` (`Elven Focus -15% CD`) Ultimate Abuse** | **HIGH** | Applying `-15%` CD to a `60–90s` Ultimate saves `9.0–13.5s` per cast (`~18%` Ultimate uptime/DPS jump), creating a huge gap vs `Human Resolve` on Ultimate-heavy classes. | Propose excluding Slot 7 Ultimates from `Elven Focus` OR capping saved seconds (e.g., `max 10s`), verified in Phase 4. |
| **R-05** | **`Vanguard` + `Dwarf` DR / Invulnerability Stacking** | **CRITICAL** | `Iron Wall` + `Counter Stance` + `Unbreakable` + `Mountain Stance (-20% DR, 4s)`. If DR stacks additively, player can approach `100%` damage immunity or chain defensive uptime `> 50%`. | Enforce multiplicative DR stacking, `≤ 75%` hard DR cap, and `≤ 12%` near-immunity uptime (G3). |
| **R-06** | **`Umbrakin` `+4% Né tránh` Interpretation Divergence** | **MEDIUM-HIGH** | Passive `4%` RNG evade yields `+4.17%` EHP (higher than Dwarf's `+0.76%–2.60%` PhysEHP across ALL damage types, though offset by `-3%` healing received) AND conflicts with Soulslike skill-based dodging. Dodge-based interpretation (e.g., `-STA` or `-CD` on Dodge) aligns better with Soulslike feel but must not exceed G3 dodge limits. | Require Combat Designer (Agent 01) & Race Designer (Agent 03) to converge on one unambiguous formula in Phase 2/3. |
| **R-07** | **`Warden` Solo Clearability vs `N=5` Party Over-Healing** | **HIGH** | Blueprint IV.1 demands Solo Bosses are clearable, while IV.2 scales `N=5` Boss HP by `3.60×` and Damage by `1.60×`. AoE party heals (`Purifying Wave`, `Divine Sanctuary`, `Celestial Blessing`) scale `5×` in value in Party while `SelfSustainRatio` in Solo could let Warden AFK-facetank if overtuned. | Enforce `Warden` Solo ST DPS `55%–68%` of Pure DPS (`TTK 150–210s`), `SelfSustainRatio ≤ 0.65`, and concurrent Shield Cap `≤ 50% MaxHP` (G3/G4). |
| **R-08** | **`AGI → STA` Late-Game Dodge Inflation** | **MEDIUM** | If `agi-to-sta` is set too high (e.g., `≥ 3.0`), Lv 50 `MaxSTA` exceeds `420–600+`, allowing `15–25` rapid dodges if Dodge CD is short, trivially bypassing Soulslike stamina discipline. | Keep `agi-to-sta ∈ [0.8, 1.5]` (recommended `1.0`) and pair with explicit Dodge CD + STA regen pause during dodge recovery. |

---

## 6. Pending Owner Decisions (`PENDING_OWNER`)
1. Confirm Dual-Track Gear Normalization assumptions (Track B M3 proxy stat budgets) for Late-Game stress testing.
2. Confirm PvP scope (`Enabled / Duel-Only / Disabled`) — Guardrail G2 (`Burst_5s_WithUlt ≤ 85% EHP`) is proposed as a universal safety cap regardless, but PvP-specific CC DR or damage scaling would require an explicit PvP ruleset if enabled.
3. Approve `StatConfig` schema extension separating `CRIT` per-level growth (`0.0–0.15/lv`) from the 8 rating stats (`~2.0/lv`) and consolidating `base-stats` exclusively in `config/stats.yml`.
4. Approve whether `Elven Focus (-15% CD)` applies to Slot 7 Ultimates or is restricted to Slots 2–5 / capped.
5. Confirm `Human` "+3% secondary stats" (`DEF/CRIT/RES` multiplicative vs revised formula) once Phase 4 quantifies exact 28-combo spread.
