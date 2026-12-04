# DEBATE 05 – Dodge, Shadow Step, Monotonic CombatClock, Poise Cancel & Elven Focus

**Status:** `CONSENSUS`  
**Cycles Run:** 1 (Unanimous alignment with `@qa-exploit-analyst` tightening on `Shadow Step`)  
**Participants:** `@skill-designer`, `@combat-designer`, `@race-designer`, `@qa-exploit-analyst`, `@class-designer`, `@balance-analyst`, `@coordinator`

---

## 1. Disputed Mechanics
1. **Clock Domain Mismatch (`CR-QA-07`):** `01` tracked `0.40s` Dodge i-frames in server ticks (`8 ticks`) while `04` tracked cooldowns via `System.nanoTime()`. At `10 TPS`, 8 ticks stretch to `0.80s` vs `0.85s` wall-clock CD (`94.1%` lag invulnerability).
2. **`Dodge` + `Shadow Step` i-Frame Chaining (`CR-04`, `CR-QA-05`):** `01`'s `0.85s` AGI-scaled Dodge CD + `0.25s` cast lock + `04`'s `0.25s` `Shadow Step` phase + `Deadeye Rhythm` CD refunds created up to `84%` burst invulnerability chaining, while `04`'s `+25%` next-attack buff on `Shadow Step` threatened `G2` crit burst caps.
3. **`0s` Dodge-Cancel Abuse (`CR-QA-07`):** Free `0s`-CD Dodge-cancelling of `Heavy Strike` windups allowed free `+Poise` Hyper-Armor and SFX spam.
4. **`Elven Focus` Pre-Pull Double-Dip & Ultimate Skew (`CR-QA-02`):** Activation-time cooldowns allowed banking `Elven Focus` before combat, and uncapped `-15%` shaved `9.0s` off `Divine Sanctuary`. Global CDR caps also varied across `03` (`50%`), `04` (`40%`), and `05` (`35%`).

## 2. Locked Rulings (`CONSENSUS`)
1. **Single Monotonic Clock (`CombatClock`):**
   - ALL combat timers — cooldowns, GCD, **`0.40s` (`400ms`) Dodge i-frames**, cast windups, status effects, CC DR windows, and combat tag (`6.0s`) — MUST read from `System.nanoTime()` (`CombatClock`) rather than server tick counts.
2. **Soulslike `Dodge` Contract (`F` + Double-`Shift`):**
   - **Input:** `F` (`PlayerSwapHandItemsEvent` cancelled on Hotbar 1–7) Primary + Double-Tap `Shift` (`300ms` window) Secondary; single crouch `Shift` remains untouched for building/sneaking.
   - **Timing & Cost:** Fixed **`25.0 STA`** (`22.5 STA` for Umbrakin Option B), **`1.20s` Base CD** with **`1.10s` hard AGI floor** (rejecting `01`'s `0.85s` floor), **`0.40s` (`400ms`) i-frames**, full **`0.40s` post-Dodge cast lockout** (cannot start skills inside active i-frames).
   - **Physics & Exclusions:** Horizontal `XZ`-only velocity (`1.10–1.15`, `0.15` small grounded hop only when grounded/`coyote <= 0.10s`, preserves `fallDistance`, zero vertical flight at `±90° pitch`). i-frames exclude `FALL`, `VOID`, `DROWNING`, `SUFFOCATION`, `REDIRECTED_BOND`, and Boss Wipe mechanics, and bypass Vanilla `noDamageTicks` (`0.5s`) for distinct RPG hits.
   - **Dodge-Cancel Penalty:** Cancelling an active cast windup with `Dodge` consumes `0` skill resource/full-CD, **immediately strips windup Hyper-Armor**, and applies a **`1.5s` cancel mini-cooldown** on the cancelled skill.
3. **`Shadow Step` (`Ranger` Slot 5) & `Deadeye Rhythm`:**
   - **`0.0s` i-frames** (pure directional blink up to **`7.0m`**, vertical delta `<= 1.5` blocks, full raycast LOS & solid-hitbox safety check, no wall-clipping).
   - Strict **`0.80s` post-Dodge lockout** after Dodge ends (`1.20s` total from Dodge start) before casting `Shadow Step`.
   - Speed buff trimmed to **`+15%` Move Speed for `2.0s`**; **dropped `04`'s `+25%` next-attack damage buff** (`+25%` moved/folded cleanly into Ranger precision baseline without single-hit crit burst breach; Phase 4 verifies Ranger DPS).
   - `Deadeye Rhythm` strictly capped at **`+4.0 STA` and `-0.5s` `Shadow Step` CD per Crit**, **`2.0s` ICD**, max `-3.0s` CD reduction per `Shadow Step` cycle.
4. **`Elven Focus` (`High Elf` Slot 6) & Global CDR Cap:**
   - Cost **`12 MP`**, **`22.0s` Cooldown starting ONLY upon consumption or `8.0s` buff expiry** (blocks pre-pull double-dipping).
   - Consumed atomically at **cast completion** of the next Class Skill (Slots 2–5) or Class Ultimate (Slot 7) (excludes Slot 1, Dodge, and self; safe with Dodge-cancel).
   - Reduces Slot 2–5 cooldown by **`15%`**, and caps Slot 7 Ultimate reduction at **`min(baseCD * 0.15, 4.0s)`** (max `-4.0s` on Ultimates).
   - **Global Multiplicative CDR Cap:** **`35%` maximum cooldown reduction** (`effectiveCD >= max(1.5s, baseCD * 0.65)`).

## 3. Minority Opinions
- None; all 4 technical reviewers and `@class-designer` concurred on tightening `Shadow Step` (`0.0s` i-frames, dropping `+25%` burst mod, `7.0m` blink) to close `TM-B03`/`CR-QA-05` permanently.
