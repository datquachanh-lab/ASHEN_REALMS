# PHASE 2 – CROSS-REVIEW: CLASS DESIGNER ON RACE DESIGN
**Reviewer:** Agent 02 – Class Designer (`class-designer`)  
**Target Reviewed:** `01_independent_proposals/03_race_design_proposal.md` (Agent 03 – Race Designer)  
**Cross-Checked Against:** `02_class_design_proposal.md`, `01_combat_foundation_proposal.md`, `04_skill_mechanics_proposal.md`, `races.yml`, `classes.yml`, `MASTER_BLUEPRINT.md`  
**Output File:** `design_workspace/M2_2_GAME_DESIGN_COUNCIL/02_cross_reviews/review_class_on_race.md`

---

## 1. Executive Verdict

Agent 03's Race Design Proposal (`03_race_design_proposal.md`) establishes a strong foundation: all 7 Blueprint races and Slot 6 skills preserve exact names, the `20 TPS` tick constraint on Umbrakin (`0.016s = 0.32 ticks`) is identified accurately, `Predator Instinct` is rightly flagged as `ModifierOperation.FLAT`, and `Dragon Roar` adopts adaptive primary-stat scaling (`max(STR, INT, DEX, WIS)`) so non-Arcanists are not locked out.

However, from the **Class Identity & Gameplay Loop** perspective, **7 concrete mechanical discrepancies, power skews, and cross-proposal conflicts** must be corrected before Phase 3/4 lock-in:

1. **`Celestial Blessing` (`12% Caster Max HP + 0.5*WIS`) creates a Class-Identity Encroachment & Tank Skew:** On a high-`VIT` **Seraphim Vanguard**, an HP-scaled party shield outperforms a non-Seraphim **Warden's `Sacred Shield`** and narrows Dwarf Vanguard's niche.
2. **`Elven Focus` (`10 MP`, `-15%` CD including Slot 7 Ultimates) creates an Asymmetric Resource Loophole:** `Ranger` (pure `STA`) and `Vanguard` (`STA`-heavy) pay zero opportunity cost in `MP` for `Elven Focus`, while `-15%` on `50–60s` Ultimates (`Unbreakable`, `Divine Sanctuary`, `Meteor Fall`) disproportionately rewards Ultimate-centric classes.
3. **`Veil of Shadow` Stealth Break Rules Have a Cast-Windup & Mobility-Skill Loophole:** Allowing `Shadow Step`, Dodge, or cast windups (`Precise Shot`, `Meteor Fall`, `Heavy Strike`) without breaking invisibility enables uncounterable ambush openings.
4. **False "Crit Heals" Claim on `Beastfolk Warden` (`03` §3.5):** Contradicts `01_combat_foundation_proposal.md` (§1.4), which explicitly excludes Healing and DoT ticks from critical hits by default.
5. **`Dragon Roar` Cross-Proposal Mismatch (`03` vs `04`) & `Arcanist` Elemental Overlap:** `04` narrows `Dragon Roar` to `max(STR, INT)` (breaking Ranger & Warden) and bumps `M` to `1.35` (over-tuning Slot 6); additionally, `Dragon Roar` must explicitly **not** trigger `Arcanist`'s `Thermal Shatter` passive or stack slows with `Frost Nova`.
6. **Umbrakin Passive (`Option A` 4% RNG Evasion vs `Option B` Dodge STA) Skews Class Value:** Option A favors high-EHP tank/bruiser loops (`Vanguard`, `Warden`), whereas Option B (`-8%` to `-10%` Dodge STA) aligns naturally with Soulslike Dodge-dependent classes (`Ranger`, `Arcanist`).
7. **28-Combo Matrix Over-Rates `Human Warden` in Party Play & Under-Flags `Umbrakin` Aggro Drop:** Needs solo-vs-party split clarity and explicit aggro-conflict warning.

---

## 2. Detailed Audit by Race & Class Loop Preservation

### 2.1 Human (`+3% DEF/CRIT/RES`, `Human Resolve`: `+8% DMG / 5s`, `12 STA`, `25s CD`)
- **Class Loop Preservation:** **PASS with minor calibration.** Zero passive downsides + a clean `+8%` damage window preserves all 4 class loops without replacing any Slot 2–5 skill.
- **Discrepancy / Edge Case — `Human Warden` Solo vs Party Split:**
  - `03` (§3.1 L129) specifies `Human Resolve` **excludes healing and shields**, yet §4 (L391) rates `Human Warden` **Tier A** across the board (*"solves Warden's low solo damage"*).
  - **Correction:** Rate `Human Warden` explicitly as **A (Solo / Battle-Cleric)** and **B (M6 Raid Support)**, because in 5-player scaled bosses `Human Resolve` contributes zero healing/shield throughput compared to `Seraphim` or `High Elf`.
- **Resource Check:** `12 STA` is light enough for `Arcanist`/`Warden` (`100` base STA → `88` left, still 3× `25 STA` Dodges under `01`'s cost) and `Vanguard`/`Ranger`.

### 2.2 High Elf (`+5% Max MP, -2% Max HP`, `Elven Focus`: `-15%` next skill CD, `10 MP`, `20s CD`)
- **Class Loop Conflict #1 — Free `MP` Cast for `STA` Classes:**
  - Under `02` (Ranger pure `STA`) and `04` (both Vanguard and Ranger pure `STA`), `Ranger` has `50 Base MP` with **zero competing MP sinks**. Spending `10 MP` (`12 MP` in `04`) for `-15%` cooldown gives `High Elf Ranger` free CDR on `Precise Shot` / `Hunter Trap` / `Rain of Arrows` without sacrificing a single point of `STA`!
  - Even under `02` where Vanguard uses `MP` for `Iron Wall` (`20 MP`) and `Unbreakable` (`35 MP`), `10 MP` is negligible compared to `-7.5s` to `-9.0s` off `Unbreakable`'s cooldown.
- **Class Loop Conflict #2 — Ultimate Cooldown Skew (`50–60s` Ultimates):**
  - Applying `-15%` to Slot 7 Ultimates saves **`7.5s–9.0s`** on `Divine Sanctuary` (`60s -> 51s`), `Meteor Fall` (`50–60s`), and `Unbreakable` (`55s -> 46.75s`), versus only **`0.9s–1.35s`** on short-CD `Arcane Bolt` / `Precise Shot` / `Shield Bash`. That skews High Elf into an **Ultimate-uptime engine** for Vanguard/Warden.
- **Concrete Corrections (`PROPOSED`):**
  1. Either **cap `Elven Focus` cooldown reduction at `max 5.0s` saved** (so `2.5s–14s` skills get the full `-15%`, while `50–60s` Ultimates get `-5.0s` instead of `-9.0s`), **OR** restrict `Elven Focus` to **Slots 2–5** if QA confirms Ultimate loops become dominant in Phase 3.
  2. Reconcile `Elven Focus` cost/CD between `03` (`10 MP, 20s CD`) and `04` (`12 MP, 22s CD`) — recommend `12 MP, 22s CD` (matching `04`) and making `Vanguard` vows (`Iron Wall`/`Unbreakable`) consume `MP` (per `02`) so Vanguard feels real `MP` budget trade-offs.

### 2.3 Dwarf (`+5% DEF`, `-3% Move Speed`, `Mountain Stance`: `-20% DMG / 4s`, `15 STA`, `28s CD`)
- **Class Loop Preservation:** **PASS, subject to Vanguard overlap guardrail.**
- **Discrepancy #1 — Extra Effects Added to `Mountain Stance` (`03` vs `04` vs Blueprint):**
  - Blueprint only specifies `-20% sát thương nhận vào trong 4 giây`.
  - `03` (§3.3 L200) adds **`+20%` Poise damage resistance**, while `04` (§3.3 L215) adds **Knockback Immunity**.
  - **Class Critique:** **Knockback Immunity (`04`) MUST be removed from `Mountain Stance`**—Knockback Immunity and Stagger Immunity are signature hooks of **`Vanguard`'s `Iron Wall` and `Unbreakable`**! Keeping only `-20%` damage taken (plus at most a mild `+15%` Poise resist if approved by Combat/QA) preserves Vanguard's identity so non-Dwarf Vanguards don't lose uniqueness and Dwarf Arcanist/Ranger don't get free Super Armor.
- **Discrepancy #2 — Global DR Ceiling Mismatch (`75%` vs `65%` vs `90%`):**
  - `03` caps multiplicative buff DR at **`75%`**, `04` caps non-Ult buff DR at **`65%`** (`75%` with Ult), and `01` floors `D_mod` at `0.10` (**`90%` DR**)!
  - **Correction:** Adopt `04` + `02` standard: **multiplicative buff DR capped at `65%` (non-Ult) and `75%` (with Ult)** across `Mountain Stance`, `Iron Wall`, `Unbreakable`, `Guardian Bond`, and `Divine Sanctuary`. Reconcile `01`'s `0.10` floor upward to `0.25` in Phase 3.

### 2.4 Drakari (`+4% Fire DMG, -3% Frost RES`, `Dragon Roar`: Fire AoE + Slow, `15 STA`, `24s CD`)
- **Class Loop Preservation:** Good overall, **3 concrete corrections required:**
  1. **Reject `04`'s `S = max(STR, INT)` Narrowing:** `03`'s **`S = max(STR, INT, DEX, WIS)`** is **mandatory**; otherwise Drakari `Ranger` and `Warden` lose scaling on Slot 6 (`B=14..18` with unscaled `STR/INT=10` becomes dead weight at Lv 50!).
  2. **Reject `04`'s `M = 1.35` Over-Tuning; Keep `03`'s `M = 1.15` (`B = 14–16`):** At `M = 1.35`, `Dragon Roar` (`25` Poise, `5.5m` AoE) approaches or exceeds core Class AoEs (`Frost Nova M = 1.20`, `Purifying Wave M = 1.30`), encroaching on `Arcanist` and `Warden` AoE class budgets. Keep `M = 1.15` and `Poise dmg <= 15`.
  3. **Protect `Arcanist` & `Ranger` Class Identities:**
     - **Arcanist:** Explicitly specify that `Dragon Roar` (`ElementType.FIRE`) **does NOT trigger `Arcanist`'s `Thermal Shatter` (`Frost Nova → Flame Burst`)** and its `-25%` Slow **does NOT stack additively** with `Frost Nova` Chill (strongest slow applies).
     - **Ranger:** Clarify `Dragon Roar`'s `0.35s` windup slows movement by `-30%` during the roar so Drakari Ranger cannot fire `Dragon Roar` at full sprint speed as an effortless melee-kite reset before `Hunter Trap` even arms.

### 2.5 Beastfolk (`+4% Move Speed, -2% DEF`, `Predator Instinct`: `+12.0` flat CRIT / `6s`, `12 STA`, `26s CD`)
- **Class Loop Preservation:** Strong fit for `Ranger` & Bruiser `Vanguard`; **2 concrete corrections:**
  1. **Remove False "Crit Heals" Claim (`03` §3.5 L287 & §4 L395):** `03` claims Beastfolk Warden benefits from *"crit heals"*. Per `01_combat_foundation_proposal.md` (§1.4 L151), **Healing skills and DoT ticks do NOT crit**. Beastfolk Warden only gains crit chance on Slot 1 & `Purifying Wave` initial hit—still usable (`Tier B`), but `03` must drop the "crit heals" rationale.
  2. **Check `Precise Shot` + `Predator Instinct` Crit Over-Cap:** With `02`'s Ranger Lv 1 `CRIT = 11.5%`, `Precise Shot`'s `+20%` to `+25%` bonus Crit, and `Predator Instinct`'s `+12.0` flat CRIT, late-game Ranger (`~45%` gear CRIT) reaches `82%+` on `Precise Shot` (and `100%` guaranteed crit on Trapped targets), wasting part of `Predator Instinct` on `Precise Shot`—whereas `Rapid Volley` (5 hits) and `Rain of Arrows` (7 waves) convert all `+12%` cleanly. Recommend noting this synergy nuance so Beastfolk Ranger weaves `Predator Instinct` into `Rapid Volley` / `Rain of Arrows` rather than guaranteed-crit Trapped `Precise Shot`.

### 2.6 Umbrakin (`+4% Né tránh, -3% Healing Received`, `Veil of Shadow`: `3.0s` Stealth, `12 MP`, `30s CD`)
- **Critical Class-Design Discrepancies:**
  1. **Stealth Break Loophole (`03` §3.6 L316):** Leaving Dodge (`0.4s` i-frames) or movement skills (`Ranger Shadow Step`) unbroken during `Veil of Shadow` lets Umbrakin Ranger chain `Veil` (invisible) → `Shadow Step` (`6.5–8m` blink) → `Precise Shot` (`0.5s` windup) without revealing until the arrow lands!
     - **Correction:** `Veil of Shadow` **MUST break immediately** on: (a) **starting** any cast windup (`Precise Shot`, `Flame Burst`, `Meteor Fall`, `Heavy Strike`), (b) activating **any** Slot 1–5 or Slot 7 skill (including `Shadow Step`, `Arcane Shield`, `Counter Stance`), (c) triggering `Dodge` (or at minimum `Shadow Step` + all windups), and (d) taking any damage.
  2. **Class Skew Between Option A (`+4%` Passive Evasion) vs Option B (`-8%` to `-10%` Dodge STA):**
     - `03` prefers Option A (`+4%` Passive Evasion). Notice the hidden **Class Bias**: `Vanguard` (`149.5` HP, `93.75` Poise) and `Warden` (`132` HP) absorb many hits and profit disproportionately from passive hit-negation, while `Ranger` (who plays to avoid hits entirely via `STA` Dodge + `Shadow Step`) barely sees `4%` RNG trigger.
     - **Recommendation for Phase 3 Debate:** From a Class-Design & Soulslike-Skill standpoint, **Option B (`-10%` Dodge STA Cost, `25 -> 22.5 STA`, plus `-1 tick` Dodge CD if desired)** fits `Ranger`, `Arcanist`, and `Vanguard` stamina management far more cleanly without introducing RNG hit-negation against aimed attacks!
  3. **`Umbrakin Warden` Party Aggro Conflict (`C` Tier Caveat):** In party play, `Veil of Shadow`'s `1.5s` mob/boss aggro drop shifts threat onto nearby allies, directly opposing `Warden`'s `Guardian Bond` / `Divine Sanctuary` protective identity. Note this explicitly alongside the `-3%` healing friction.

### 2.7 Seraphim (`+4% RES, -3% CRIT DMG`, `Celestial Blessing`: Shield `5s`, `15 MP`, `30s CD`)
- **CRITICAL CLASS-IDENTITY & POWER-SKEW FINDING (`Celestial Blessing` Formula):**
  - `03` proposes `Shield = 12% Caster Max HP + 0.5 * WIS` (`100%` self + `75%` to 4 party allies within `10m`, capped at `50%` Max HP).
  - **Why this breaks Class Identity:**
    1. **Out-shields `Warden` on a `Vanguard`:** Because `12% Caster Max HP` scales primarily off **`VIT`**, a Lv 50 **Seraphim Vanguard** (`~2,500–3,000 HP`) generates a **`~354–414` party-wide shield**, rivaling or exceeding a non-Seraphim **Warden's single-target `Sacred Shield` (`Slot 3`)**! A Slot 6 Racial Skill must **never** overshadow a Class's signature Slot 3 barrier.
    2. **Dwarfs `Dwarf Vanguard` on Mixed-Damage Floors:** Seraphim Vanguard gets `+4% RES` (fixing Vanguard's main weakness), **no `-3%` speed penalty**, minimal harm from `-3% CRIT DMG` (Vanguard doesn't stack CRIT), AND a massive `VIT`-scaled barrier. That risks pushing Seraphim ahead of Dwarf as the universal Vanguard meta pick.
  - **Concrete Corrections (`PROPOSED`):**
    1. **Re-anchor `Celestial Blessing` Shield Formula:** Scale primarily off **`WIS`** with a modest flat/`MaxHP` floor—e.g. **`Base 12 + 0.8 * WIS` (or `6% Caster Max HP + 0.8 * WIS`)**, and keep total racial barrier noticeably smaller than Warden's `Sacred Shield` (e.g., `~10–14%` EHP buffer solo, `~8–10%` on allies). That way **Seraphim Warden** shines at group shielding, while **Seraphim Vanguard** gets a helpful anti-magic ward without replacing Warden or Dwarf!
    2. **Unify Shield Cap Across Proposals:** `03` & `04` use **`50%` Max HP** shield cap, while `02` proposed `40%`. Reconciling on **`50%` Max HP** (or `40%`—recommend `40%` for tighter anti-stall balance, `50%` max if Ultimates included) plus `03`'s `15.0s` `Celestial Grace` per-target lockout is solid.

---

## 3. Audit of the 28 Class × Race Matrix (`03` §4)

Overall, the 28-combo matrix successfully avoids dead combinations and ensures every class has multiple viable races. Based on the corrections above, adjust 4 entries in §4:

| Combination | `03` Tier | Recommended Adjusted Tier / Note | Reason |
|---|---|---|---|
| **Human + Warden** | `A` | **`A (Solo) / B (Party)`** | `Human Resolve` (`+8% DMG`) does not boost heals/shields; great solo clear, weaker in 5-player Raids. |
| **Seraphim + Vanguard** | `S` | **`A` (after `Celestial Blessing` HP-ratio nerf)** | Prevents Seraphim from eclipsing Dwarf (`S`) as the default Main Tank; remains top anti-magic off-tank (`A`). |
| **High Elf + Ranger** | `B` | **`B` (ensure Ult CDR cap `-5s` max)** | Prevents "free `10 MP` Ultimate-CDR spam" loophole since Ranger has no competing `MP` skills. |
| **Beastfolk + Warden** | `B` | **`B` (remove "crit heals" note)** | Valid mobile field-medic (`+4%` speed), but healing does not crit under `01` rules. |

---

## 4. Summary of Mandatory Phase 3 Debate Items (Class ↔ Race)
1. **Re-scale `Celestial Blessing`** away from `12% Caster Max HP` (`VIT`-heavy) toward `WIS`-balanced scaling (`~6% Max HP + 0.8 * WIS` or `04`'s `B + S*R` with modest `10%` floor) so Vanguard doesn't out-shield Warden.
2. **Gate `Elven Focus` on Ultimates** (cap reduction at `-5.0s` max or Slots 2–5 only) and harmonize `12 MP, 22s CD` across `03`/`04`.
3. **Tighten `Veil of Shadow` break rules** so cast windups, `Shadow Step`, and `Dodge` break invisibility immediately; vote on Umbrakin **Option A (`+4%` Evasion)** vs **Option B (`-10%` Dodge STA)**.
4. **Strip Knockback Immunity (`04`) from `Mountain Stance`** and lock the global buff DR cap at **`65%` non-Ult / `75%` with Ult** (multiplicative).
5. **Lock `Dragon Roar` to `03`'s `S = max(STR, INT, DEX, WIS)` and `M = 1.15`**, with zero `Thermal Shatter` or additive `Frost Nova` slow stacking.
