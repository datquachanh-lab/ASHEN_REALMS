# PHASE 2 – CROSS-REVIEW: COMBAT DESIGNER ON CLASS DESIGN PROPOSAL

**Document ID:** `review_combat_on_class.md`  
**Reviewer:** Agent 01 – Combat Designer (`combat-designer`)  
**Target Reviewed:** `01_independent_proposals/02_class_design_proposal.md` (Agent 02 – Class Designer)  
**Cross-Checked Against:** `01_independent_proposals/01_combat_foundation_proposal.md`, `01_independent_proposals/06_qa_threat_model_proposal.md` (`G-01`–`G-15`), `CharacterStats.java`, `CharacterResources.java`, `MASTER_BLUEPRINT.md`  
**Status:** `PHASE 2 CROSS-REVIEW` (Design-Only; all math is `Calculated` analytically from M2.1/M2.2 formulas—no live simulation executed)

---

## 1. Executive Verdict

Agent 02's Class Design Proposal establishes strong, distinct Soulslike identities for all 4 classes (`Vanguard`, `Arcanist`, `Ranger`, `Warden`), clean Solo/Pre-M6 fallbacks, and thoughtful class passives. However, cross-auditing `02_class_design_proposal.md` against `01_combat_foundation_proposal.md`, M2.1 `CLAMP_CURRENT` semantics, and QA Guardrails (`G-01`–`G-15`) reveals **9 concrete mechanical, numerical, and exploit discrepancies** that MUST be corrected in Phase 3–4 before locking M2.2:

| ID | Severity | Area | Core Discrepancy Found |
|---|---|---|---|
| **CR-01** | `CRITICAL` | Warden MP Loop (`G-09`) | Slot-1 `+4 MP/s` + `Shield Rebuke` + in-combat MP regen creates a **net-positive infinite sustain loop** (`+5.5 MP/s` vs `4.39 MP/s` spend at Lv 1; far worse at Lv 50). |
| **CR-02** | `CRITICAL` | Vanguard DR Stacking (`G-07`) | `Iron Wall (-45%) + Unbreakable (-40%) + Mountain Stance (-20%)` reaches **`73.6%` Buff-DR** (violating QA `G-07` `65%` cap) and leaves `C(DEF)` vs Buff-DR cap scope ambiguous. |
| **CR-03** | `CRITICAL` | `Guardian Bond` Recursion & Double Mitigation (`G-09`) | Missing `DamageFlag.REDIRECTED_BOND` 1-hop anti-recursion guard (`StackOverflowError` on `A <-> B`) and risks double-mitigating damage through both Ally & Warden `DEF/RES`. |
| **CR-04** | `HIGH` | `Shadow Step` vs Dodge i-Frames (`G-02`, `G-08`) | `0.5s` shared lockout from Dodge start allows `0.65s` i-frames in `0.75s` (`86.7%` uptime); `Deadeye Rhythm` shaves CD to `~8s`; missing LOS/wall/vertical bounds. |
| **CR-05** | `HIGH` | Temporary Poise Buffs vs `CLAMP_CURRENT` | `+25/+30 Temporary Poise` on `Heavy Strike` / `Arcane Shield` breaks under M2.1 `CLAMP_CURRENT` (increasing `MaxPoise` does not add `currentPoise` without free-heal side effects). |
| **CR-06** | `HIGH` | `classes.yml` × `stats.yml` Double-Dipping | Combining `classes.yml` stat% AND resource% with `vit-to-hp=10` / `def-to-poise=1.5` spikes Lv 1 Vanguard Phys EHP to **`2.01x`** Arcanist and Poise to **`2.35x`**. |
| **CR-07** | `MEDIUM` | Scaling Stat Ambiguities | `Shield Bash` on `DEF` creates Tank-Bruiser double-dip; Warden Slot-1 `"Holy/Physical"` tag is ambiguous for `DEF` vs `RES`; Arcanist Slot-1 vs Slot-2 gap needs sharpening. |
| **CR-08** | `MEDIUM` | Boss CC / Stagger & `Precise Shot` Compatibility (`G-10`) | `Counter Stance` (`1s Stagger`) & `Meteor Fall` (`1.2s Knockdown`) must convert to Boss Poise damage; `Precise Shot` Root-crit synergy breaks on Root-immune Bosses unless keyed to `Trapped` mark. |
| **CR-09** | `MEDIUM` | Shield Cap, `D_mod` Bucket & Pre-M6 Target Cap (`G-09`, `G-11`, `G-15`) | Shield cap `40%` (`02`) vs `50%` (`01`) needs alignment; passive damage bonuses must use additive `D_mod` bucket; `Purifying Wave`/`Divine Sanctuary` need `cleanseable: true` & `<= 5` target caps. |

---

## 2. Detailed Technical & Mathematical Audit

### CR-01 (`CRITICAL`): Warden Infinite MP Sustain Loop (`02` §5.1, §5.3, §5.4 vs QA `G-09`)

- **Observed Design (`02_class_design_proposal.md` L337, L352, L359–362):**
  - Warden Slot 1 restores **`+4 MP` on hit (`1.0s` ICD)** → up to **`+4.00 MP/s`**.
  - Passive `Shield Rebuke` restores **`+6 MP`** (`3.0s` ICD) when `Sacred Shield` absorbs/expires after a hit.
  - Core sustain skills: `Healing Light` (`22 MP / 8s CD = 2.75 MP/s`), `Sacred Shield` (`24 MP - 6 MP Rebuke = 18 MP / 11s CD = 1.64 MP/s`).
- **Calculated MP Audit (`Calculated`):**
  - **Core Heal + Shield Sustain Cost:** `2.75 + 1.64 = 4.39 MP/s`.
  - **Income at Lv 1:** Slot 1 melee weave (`+4.00 MP/s`) + in-combat passive MP regen from `01_combat_foundation_proposal.md` (`2.0 + 1.5% MaxMP/s = 3.5–5.3 MP/s`, active ~35% of the time between casts = `+1.5 MP/s`) = **`+5.50 MP/s` income → `+1.11 MP/s` NET POSITIVE!**
  - **Income at Lv 50 (`MaxMP ~1,350`):** Passive regen (`22.3 MP/s` even at 25% uptime = `+5.6 MP/s`) + Slot 1 (`+4.0 MP/s`) = **`+9.6 MP/s` vs `7.40 MP/s` (all 4 non-Ult skills on CD!) = INFINITE MP!**
  - **Violation:** Directly violates QA `G-09` (`TM-B04`: sustained heal/shield spam MUST be net-negative MP and drain pool within `30–45s`).
- **Concrete Joint Correction (Applies to BOTH `02` Class Design AND `01` Combat Regen!):**
  1. **Tighten Slot-1 On-Hit Recovery (`02`):** Change Warden & Arcanist Slot-1 MP restore from `+4 MP (1.0s ICD)` to **`+3 MP (1.5s ICD)`** (`max 2.0 MP/s` under continuous hit uptime). Apply the same discipline to Vanguard Slot-1 STA (`+3 STA, 1.5s ICD`, and explicitly do NOT bypass the `1.5s` STA regen pause).
  2. **Adjust Warden Sustain Costs (`02`):** Raise `Healing Light` to **`28 MP` (`8s` CD = `3.50 MP/s`)**, `Sacred Shield` to **`30 MP` (`12s` CD)**, and reduce `Shield Rebuke` refund from `6 MP` to **`4 MP`** (net `26 MP / 12s = 2.17 MP/s`). Core heal+shield spend = **`5.67 MP/s`**.
  3. **Fix In-Combat MP Regen Scaling (`01` Self-Correction for Phase 3):** Because skill costs are flat across levels, `01`'s `1.5% MaxMP/s` in-combat regen scales too aggressively at Lv 50. Propose updating `01` in Phase 3 to **`1.5 + 0.5% MaxMP/s`** with a **`3.0s` MP-spend regen delay** (casting any spell every `< 3.0s` pauses passive MP regen entirely—true RPG casting discipline!).
  - **Re-Verified Math (`Calculated`):** Under nonstop heal+shield spam (`5.67 MP/s`, passive regen paused by `3.0s` delay) with optimal melee weaving (`+2.00 MP/s`), net drain = **`-3.67 MP/s`** → drains Lv 1 Warden (`~140 MP`) in **`38s`**, and forces Lv 50 Wardens to pause casting for `3s+` windows to tap `WIS` regen!

---

### CR-02 (`CRITICAL`): Vanguard DR Stacking Overflow & Ambiguous Cap Scope (`02` §2.4, §2.6 vs `01` §1.6 & QA `G-07`)

- **Observed Design (`02_class_design_proposal.md` L194, L196, L210):**
  - `Iron Wall`: `-45%` incoming damage (`4s / 16s CD`).
  - `Unbreakable`: `-40%` incoming damage (`6s / 55s CD`).
  - Global cap stated as `<= 75% total DR` (L196, L210), without clarifying whether `C(DEF)` is inside or outside that `75%`.
- **Calculated Discrepancy (`Calculated`):**
  1. **If `75%` includes `C(DEF)`:** A Lv 50 geared Vanguard (`DEF ~320`) already has `68.1%` physical DR from `C(DEF)` alone (`150/470 = 0.319`). Capping total DR at `75%` reduces `Iron Wall` + `Unbreakable` to a measly `6.9%` net effect—making Vanguard's defensive kit dead weight in endgame!
  2. **If `75%` is Buff-DR separate from `C(DEF)`:** Combining `Iron Wall (45%) + Unbreakable (40%) + Dwarf Mountain Stance (20%)` multiplicatively gives `1 - (0.55 × 0.60 × 0.80) = 73.6%` Buff-DR. That **breaches QA `G-07` (`<= 65%` Buff-DR cap)** AND pushes total combined reduction (`0.319 × 0.264 = 0.084` → `91.6%` total DR) past `01_combat_foundation_proposal.md`'s `90%` combined hard floor (`D_mod` / `C * BuffDR >= 0.10`)!
  3. **Sequential Uptime Risk (`TM-B02`):** `Iron Wall (4/16 = 25%) + Counter Stance (1.2/11 = 10.9%) + Mountain Stance (4/25 = 16%) + Unbreakable (6/55 = 10.9%)` = **`62.8%`** raw active defensive uptime before adding Dodge i-frames!
- **Concrete Correction:**
  1. **Two-Tier Explicit Mitigation Cap Contract:**
     - **Tier 1 (Stat Armor `C`):** `C(DEF/RES) = max(0.20, 150 / (150 + A_eff))` (`<= 80%` stat DR).
     - **Tier 2 (Active Buff DR `D_taken`):** Strictly multiplicative `Π(1 - DR_i)` with QA `G-07` **hard cap `<= 65%` Buff-DR** (`Π >= 0.35`), plus a global **combined floor `C × Π(1 - DR_i) >= 0.12`** (max `88%` combined non-immune reduction—replaces `01`'s `0.10` floor for cleaner parity).
  2. **Re-Tune Vanguard Buff Values & CDs:**
     - `Iron Wall`: **`-35%` incoming damage** (`4.0s / 18s CD`, `-25%` move speed; Party ally aura `-15%` within `4.5m`).
     - `Unbreakable`: **`-35%` incoming damage** (`5.0s / 60s CD`).
     - `Counter Stance`: `1.2s` window / **`13s` CD**, **`max 1 counter proc per cast`**, **cannot parry `UNBLOCKABLE` red telegraphs** (explicitly per QA `G-07`).
  - **Re-Verified Math (`Calculated`):** `Iron Wall + Mountain Stance` = `1 - (0.65 × 0.80) = 48.0%` Buff-DR; `Iron Wall + Unbreakable + Mountain Stance` = `1 - (0.65 × 0.65 × 0.80) = 66.2%` → smoothly capped at `65%`. Non-Ult uptime (`Iron Wall + Counter + Mountain`) drops from `51.9%` to **`44.7%`**, leaving real Soulslike danger windows.

---

### CR-03 (`CRITICAL`): `Guardian Bond` Recursion Crash & Double Armor Mitigation (`02` §5.4 vs QA `G-09`)

- **Observed Design (`02_class_design_proposal.md` L362):**
  - `Guardian Bond`: Redirects `25%` of ally's incoming damage to Warden ("mitigated by Warden's `DEF/RES`; auto-breaks if Warden `< 20% HP`").
- **Two Critical Bugs Found:**
  1. **Infinite Recursion (`TM-B04` / `G-09`):** Missing the `DamageFlag.REDIRECTED_BOND` 1-hop flag and mutual-bond rejection (`A <-> B` or `A -> B -> C -> A`). If two Wardens bond each other, a single hit triggers infinite recursive redirection (`StackOverflowError`).
  2. **Double Mitigation Exploit (`Calculated`):** If Ally B takes `100` raw damage → mitigated by Ally B's `DEF` (`C = 0.50`) to `50` → `25%` (`12.5`) is sent to Warden AND mitigated *again* by Warden's `DEF/RES` (`C = 0.50`) to `6.25`, total damage taken drops from `50` to `37.5 + 6.25 = 43.75` (`12.5%` phantom extra DR on top of `+15% DEF/RES`!).
- **Concrete Correction:**
  - Split redirection at **Step 5 of `DamageCalculator` (pre-mitigation raw damage)**: Ally B mitigates `75%` of raw damage using Ally B's `DEF/RES`; Warden receives `25%` of raw damage tagged **`DamageFlag.REDIRECTED_BOND`** and mitigates it using Warden's `DEF/RES` (strict 1-hop: `REDIRECTED_BOND` can NEVER trigger another `Guardian Bond`, Counter Stance, or Poise Break).
  - Enforce **max 1 incoming bond per target**, reject self-bond and mutual loops, and auto-break at `distance > 14m` or `Warden HP < 20%`.

---

### CR-04 (`HIGH`): `Shadow Step` i-Frame Stacking, `Deadeye Rhythm` CD Collapse & Missing Bounds (`02` §4.3–4.4 vs `01` §2 & QA `G-02`/`G-08`)

- **Observed Design (`02_class_design_proposal.md` L296, L307):**
  - `Shadow Step`: `6.5m` instant dash/blink, `20 STA`, `13s` CD, **`0.25s` evasion frames**, `+15%` Move Speed (`2s`), **`0.5s` shared lockout** with Dodge.
  - `Deadeye Rhythm`: Crit or Trapped hit (`1.5s` ICD) restores `+6 STA` and reduces `Shadow Step` CD by **`1.0s`**.
- **Discrepancies & Exploits (`Calculated`):**
  1. **I-Frame Chaining Loophole:** Dodge has `0.40s` i-frames (`t = 0.00..0.40s`). A `0.50s` lockout from Dodge activation allows `Shadow Step` at `t = 0.50s` (`0.25s` i-frames → `0.50..0.75s`). Result: **`0.65s` of i-frames inside `0.75s` (`86.7%` invulnerability!)**, trivially bypassing multi-hit Boss flurries!
  2. **Mobility CD Collapse:** A Lv 50 Ranger (`40–55%` CRIT + 5-hit `Rapid Volley`) triggers `Deadeye Rhythm` every `1.5s` ICD → shaves `5.0s` over `8s`, cutting `Shadow Step` CD from `13s` to **`~8s`** (`~6.8s` with `Elven Focus`).
  3. **Missing Terrain / LOS Guards (QA `G-08`):** Raw `6.5m` blink without LOS, bounding-box check, and vertical cap (`<= 1.5` blocks) enables blinking through 1-block Boss arena doors or onto unreachable pillars (`TM-B03`).
- **Concrete Correction:**
  - **Preferred Option (Clean Soulslike Separation):** Remove i-frames from `Shadow Step` entirely (`0.0s` i-frames — pure high-speed directional dash + `+15%` move speed, preserving Soulslike Dodge as the sole i-frame tool!). *Fallback if Council keeps `0.20s` (4-tick) dash i-frames:* enforce **`1.0s` lockout AFTER Dodge i-frames end** (`1.4s` from Dodge start) and vice versa.
  - **Cap `Deadeye Rhythm`:** Reduce to **`+4 STA`** and **`-0.5s` `Shadow Step` CD per proc (`2.0s` ICD, max `3.0s` total reduction per cast)**.
  - **Mandate QA `G-08` Collision:** `Shadow Step` performs stepped horizontal raycast with full player hitbox collision, max vertical climb `<= 1.5` blocks, arena-bounds check, and zero wall-phasing.

---

### CR-05 (`HIGH`): Temporary Poise Modifiers Break Under M2.1 `CLAMP_CURRENT` (`02` §2.4, §3.4 vs `CharacterResources.java` L168)

- **Observed Design (`02_class_design_proposal.md` L193, L251):**
  - `Heavy Strike`: **`+25 Temporary Poise`** during `0.5s` windup.
  - `Arcane Shield`: **`+30 Temporary Poise`** while active (`5.0s`).
- **M2.1 Technical Defect (`Measured` in `CharacterResources.java` L168–169):**
  - Under M2.1's frozen `CLAMP_CURRENT` policy, adding a temporary `+30` `ResourceModifier` to `POISE` increases `maxPoise` (`42.5 -> 72.5`), **while `currentPoise` stays unchanged at `42.5`!** It provides **zero extra stagger resistance** unless the skill also calls `restore(POISE, 30)`—which would then leave a partially depleted player with a free permanent Poise heal after expiry AND trigger unnecessary `StatManager.recalculate()` calls mid-combat!
- **Concrete Correction:**
  - Do **NOT** modify `ResourceType.POISE` maximum for short combat hyper-armor windows. Replace with `01_combat_foundation_proposal.md` §3.3's transient **Hyper-Armor mitigation flag** (RAM-only, `CombatClock` expiry):
    - `Heavy Strike` (`0.5s` windup): **`50%` Poise Damage Reduction** (Hyper-Armor).
    - `Arcane Shield` (`5.0s` active): Already grants **`50%` Poise Damage Reduction** on hits absorbed by the shield (per `01` §3.3), plus optional **`+25%` extra Poise DR** while shield holds (total `62.5%` Poise DR while shielded, cleanly broken when the shield breaks!).
    - `Unbreakable` (`5.0s` active): Instant `restore(POISE, 0.35 * maxPoise)` + **`Poise-Break Immunity` flag** (clean, zero `CLAMP_CURRENT` conflict!).

---

### CR-06 (`HIGH`): `classes.yml` × `stats.yml` Multiplicative Double-Dipping (`02` §1.2 vs `01` §1.1)

- **Calculated Interaction (`Calculated` via `CharacterStats.java` L92–118):**
  - Agent 02 computed the Lv 1 table under placeholder `scaling = 0.0`. When combined with `01`'s active `stats.yml` scaling (`vit-to-hp: 10`, `wis-to-mp: 5`, `agi-to-sta: 1`, `def-to-poise: 1.5`, `+2.0/lv` growth), `classes.yml` compounds stat% AND resource% (`1.15 VIT × 1.15 HP = 1.3225x`!):

| Level & Metric | Vanguard (`02` + `01` scaling) | Arcanist (`02` + `01` scaling) | Ratio (`Vang / Arc`) | Assessment |
|---|---:|---:|---:|---|
| **Lv 1 `Max HP`** | `(100 + 184 + 30) * 1.15 = 361.1` | `(100 + 100) * 0.95 = 190.0` | **`1.90x`** | Inflated at Lv 1 (double-dipped) |
| **Lv 1 `Phys EHP`** | `361.1 / (150/169.2) = 407.3` | `190.0 / (150/160) = 202.7` | **`2.01x`** | Exceeds `1.50–1.65x` target band! |
| **Lv 1 `Max Poise`** | `(50 + 28.8 + 25) * 1.25 = 129.8` | `(50 + 15) * 0.85 = 55.3` | **`2.35x`** | Very wide gap |
| **Lv 1 `Max MP`** | `100.0` | `(50 + 86.25 + 40) * 1.25 = 220.3` | `2.20x` (`Arc/Vang`) | Double-dipped `WIS` + `MP` |
| **Lv 50 Naked `Phys EHP`** | `1657.2 / 0.5230 = 3,168.5` | `1121.0 / 0.5814 = 1,928.1` | **`1.64x`** | Healthy at Lv 50 |

- **Concrete Correction (`PROPOSED` Adjustment to `classes.yml` `resource-modifiers`):**
  - Keep `02`'s `stat-modifiers` intact (they are clean and preserve Ranger `CRIT = 11.5%` Lv 1 → `17.14%` Lv 50 naked!), and trim redundant `resource-modifiers` so `stats.yml` scaling carries the load without Lv 1 double-dipping:
    - **Vanguard:** `resource-modifiers`: `flat: {hp: 15, sta: 10, poise: 15}`, `percent: {hp: 0.06, poise: 0.12}` → Lv 1 `MaxHP = 317`, `Phys EHP = 357.6` (**`1.76x`**, and **`1.53x`** at Lv 50—right inside target band!).
    - **Arcanist:** `resource-modifiers`: `flat: {mp: 20}`, `percent: {hp: -0.04, mp: 0.12, poise: -0.10}` → Lv 1 `MaxMP = 175.0` (clean headroom without excess).
    - **Ranger:** `resource-modifiers`: `flat: {sta: 15}`, `percent: {hp: -0.04, sta: 0.10, poise: -0.10}` → Lv 1 `MaxSTA = 145.5` (~5.8 dodges max, prevents late-game STA bloat).
    - **Warden:** `resource-modifiers`: `flat: {hp: 10, mp: 20, poise: 10}`, `percent: {hp: 0.05, mp: 0.10, poise: 0.08}`.

---

### CR-07 (`MEDIUM`): Scaling Stat Alignment (`Shield Bash`, Warden Slot-1, Arcanist Slot-1)

1. **`Shield Bash` (`DEF` vs `STR`, `02` §6.2):**
   - Pure `DEF` scaling turns `DEF` into a simultaneous EHP + DPS stat (encouraging degenerate pure-`DEF` Vanguard builds ignoring `STR`).
   - **Resolution:** Scale `Shield Bash` HP damage on **`STR`** (or `0.60 STR + 0.40 DEF` with modest `M = 1.15`), and grant **`+0.15 × DEF` bonus Poise Damage** so `DEF` reinforces Vanguard's *stagger-breaker* role without double-dipping into raw DPS!
2. **Warden Slot-1 Basic Attack (`02` L337 vs `01` §1.2):**
   - `02`'s melee Radiant Mace/Staff (`3.5m` reach, `+3 MP` on hit) is superior in Soulslike feel to `01`'s `10m` ranged bolt because it rewards frontline positioning.
   - **Resolution:** Adopt `3.5m` melee Radiant Strike with clean single-category typing: **`S = WIS`, `DamageCategory = MAGICAL`, `Element = HOLY`** (mitigated cleanly by `RES`—drop ambiguous `"Holy/Physical"` tag!), and raise `M` from `0.70` to **`0.85`** for healthy solo clear speed.
3. **Arcanist Slot-1 Basic Attack (`02` L225 vs `01` §1.2):**
   - Align on **`12m` range, `0 MP`, `S = INT`, `DamageCategory = MAGICAL`, `Element = ARCANE`, `M = 0.75`, `0.85s` attack CD, `+3 MP` on hit (`1.5s` ICD)**. Slot-2 `Arcane Bolt` (`20m`, `10 MP`, `M = 1.35`, `+8% Arcane Mark`, triggers `Siphoning Spark`) remains strictly superior in range, burst, and combo setup.

---

### CR-08 (`MEDIUM`): Boss CC/Stagger Conversion & `Precise Shot` Boss Combo (`02` §2.4, §3.4, §4.4 vs `01` §3.4 & QA `G-10`)

1. **`Counter Stance` (`1.0s Stagger`) & `Meteor Fall` (`1.2s Knockdown/Stagger`):**
   - Must follow QA `G-10` and `01` §3.4: against Players/Normal Mobs, apply `HARD_CC` (subject to `100%/50%/25%/Immune` DR over `12–15s`); against **Bosses**, convert directly into **`40` (`Counter Stance`) / `60` (`Meteor Fall`) Boss Poise Damage** rather than bypassing Boss CC immunity!
2. **`Hunter Trap` Slow vs `Boss` Cap & `Precise Shot` Guaranteed Crit:**
   - `02` L306 applies `-45% Slow` to Root-immune Bosses. QA `G-10` caps Boss Slows at **`<= 30%`** (and `01` halves Slow intensity on Bosses). Adjust `Hunter Trap` Boss fallback to **`-30% Slow` (`2.0s`) + `35` Boss Poise Damage + `Trapped` mark (`3.0s`)**.
   - Key `Precise Shot`'s guaranteed Crit (or `+30%` Crit bonus on Bosses) to the **`Trapped` mark** rather than strictly `Rooted` status, so Ranger's core `Hunter Trap → Precise Shot` combo functions cleanly on Root-immune Floor Bosses!

---

### CR-09 (`MEDIUM`): Shield Cap, `D_mod` Additive Bucket & Pre-M6 Caps (`02` §5.4 vs `01` §1.6, §3.1 & QA `G-09`/`G-11`/`G-15`)

1. **Unified Shield Cap (`40%` vs `50%` Max HP):** Combat Designer endorses `02`'s stricter **`40% Max HP`** unified Shield Pool cap (with `Shortest-Remaining-Duration First` consumption, same-source overwrite-not-stack, and `Celestial Blessing` per-target lockout per QA `G-09`).
2. **Additive Outgoing Damage Bucket (`G-11`):** Confirm that `Unwavering Resolve` (`+3%/stack` & `+6%/stack` Heavy Strike), `Heavy Strike` Stagger bonus (`+25%`), `Thermal Shatter` (`+20%`), `Human Resolve` (`+8%`), and `Arcane Mark` (`+8%`) combine cleanly without exponential burst multiplication (outgoing caster buffs sum additively in `DamageDealtPct` inside `D_mod`).
3. **`Purifying Wave` & `Divine Sanctuary` Safety (`G-09`, `G-15`):** Restrict `Purifying Wave` to **`cleanseable: true`** debuffs only (max `2`), and enforce **`maxTargets = 5`** (self + 4 nearest allies) via `AllyTargetResolver` for all pre-M6 Warden support skills.

---

## 3. Summary of Action Items for Phase 3 Debate

1. **Reconcile MP Economy (`CR-01`):** Lock Slot-1 restore at `+3 MP / 1.5s ICD`, Warden `Healing Light = 28 MP` / `Sacred Shield = 30 MP`, and `01`'s in-combat MP regen at `1.5 + 0.5% MaxMP/s` with `3.0s` spend delay.
2. **Lock Two-Tier Mitigation Cap (`CR-02`):** `C(DEF/RES) <= 80%`, Active Buff-DR `<= 65%` multiplicative (`G-07`), Combined floor `>= 0.12`, and tune `Iron Wall`/`Unbreakable` to `-35%`.
3. **Lock `Shadow Step` i-Frame Policy (`CR-04`):** Decide between `0.0s` i-frames (recommended) vs `0.20s` with `1.0s` post-Dodge-i-frame lockout, and cap `Deadeye Rhythm` CD shave.
4. **Replace Temporary Poise Buffs with Hyper-Armor DR (`CR-05`)** and trim `classes.yml` `resource-modifiers` (`CR-06`) to eliminate Lv 1 `2.01x` double-dipping.
5. **Confirm `Guardian Bond` Pre-Mitigation 1-Hop Split (`CR-03`)**, `Shield Bash` (`STR` dmg + `DEF` Poise dmg), and Warden Slot-1 (`WIS`, `MAGICAL / HOLY`, `3.5m`, `M = 0.85`).
