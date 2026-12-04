# PHASE 2 CROSS-REVIEW: SKILL DESIGNER ON COMBAT FOUNDATION
**Reviewer:** Agent 04 – Skill Designer (`skill-designer`)  
**Target Document:** `01_independent_proposals/01_combat_foundation_proposal.md` (Agent 01 – Combat Designer)  
**Cross-Checked Against:** `04_skill_mechanics_proposal.md`, `MASTER_BLUEPRINT.md`, `CharacterResources.java`, `StatConfig.java`

> **Review Policy:** No rubber-stamping. Every section below evaluates mechanical, input-UX, and mathematical compatibility between the Combat Foundation (`01`) and the 31 combat profiles (`4+1` Slot 1 attacks + `20` Class Skills + `7` Racial Skills) in `04`.

---

## 1. Executive Verdict

`01_combat_foundation_proposal.md` establishes a strong analytical core (`StatConfig` CRIT clamp fix, hyperbolic `C = 150/(150+A_eff)`, `F` + double-tap `Shift` Dodge resolution, Vanilla HP scaling, and `CLAMP_CURRENT`-safe regen). However, cross-checking against the full 27-skill kit exposes **7 concrete mechanical/numerical discrepancies** that will break combat ergonomics, Hotbar UX, or mid/late-game resource tension if not resolved in Phase 3:

1. **CRITICAL – Ranger Slot 1 Bow Draw (`M_draw` via Right-Click) violates Blueprint II.2 Left-Click Hotbar UX.**
2. **CRITICAL – `MaxMP` (`wis-to-mp: 5.0`) + `%Max` Regen (`2.0 + 1.5% MaxMP`) causes infinite MP/STA by Lv 30–50 against flat skill costs.**
3. **CRITICAL – Weapon Tier `B` (`12 → 48`) vs Fixed Skill `B` causes Slot 1 Basic Attacks to out-damage Skills at Lv 50.**
4. **HIGH – Post-Dodge `0.25s` cast lockout is shorter than `0.40s` i-frames (invulnerable AoE cast window).**
5. **HIGH – `1.50s` STA regen delay on *all* STA spends starves Lv 1 Ranger/Vanguard rotations, whereas flat Poise damage (`30–55`) under-scales vs Lv 50 Poise (`212–530`).**
6. **MEDIUM – Boss Hard-CC & Knockback immunity makes trap/peel skills (`Hunter Trap`, `Frost Nova`, `Shield Bash`) lose identity unless secondary effects explicitly bypass immunity.**
7. **MEDIUM – Offhand `/ashen offhand` Vanilla shield conflicts with Slots 2–7 Right-Click casting.**

---

## 2. Detailed Audit by Focus Area

### 2.1 Hotbar Slot 1 Weapons & Focus Bolts vs `Arcane Bolt`

| Aspect | `01_combat_foundation_proposal.md` | `04_skill_mechanics_proposal.md` | Discrepancy & Required Fix |
|---|---|---|---|
| **Ranger Slot 1 Activation** | Uses Vanilla Bow draw force $f \in [0,1]$, $M_{\text{draw}} = 0.20 + 0.80 f^2$ (§1.2). | Left-Click fires RPG Quick Arrow (`0.50s` CD scaled by `AGI`), zero Vanilla bow charge or arrow items. | **Must Fix (`UX Conflict`):** In Minecraft, drawing a Vanilla bow uses **Right-Click**, which directly violates `MASTER_BLUEPRINT.md` II.2 (*Slot 1 = Left-click basic attack; Slots 2–7 = Right-click skills*), requires Vanilla arrow items, and conflicts with `Precise Shot` (Slot 2 windup). **Correction:** Unify ALL 4 classes on **Left-Click Slot 1**; reserve draw/windup for `Precise Shot` (`0.50s` cast). |
| **Arcanist/Warden Slot 1 vs `Arcane Bolt`** | 0-MP Focus/Relic Bolt (`14m` `ARCANE`/`INT` for Arcanist, `10m` `HOLY`/`WIS` for Warden), internal CD `0.75s` scaled by `AGI`. | `14m` (`0.55s`) for Arcanist (`M=0.95`), `10m` (`0.60s`) for Warden (`M=0.90`), restores `+2 MP` on hit. | **Good Alignment, Minor Polish:** `0.55s–0.75s` interval + `10–14m` range keeps Slot 1 clearly inferior in range/burst to `Arcane Bolt` (`22m`, `M=1.35`, `2.5s` CD, applies `Arcane Mark`). Recommend adding **`+2 MP` on hit** on Focus/Relic Bolts so mages/healers have active combat recovery when OOM. |
| **Weapon `B` Progression vs Skill `B`** | Slot 1 `B` scales `12 → 48` (Tier 1→5), and Lv 50 table assumes `Core Skill (B=75, M=1.8)`. | `04` wrote Lv 1 baseline `B = 12..30` without yet defining how `B` scales with level or weapon tier. | **Must Fix (`Math Sync`):** If Slot 1 reaches `B = 48` at Lv 50 while `Arcane Bolt` stays at `B = 12, M = 1.35` (`16.2` eff), Basic Attacks would deal `3x` skill damage! **Correction:** Define $B_{\text{skill}} = B_{\text{skill,base}} + k \cdot B_{\text{weapon}}$ (or scale `skills.yml` base `B` with weapon tier / character level so `Core Skill B` tracks ~`1.3x–1.6x` current-tier `B_weapon`). |
| **`AGI` Attack Speed Formula** | `DeltaAttackSpeed = 0.45 * AGI / (AGI + 150)` applied to `Attribute.ATTACK_SPEED`. | Needs consistent cadence across Melee, Bow, Focus, and Relic Slot 1. | **Enhancement:** Apply the exact same divisor `interval = baseInterval / (1.0 + DeltaAttackSpeed)` to **all 4 Slot-1 internal cooldowns** (`Bow/Focus/Relic` included, floored at `0.35s`) so `AGI` scales ranged/caster basic DPS uniformly with melee `q`. |

---

### 2.2 Dodge Input (`F` / `Shift`) & Cast-Cancel Ergonomics

1. **Endorsement of `F` (Primary) + Double-Tap `Shift` (`300ms`):**
   - `01` §2.1 solves the worst Minecraft UX trap: single-press `Shift` Dodge kills players near Tower cliffs and breaks crouch-aiming. **Agree strongly** with cancelling `PlayerSwapHandItemsEvent` (`F`) + `300ms` double-tap `Shift`, with `/ashen dodge <f|double-shift|both>`.
2. **Discrepancy — Post-Dodge Cast Lock (`0.25s` vs `0.40s`):**
   - `01` §2.2 specifies `0.40s` (`8 ticks`) i-frames **but** only a `0.25s` attack/cast lock during dash.
   - **Exploit Risk (`Calculated`):** Between `t = 0.25s` and `t = 0.40s`, a player can cast `Frost Nova`, `Shield Bash`, `Purifying Wave`, or `Dragon Roar` **while still invulnerable**!
   - **Required Fix:** Set `postDodgeActionLock = 0.40s` (`8 ticks`, matching full i-frame duration), **OR** immediately terminate remaining Dodge i-frames (`iFrameEnd = now`) the instant an attack or skill is triggered.
3. **Missing Rule in `01` — Dodge-Cancel During Cast Windup:**
   - `01` notes *"canceling basic-attack recovery into Dodge"*, but omits active **Skill Windup Cancelling** (`Heavy Strike` `0.55s`, `Precise Shot` `0.50s`, `Meteor Fall` `0.90s`).
   - **Required Sync:** Pressing Dodge (`F` / Double-`Shift`) during a skill windup **must cancel the windup** cleanly (consuming `0` skill MP/STA and `0s` skill CD, since resources/CD commit at cast completion) and execute Dodge (`25 STA` + Dodge CD). This is essential for Soulslike boss combat feel.
4. **Discrepancy — Offhand `/ashen offhand` vs Slots 2–7 Right-Click:**
   - If a Vanguard equips a real `Material.SHIELD` in `Slot 40` via `/ashen offhand`, holding a Skill Icon in Slots 2–7 and pressing Right-Click will trigger Vanilla Offhand Shield Raise (`EquipmentSlot.OFF_HAND`) unless explicitly blocked.
   - **Required Fix:** Disable Vanilla shield blocking on `PlayerInteractEvent` (`OFF_HAND` cancelled whenever holding Slots 1–7, or globally in AshenRPG combat; Vanguard blocks via `Counter Stance` / `Iron Wall` instead).

---

### 2.3 `POISE`, Interrupt Timing & Hyper-Armor

1. **Alignment:**
   - `01` §3.3 (`POISE` reset to `100%` after Stagger + `2.5s` Poise-Break Immunity + `50%` Poise reduction behind Shields) cleanly prevents infinite stagger-lock and integrates directly with `Arcane Shield` / `Sacred Shield` / `Celestial Blessing`.
2. **Discrepancy — Flat Poise Damage vs Scaling `MaxPoise` (`65 → 530`):**
   - **Math Check (`Calculated`):** In `01` §5.1–5.2, naked `MaxPoise` grows `65` (Lv 1) → `212` (Lv 50) and geared Vanguard hits `530`. Meanwhile, `01` §3.3 sets skill Poise damage at flat `12–18` (light) and `30–55` (heavy).
   - At Lv 1 (`65` Poise), `Heavy Strike` (`30`) + `Shield Bash` (`35`) = `1.0x` Poise Break (`2` skills). At Lv 50 (`212–530` Poise), `55` Poise damage is only `10%–26%` of the bar—meaning Poise Breaks virtually disappear at Lv 50 PvP/Elites, OR mobs hitting Lv 50 players never interrupt casts!
   - **Required Fix:** Either keep `MaxPoise` flatter (`def-to-poise: 0.75–1.0`, cap `~180–250` at Lv 50) **or** scale outgoing Poise damage slightly with character level/weapon tier (e.g. `poiseDmg = basePoiseDmg * (1 + 0.02 * (level - 1))`).
3. **Hyper-Armor Unification & Interrupt Fizzle Rule:**
   - Unify Hyper-Armor as **`50%` incoming Poise damage reduction during cast windup** (`Heavy Strike`, `Meteor Fall` second half), reserving **100% Poise-Break Immunity** strictly for `Unbreakable` (Ultimate). Avoid mutating `MaxPoise` mid-cast (prevents `CLAMP_CURRENT` / dirty-save side effects).
   - Explicitly adopt `04`'s **Interrupt Fizzle Penalty**: on Poise-break mid-windup -> `1.0s` Stagger + `50%` skill resource cost + `2.0s` Fizzle Cooldown (instead of losing a full 50s Ultimate CD).
4. **Java API Guardrail Reminder (`CharacterResources.java` L118–124):**
   - When draining Poise on hit, `PoiseManager` must clamp `Math.min(poiseDmg, currentPoise)` before calling `ResourceManager.consume`, because `CharacterResources.consume` returns `INSUFFICIENT_RESOURCE` without modifying `current` when `amount > current`.

---

### 2.4 CC Diminishing Returns (DR) Categories vs 27 Skills

Auditing `01` §3.4 against all CC-capable skills in `04`:

| Skill | CC Output in `04` | `01` DR Category & Boss Rule | Identified Gap / Required Adjustment |
|---|---|---|---|
| `Shield Bash` | `1.2s` Stun + Interrupt + `0.4` KB | `HARD_CC` + `KNOCKBACK` (Boss: `Immune`) | **Gap:** If Bosses are `HARD_CC` immune, `Shield Bash` must still deal `35` Poise damage so it contributes to Boss Poise-Break Stagger; and on Elite/Normal mobs, the **cast-interrupt** effect should succeed even if Stun DR is at `IMMUNE` (4th hit). |
| `Counter Stance` | `1.0s` Stagger on Riposte | Ambiguous: Poise-Break Stagger vs `HARD_CC` Stun | **Clarify:** Riposte deals `40` Poise damage + `0.8s` `HARD_CC` Stun (so it respects Stun DR in PvP and doesn't bypass Boss CC rules). |
| `Frost Nova` | `1.25s` Freeze + `3.0s` Chill `-35%` + `0.5` KB | `ROOT` + `SLOW` + `KNOCKBACK` | **Chain Risk:** Separate `ROOT` and `HARD_CC` DR buckets allow `Frost Nova (1.25s) -> Hunter Trap (1.8s) -> Shield Bash (1.2s) -> Meteor Fall (1.0s)` = `5.25s` continuous lock, and `01` blocks Dodge while Rooted! **Fix:** Either let **Dodge break `ROOT`** (spending 25 STA), OR link `ROOT` and `HARD_CC` under a shared `IMMOBILIZE_DR` bucket (or cap `ROOT` against Bosses as `50% SLOW` instead of total immunity so `Frost Nova` isn't purely Chill). |
| `Hunter Trap` | `1.8s` Root + `4.0s` Exposed (`+15%` CRIT DMG) | `ROOT` (Boss: `Immune`) | **Good Synergy:** Even when Bosses ignore `ROOT`, `Exposed (+15% CRIT DMG)` + `20` Poise damage still apply, keeping `Hunter Trap` valuable in Boss fights. |
| `Purifying Wave` | Cleanses `2` debuffs + `1.5s` immunity + `1.2` KB | Cleanses DoTs (`01` §3.5) | **Clarify:** Specify `Purifying Wave` cleanses DoTs (`Burn`/`Bleed`/`Poison`), `SLOW`, `Armor Sunder`, and `ROOT` (cannot be cast while `HARD_CC` Stunned). |
| `Dragon Roar` / `Rain of Arrows` / `Divine Sanctuary` | `-30%` / `-25%` / `-20%` Slow | `SLOW` (`-65%` stack cap; Boss `50%`) | **Alignment:** Use **strongest Slow wins** (or `01`'s `-65%` cap); `50%` Boss Slow effectiveness fits well. |

---

### 2.5 Resource Economy, Regen & Cooldown Ergonomics (`Calculated` Mismatch)

Testing `01` §4.1's regen and `STA`/`MP` scaling against `04`'s skill costs reveals **two critical economy failures**:

1. **Late-Game Infinite MP & Infinite STA (`Calculated`):**
   - Under `01` §1.1 & §4.1:
     - **Lv 50 Geared Arcanist (`MaxMP = 1,350`, `WIS 200`):** In-combat MP regen = $2.0 + 0.015 \times 1350 = \mathbf{22.25\text{ MP/s}}$.
     - **Full Arcanist Skill Rotation Burn (`04`):** `Arcane Bolt` ($10/2.5\text{s} = 4.0$) + `Flame Burst` ($20/8\text{s} = 2.5$) + `Frost Nova` ($18/12\text{s} = 1.5$) + `Arcane Shield` ($22/16\text{s} = 1.38$) + `Meteor Fall` ($45/50\text{s} = 0.90$) = **$\mathbf{10.28\text{ MP/s}}$** (and even lower with `+4 MP` Arcane Mark detonation & `+2 MP` Slot 1!).
     - **Result:** Regen (`22.25 MP/s`) is **>2x higher** than full-cooldown spam (`10.28 MP/s`)! `MP` ceases to exist as a tactical resource by Lv 25–30.
     - **Same check for Lv 50 Geared Ranger (`MaxSTA ~ 280`):** In-combat STA regen = $14.0 + 0.04 \times 280 = \mathbf{25.2\text{ STA/s}}$ vs full rotation (`~6.4 STA/s`) + 1 Dodge every `3s` (`8.3 STA/s`) = **$\mathbf{14.7\text{ STA/s}}$**!
   - **Required Phase 3 Fix (Joint with Balance Analyst & Combat Designer):**
     - **Option 1 (Recommended):** Keep `MaxMP` growth moderate (`wis-to-mp: 2.0–2.5`, Lv 50 `MaxMP ~ 350–500`), drop % regen scaling (`MP_incombat = 2.0 + 0.5% MaxMP`, `STA_incombat = 8.0 + 2.0% MaxSTA`), **OR**
     - **Option 2:** Scale skill resource costs with level (`cost = baseCost * (1 + 0.025 * (level - 1))`) so Lv 50 skills cost ~`2.2x` Lv 1 costs, matching the `2.2x–3.5x` regen growth!
2. **Early-Game Lv 1 STA Starvation from `1.50s` Regen Delay on All STA Spends:**
   - Under `01` §4.1, **every** STA spend triggers a `1.50s` regen pause (`delay = 1.5s`).
   - At Lv 1 (`110 STA`), a Vanguard opening with `Shield Bash` (`15`) + `Heavy Strike` (`22`) + `2 Dodges` (`50`) = `87 STA` spent in `3s`, with **zero STA regenerated** during those `3s` because every skill resets the `1.50s` pause! Only `23 STA` remains—unable to Dodge a 3rd attack or cast `Unbreakable` (`40 STA`).
   - **Recommended Fix:** Apply the full `1.50s` regen pause **only to Dodge** (Soulslike dodge discipline), and use a **`0.50s` micro-pause** (or `0s` pause) on Class/Racial STA skills, OR reduce Dodge cost from `25 STA` → **`20 STA`** (`5.5` base dodges at Lv 1 instead of `4.4`).
3. **Cooldown & GCD Alignment:**
   - `01` does not define a Skill Global Cooldown (GCD). Confirm adoption of `04`'s **`0.50s` standard GCD** (`0.25s` micro-GCD for `Counter Stance`, `Arcane Shield`, `Elven Focus`, `Veil of Shadow`), `System.nanoTime()` wall-clock storage, and cross-relog cooldown retention in RAM.

---

## 3. Summary of Actionable Phase 3 Debate Items

1. **Ranger Slot 1 Left-Click vs Bow Charge:** Convert Slot 1 Bow to Left-Click fixed-interval shot (`04`) and keep draw windup on `Precise Shot`.
2. **Skill `B` vs Weapon Tier `B` Formula:** Couple skill `B` to level/weapon tier so Slot 1 Basic Attacks never overtake Slots 2–5 at Lv 50.
3. **Resource Regen vs Cost Scaling:** Fix Lv 50 `22.25 MP/s` & `25.2 STA/s` regen overshoot vs flat skill costs (and soften Lv 1 `1.5s` STA skill regen pause / `25 → 20 STA` Dodge cost).
4. **Dodge Lockout & Windup Cancel:** Align post-Dodge skill lock to **`0.40s`** (or cancel remaining i-frames on cast) and formalize `0`-cost Dodge-cancel during cast windups.
5. **Poise & Boss CC:** Normalize Lv 50 Poise scale (`65 → 530` vs flat `30–55` Poise dmg), unify Hyper-Armor (`50%` Poise DR), and guarantee secondary utility on `Hunter Trap` / `Frost Nova` / `Shield Bash` against CC-immune Bosses.
