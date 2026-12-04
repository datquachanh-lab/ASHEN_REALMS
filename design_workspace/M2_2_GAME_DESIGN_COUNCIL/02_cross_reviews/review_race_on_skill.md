# PHASE 2 CROSS-REVIEW: RACE DESIGNER ON SKILL MECHANICS PROPOSAL
**Reviewer:** Agent 03 – Race Designer  
**Target Reviewed:** `design_workspace/M2_2_GAME_DESIGN_COUNCIL/01_independent_proposals/04_skill_mechanics_proposal.md` (Agent 04 – Skill Designer)  
**Cross-Referenced Against:** `03_race_design_proposal.md`, `06_qa_threat_model_proposal.md`, `MASTER_BLUEPRINT.md`, `Race.java`, `races.yml`, `CharacterStats.java`  
**Deliverable Path:** `design_workspace/M2_2_GAME_DESIGN_COUNCIL/02_cross_reviews/review_race_on_skill.md`

---

## 1. Executive Review Verdict

Agent 04's skill execution architecture (Hotbar 1–7 binding, `PlayerSwapHandItemsEvent` `F` Dodge lock, PDC soulbound item protection, Paper 1.21.4 `UseCooldownComponent` per-skill groups, `System.nanoTime()` monotonic `CooldownManager`, `CharacterResources.consume` Poise-clamp catch, and Pre-Class Tutorial Slot 6 handling) is technically sound and solves real Paper 1.21.4 pitfalls.

However, **several racial skill mechanics and numbers in `04_skill_mechanics_proposal.md` introduce severe cross-class exclusion, unapproved DPS skew, or multi-player/boss exploit gaps** that conflict with `MASTER_BLUEPRINT.md` and `03_race_design_proposal.md`.

### Top 5 Mandatory Corrections Flagged
1. **`CRITICAL` – `Dragon Roar` (`Drakari`) `S = max(STR, INT)` Excludes `Ranger` & `Warden`:** Leaves 2 of 4 classes with zero stat scaling on their Slot 6 skill, while `M = 1.35`, `25` Poise, and `-30%` Slow outshine Class AoE skills (`Frost Nova`).
2. **`CRITICAL` – `Veil of Shadow` (`Umbrakin`) Unapproved `+15% Ambush Bonus Damage` & Boss Reset Risk:** Adding `+15%` ambush damage violates `MASTER_BLUEPRINT.md` II.6 (*"Tàng hình trong thời gian ngắn"*), eclipses `Human Resolve` (`+8%` DMG), and lacks an explicit Solo Boss anti-reset rule (`TM-B03`).
3. **`CRITICAL` – `Celestial Blessing` (`Seraphim`) Missing Anti-Chain Lockout & Over-Tuned `1.25x` Solo Bolster:** Allows 5-Seraphim parties to chain permanent shields (`TM-B04`), inflates Lv 1 solo shield to `~35.2% Max HP` (`Calculated`), and uses `S = max(WIS, INT)` which creates an erratic split between `VIT` tanks and `INT/WIS` casters.
4. **`HIGH` – `Elven Focus` (`High Elf`) Cooldown Start Timing & Unbounded Ultimate Shave:** Starting `Elven Focus`'s `22s` CD on *activation* rather than *consumption/expiry* enables pre-pull double-dipping (`TM-B01`), and uncapped `-15%` on `60s` Ultimates (`-9.0s`) risks making High Elf mandatory for raid Ultimates (`G-06`). Also needs explicit confirmation that `Elven Focus` consumes at *cast completion*, not windup start.
5. **`HIGH` – Missing Explicit Racial Movement/Evasion Integration:** `04` does not define how `Dwarf` (`giảm nhẹ tốc chạy`) and `Beastfolk` (`+4%` speed) interact with cast-time movement penalties (`-40%`/`-60%`) or Dodge velocity, nor how `Umbrakin` (`+4% Né tránh`) interacts with `SkillExecutor` / `DodgeListener`.

---

## 2. Side-by-Side Reconciliation Table: All 7 Racial Skills (`03` vs `04`)

| Racial Skill | `03_race_design_proposal.md` | `04_skill_mechanics_proposal.md` | Discrepancy & Proposed Resolution |
|---|---|---|---|
| **`Human Resolve`** *(Human)* | `12 STA`, `25s CD`, `0s` cast, `5.0s` dur, `+8%` outgoing DMG | `12 STA`, `24s CD`, `0s` cast, `5.0s` dur, `+8%` outgoing DMG | **Minor (`1s` CD).** Align to `12 STA`, `24.0s` CD, `0.25s` micro-GCD, `5.0s` dur. Clarify damage snapshots at cast commit & excludes True/env damage. |
| **`Elven Focus`** *(High Elf)* | `10 MP`, `20s CD`, `0s` cast, `8.0s` window, `-15%` next Class/Ult CD, `50%` global CDR floor | `12 MP`, `22s CD`, `0s` cast, `8.0s` window, `-15%` next Class/Ult CD, `1.5s` min floor (`40%` global CDR cap) | **High (CD timing & Ult cap).** Adopt `12 MP`, `22s CD` **starting on consume/expiry**; consume at **cast completion** (not Dodge-cancelled windup); cap Ultimate shave at **`4.5s` max** (or `PENDING_OWNER` Slots 2–5 only); `40%` global CDR cap (`G-06`). |
| **`Mountain Stance`** *(Dwarf)* | `15 STA`, `28s CD`, `0s` cast, `4.0s` dur, `-20%` DR + `+20%` Poise resist, `75%` global DR cap | `15 STA`, `25s CD`, `0s` cast, `4.0s` dur, `-20%` DR + Knockback Immune, `65%`/`75%` DR cap | **Medium (Stacking wording & Poise).** Adopt `15 STA`, `25.0s` CD, `4.0s` dur, Knockback Immunity + `-20%` DR. **Must forbid additive DR** (`04` §1.6 writes *"Multiplicative/additive"* — enforce strictly multiplicative `1 - Π(1 - DR_i)`). |
| **`Dragon Roar`** *(Drakari)* | `15 STA`, `24s CD`, `0.35s` windup, `5.0m` AoE, `B=18, M=1.15`, `S=max(STR,INT,DEX,WIS)`, `Fire`, `-25%` Slow `3s`, `15` Poise | `15 STA`, `24s CD`, `0.25s` windup, `5.5m` AoE, `B=14, M=1.35`, `S=max(STR,INT)`, `Fire`, `-30%` Slow `3s`, `25` Poise | **Critical (Class Neutrality & Tuning).** Expand `S` to **`max(STR, INT, DEX, WIS)`** so `Ranger` & `Warden` scale. Reduce to `B=14.0, M=1.20, 18 Poise, -25% Slow 3.0s, 0.35s windup, 5.0m rad` so it doesn't outclass `Frost Nova`. |
| **`Predator Instinct`** *(Beastfolk)* | `12 STA`, `26s CD`, `0s` cast, `6.0s` dur, `+12.0` **FLAT** `CRIT` | `15 STA`, `25s CD`, `0s` cast, `6.0s` dur, `+12.0` **FLAT** `CRIT` | **Aligned on critical technical rule (`FLAT` CRIT)!** Harmonize cost/CD to `14 STA` (or `15 STA`), `25.0s` CD, `6.0s` dur, `0.25s` micro-GCD. |
| **`Veil of Shadow`** *(Umbrakin)* | `12 MP`, `30s CD`, `0s` cast, `3.0s` stealth, break-on-act/hit, **NO** ambush dmg, No Boss reset | `15 MP`, `28s CD`, `0s` cast, `3.5s` stealth, break-on-act/hit, **`+15%` Ambush DMG**, `0.5s` smoke wisp | **Critical (Ambush DMG & Boss Reset).** **Remove `+15%` Ambush Bonus Damage.** Set `15 MP`, `28.0s` CD, `3.0s` duration, break on any attack/skill/trap/damage, `0.3s` `SMOKE/ASH` wisp in PvP, explicit **No Boss Encounter Reset**. |
| **`Celestial Blessing`** *(Seraphim)* | `15 MP`, `30s CD`, `0s` cast, `5.0s` shield `12% MaxHP + 0.5*WIS`, `10m` radius, `100%` solo / `100%+75%` allies, `15s` lockout | `18 MP`, `28s CD`, `0s` cast, `5.0s` shield `max(18*(1+max(WIS,INT)*R)*1.25, 15% MaxHP)`, `8m` radius, **`1.25x` solo bolster**, no lockout | **Critical (Solo Skew & Party Chain).** Remove `1.25x` solo bolster; adopt unified HP/WIS formula (`12% MaxHP + 0.5*WIS`, or `15% MaxHP` base); add **`15.0s` per-target `Celestial Grace` lockout**; target `Self + <=4` lowest-HP% party allies (`8m–10m`). |

---

## 3. Detailed Critique by Required Focus Area

### 3.1. `Drakari` – `Dragon Roar` Class Neutrality & Power Ceiling
1. **Broken Scaling on `Ranger` & `Warden` (`04` §3.3 / §4.5.4):**
   - `04` restricts `Dragon Roar` to `S = max(STR, INT)`. Per `PlayerClass.java`, `Ranger` invests in `DEX, AGI, CRIT` and `Warden` invests in `WIS, VIT, RES`. At Lv 50 (`S = 140` vs base `10` with `R = 0.025`), a `Drakari Arcanist` or `Vanguard` hits for `14 * (1 + 140*0.025) * 1.35 * 1.04 = 88.5` raw pre-mitigation, whereas a `Drakari Ranger` or `Warden` stuck at low `STR/INT` deals only `~24.6`—nearly **3.6x weaker** (`Calculated`)!
   - **Fix:** Set `S = max(STR, INT, DEX, WIS)` so all 4 classes get equal scaling on their racial button.
2. **Overshadowing Class Skill (`Frost Nova`):**
   - Compare `04`'s `Dragon Roar` (`B=14, M=1.35` → `18.9` eff. base, `25` Poise, `5.5m`, `-30%` Slow `3s`, `Fire`) against `04`'s `Arcanist Frost Nova` (`B=12, M=1.20` → `14.4` eff. base, `20` Poise, `5.0m`, `1.25s` Root + `3s` Chill). `Dragon Roar` deals **36.5% more raw damage** (with Drakari `+4%` Fire!) and **25% more Poise damage** in a larger radius (`5.5m` vs `5.0m`) than a dedicated Mage AoE skill!
   - **Fix:** Tune `Dragon Roar` to `B = 14.0, M = 1.20` (`16.8` eff. base), `5.0m` radius, `18` Poise damage, `0.35s` windup telegraph, and `-25%` Slow for `3.0s` (respecting `TM-B05` / `G-10` non-stacking Slow cap `<= 30%` on Bosses).

### 3.2. `Seraphim` – `Celestial Blessing` Solo vs Party & Shield Caps
1. **Lv 1 Over-Scaling & `1.25x` Solo Bolster (`Calculated`):**
   - In `04` §4.5.7, `Shield = max(18 × (1 + max(WIS,INT) × 0.025) × 1.25, 0.15 × MaxHP)`.
   - At Lv 1 (`HP = 100, WIS = 10`), `18 × 1.25 × 1.25 = 28.125` (`28.1% Max HP`). With `04`'s **`1.25x` Solo Bolster** (§5), a Lv 1 solo Seraphim gains **`35.16` Shield (`35.2% Max HP`)** on a `28s` cooldown—far stronger than `Dwarf Mountain Stance` (`-20% DR / 4s`)!
   - Meanwhile, a `Seraphim Warden` casting `Sacred Shield` (`22 * 1.25 * 1.30 = 35.75`) + `Celestial Blessing` (`35.16`) immediately overflows the `50% Max HP` Shield Cap (`70.9 > 50.0`), wasting `20.9` shield value!
   - **Fix:** Remove the `1.25x` solo bolster (Solo fallback = `100%` self-shield; M6 Party = `100%` self + `75%` to up to `4` party allies within `10m`, prioritizing lowest `HP%` per `MASTER_BLUEPRINT.md` L1183). Replace `max(WIS, INT)` with **`12% Caster Max HP + 0.5 × WIS`** (Lv 1 = `17.0` shield on `100 HP / 10 WIS` = balanced `17%` EHP buffer, scaling cleanly for both `VIT` Vanguards and `WIS` Wardens without breaking the `50% Max HP` cap alongside `Sacred Shield`).
2. **Missing 5-Seraphim Party Rotation Lockout (`TM-B04` / `G-09`):**
   - `04` §1.6.2 prevents same-source self-stacking, **but does not stop 5 Seraphim players in a party** from staggering `Celestial Blessing` (`5.0s` dur / `28s` CD) every `5.6s` for `~89%` continuous party barrier uptime.
   - **Fix:** Add a **`15.0s` per-target `Celestial Grace` lockout** debuff after receiving `Celestial Blessing` from any Seraphim.
3. **Pre-M6 `AllyTargetResolver` Alignment (`TM-C06` / `G-15`):**
   - Endorse `04` §5's `PartyService.isPartyAvailable()` check (`false` in M2.2 -> strictly **Self-only** in M2.2 so neutral/hostile players aren't accidentally shielded, OR configurable `allow-non-party-ally-support` capped at `<= 5` targets for party-playtest only). Never let an uncapped zerg aura shield 20 players.

### 3.3. `Elven Focus` (`High Elf`) Fairness & Anti-Loop Verification
1. **Pre-Pull Cooldown Double-Dipping (`04` §1.4.5 vs `TM-B01`):**
   - Because `04` starts `Elven Focus`'s `22s` CD immediately on activation while holding an `8.0s` ready window, a player can pre-cast `Elven Focus` 7s before pulling a boss and have their second `Elven Focus` ready 7s earlier mid-fight.
   - **Fix (`G-06`):** Start `Elven Focus`'s `22s` CD **only when the buff is consumed or expires at `8.0s`**, and block re-casting while `elven_focus_ready` is active.
2. **Ultimate Reduction Fairness (`-15%` of `60s` = `9.0s`):**
   - Allowing full `-15%` on `60s` `Divine Sanctuary` (`9.0s` shaved) or `55s` `Unbreakable` (`8.25s` shaved) creates pressure for raid Tanks/Healers to pick High Elf over Dwarf/Seraphim. Conversely, banning Slot 7 Ultimates makes `Elven Focus` save only `0.38s` on `Arcane Bolt` or `1.2s` on `Flame Burst` (too weak vs `+8% DMG` / `+12% CRIT`).
   - **Fix:** Keep Slots 2–5 **and** Slot 7 eligible, but cap maximum cooldown shaved on Slot 7 Ultimates at **`4.5s`** (equivalent to `-15%` of a `30s` skill), and enforce `40%` global multiplicative CDR cap + `1.5s` min skill floor.
3. **Windup Dodge-Cancel & Poise-Break Edge Case:**
   - `04` §1.5 commits cooldown at cast *completion* (great!). Explicitly specify that `Elven Focus` consumes **at cast completion** (when `CooldownManager.startCooldown` runs for the target skill). If a player Dodge-cancels `Meteor Fall` during its `0.90s` windup, `Elven Focus` is preserved until a skill actually enters cooldown (or the `8.0s` window expires).

### 3.4. `Umbrakin` (`Veil of Shadow` + `+4% Né tránh`) Counterplay & Interactions
1. **Remove Unapproved `+15%` Ambush Bonus Damage (`04` §3.3 / §4.5.6):**
   - `MASTER_BLUEPRINT.md` II.6 gives `Human Resolve` `+8% DMG / 5s` and `Veil of Shadow` *"Tàng hình trong thời gian ngắn"* (zero damage buff mentioned). Giving `Veil of Shadow` **`+15%` Ambush Bonus Damage** makes `Umbrakin Ranger` (`Veil` + `Shadow Step +25%` + `Precise Shot` guaranteed/high CRIT) hit for stacked `+40%+` burst, invalidating `Human` and challenging `Beastfolk`!
   - **Fix:** Strip `+15%` Ambush Bonus Damage from `Veil of Shadow`. Keep it a pure tactical `3.0s` stealth disengage/reposition tool.
2. **Solo Boss Reset Prevention (`TM-B03` / `G-08`):**
   - `04` §4.5.6 writes *"clears/suppresses normal PvE mob aggro; Bosses in M4 may retain true-sight or loose tracking."* Must harden this into a mandatory contract: **never call `mob.setTarget(null)` or clear Boss encounter state on Bosses**; Bosses enter a `1.5s` "lost-sight/last-known-spot" strike state without resetting Boss HP!
3. **Break Conditions & `Shadow Step` Interaction:**
   - Confirm `Veil of Shadow` breaks immediately on: (a) Slot 1 basic attack, (b) any offensive/targeted Slot 2–5/7 cast (including placing `Hunter Trap` or casting `Shadow Step`? Wait: allowing `Dodge` or `Shadow Step` without breaking stealth vs breaking on `Shadow Step`: recommend **breaking on `Shadow Step` or any attack/trap**, while allowing normal movement and `Dodge` so `Shadow Step +25%` + `Veil` cannot stack invisible teleport ambushes!), and (c) taking **any** direct or AoE hit damage (`0` i-frames).
4. **Hotbar Material Safety (`ENDER_PEARL`) & `+4% Né tránh` Integration:**
   - Endorse `04`'s `UseCooldownComponent` + `RIGHT_CLICK` event cancellation on `Veil of Shadow` (`Material.ENDER_PEARL`), ensuring Slot 8–9 Ender Pearls (if any) use distinct cooldown groups.
   - Note that `04` does not address Umbrakin's `+4% Né tránh` passive in `SkillExecutor` / `DamageCalculator`—confirm in Phase 3 whether `+4%` is Passive Evasion on direct non-wipe hits (`03` Primary) or `-8%` Dodge STA cost (`03`/`06` Zero-RNG Alt).

### 3.5. `Human`, `Dwarf`, `Beastfolk` – Remaining Technical & UX Alignment
1. **`Human Resolve` (`Human`):**
   - `04` §4.5.1 is clean (`12 STA`, `24s` CD, `5.0s` `+8%` outgoing DMG). Clarify in `SkillDefinition` that `+8%` applies additively in the `% Damage Bonus` bucket (per `G-11`, avoiding multiplicative runaway with `Precise Shot`/`Shadow Step`) and snapshots at cast completion.
2. **`Mountain Stance` (`Dwarf`):**
   - `04` §1.6.1 mentions *"Multiplicative/additive skill DR buffs... capped at 65% non-Ult / 75% Ult."* Remove the word *"additive"*—DR buffs MUST stack **strictly multiplicatively** (`G-07`).
   - Endorse `04`'s `Knockback Immunity` addition to `Mountain Stance` (`15 STA, 25s CD, 4.0s`), as long as `Unbreakable` keeps exclusive Hard-CC/Poise-break immunity.
   - Add an explicit guardrail in `SkillExecutor` / `MovementController`: `Dwarf` (`-3%` move speed) and `Beastfolk` (`+4%` move speed) combine with cast windup slows (`-40%` / `-60%`) with a **hard `>= 40%` base movement speed floor**, and **never** modify Soulslike Dodge dash velocity.
3. **`Predator Instinct` (`Beastfolk`):**
   - Both `03` and `04` independently converged on **`+12.0` FLAT `CRIT`** (`ModifierOperation.FLAT` via `StatManager`, clamped at `100.0%` per `StatType.CRIT`). Harmonize cost/CD to `14 STA` (or `15 STA`), `25.0s` CD, `6.0s` duration, `0.25s` micro-GCD.

---

## 4. Summary of Requested Revisions to `04_skill_mechanics_proposal.md` for Phase 3

1. **`Dragon Roar`:** Change `S` from `max(STR, INT)` to **`max(STR, INT, DEX, WIS)`**; adjust to `B = 14.0, M = 1.20, 18 Poise, -25% Slow 3.0s, 0.35s windup, 5.0m rad`.
2. **`Veil of Shadow`:** Remove **`+15%` Ambush Bonus Damage**; set `3.0s` duration, `28s` CD, `15 MP`; enforce **No Boss Encounter Reset** and break on `Shadow Step` / `Hunter Trap` / any attack or hit.
3. **`Celestial Blessing`:** Remove **`1.25x` Solo Bolster**; change shield formula to **`12% Caster Max HP + 0.5 × WIS`**; add **`15.0s` per-target `Celestial Grace` lockout**; enforce lowest-HP% party priority (`<= 5` total targets).
4. **`Elven Focus`:** Start `22s` CD on **consumption or `8s` expiry** (not activation); consume at **cast completion**; cap Slot 7 Ultimate CD reduction at **`4.5s` max**.
5. **Global Rules:** Enforce strictly **multiplicative DR** (`65%`/`75%` caps), additive `% Damage Bonus` bucket (`G-11`), `>= 40%` movement speed floor (protecting Dwarf during cast windups), and Dodge dash velocity independence from racial move-speed modifiers.
