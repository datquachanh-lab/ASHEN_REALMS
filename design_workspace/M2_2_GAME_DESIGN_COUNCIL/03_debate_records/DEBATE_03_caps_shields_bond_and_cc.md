# DEBATE 03 – Multiplicative Buff-DR Cap, Shield Pool Cap, Guardian Bond, CC DR & Poise

**Status:** `CONSENSUS`  
**Cycles Run:** 1 (Full convergence across all 6 specialists)  
**Participants:** `@combat-designer`, `@class-designer`, `@race-designer`, `@skill-designer`, `@balance-analyst`, `@qa-exploit-analyst`, `@coordinator`

---

## 1. Disputed Mechanics
1. **Damage Reduction Cap Drift (`CR-QA-01`, `CR-02`):** `01` allowed `D_mod` floor `0.10` (`90%` buff DR → `98%` total DR with `C=0.20`); `02`+`03`+`04` stacked `Iron Wall` + `Unbreakable` + `Mountain Stance` above `73%`.
2. **Shield Cap Contradictions (`CR-QA-01`, `NUM-05`):** Proposals conflicted between `40%`, `50%`, and `04`'s `100% MaxHP` exception for `Unbreakable`; `Arcane Shield` (`25 + 1.8*INT + 1.2*WIS`) hit the full cap in 1 cast; `Seraphim Celestial Blessing` had a `1.25×` solo bolster (`04`) and `12% HP + 0.5*WIS` (`03`) allowing `Seraphim Vanguard` to out-shield `Warden` without a party lockout.
3. **`Guardian Bond` Crash & Double-Mitigation (`CR-03`, `CR-QA-04`):** Missing 1-hop loop guard caused mutual-tether `StackOverflowError`, and post-mitigation forwarding doubled armor mitigation.
4. **CC Chains & `CLAMP_CURRENT` Poise (`CR-05`, `CR-QA-09`):** Separate `HARD_CC` / `ROOT` buckets enabled `5s+` stun+root chains, and temporary `+maxPoise` buffs failed to increase `currentPoise` under M2.1 `CLAMP_CURRENT`.

## 2. Locked Compromise Rulings (`CONSENSUS`)
1. **Two-Tier Multiplicative DR Cap:**
   - Armor/Res `C = max(0.20, 150.0 / (150.0 + A_eff))` (max `80%` armor DR).
   - Active Buff-DR combined multiplicatively and strictly capped at **`65%` Non-Ultimate** (multiplier floor `0.35`) and **`75%` Including an Ultimate** (multiplier floor `0.25`).
   - Hard Combined Damage Floor `max(0.12, C * BuffDR)` → absolute minimum `12%` damage (`<= 88%` combined DR on all non-parry hits).
   - `Counter Stance` deals **fixed stat-scaled riposte damage (`S=STR`)**, negates `75%` of **max 1 direct hit/projectile** during `1.5s`, and ignores DoTs / `UNBLOCKABLE` mechanics.
   - `Dwarf Mountain Stance` strips Knockback Immunity (exclusive to `Vanguard` & `Divine Sanctuary`), cleanly remaining `-20%` incoming DR (`15 STA`, `25s CD`, `4.0s`).
2. **Unified Shield Cap (`45% MaxHP`, Zero Exceptions):**
   - **No `100% Unbreakable` override.** Total combined active shields on any player (in RAM only, shortest-remaining-duration absorbed first) strictly capped at **`45% MaxHP`** (`Unbreakable` grants a `~22–25% MaxHP` shield + `-35%` DR).
   - **`Arcane Shield`** halved to **`12 + 0.90 * INT + 0.60 * WIS`** (`~18–22% MaxHP` at Lv 5/50) so a single cast leaves headroom rather than saturating cap.
   - **`Celestial Blessing` (`Seraphim`):** Delete `04`'s `1.25×` solo bolster; rescale to **`6% Caster MaxHP + 0.80 * WIS`** (`15 MP`, `28s CD`, `5.0s`); `100%` self in M2.2 Solo / up to `5` lowest-HP% allies (`10m`) in M6 Party; add mandatory **`15.0s` `Celestial Grace` per-target lockout** preventing 5-Seraphim shield rotation chains.
   - **`Divine Sanctuary` (`Warden` Ult):** Non-stacking zone aura (`1` active instance effect per target, `60s CD`, `50 MP` scaled).
3. **`Guardian Bond` Safety Contract:**
   - Pre-mitigation **`25%` split** (`75%` mitigated by Ally `DEF/RES`; `25%` forwarded with `DamageFlag.REDIRECTED_BOND` mitigated once by Warden `DEF/RES`).
   - Strict **1-hop enforcement** (`REDIRECTED_BOND` cannot re-trigger Bond, `Counter Stance`, or Evasion); reject self/mutual/cyclic tethers (max 1 incoming bond per target); auto-break if distance `> 16.0m` or `Warden HP < 20% MaxHP`.
4. **Unified CC DR & `CLAMP_CURRENT`-Safe Hyper-Armor:**
   - Single merged **`HARD_CC + ROOT`** `12.0s` Diminishing Returns bucket (`100% → 50% → 25% → 3.0s Immunity`).
   - Slows are non-additive (strongest applies), capped at `-50%` normal / **`-30%` vs Bosses** (Player move speed floor `>= 40%`).
   - Bosses convert Hard CC / Root / Knockback to Poise damage while guaranteeing secondary debuffs (`Exposed`, `Chill`, `Sunder`) still apply (`Precise Shot` bonus damage keys to `Trapped` mark rather than requiring Root). Non-Boss `Shield Bash` interrupts retain priority even on CC-immune targets.
   - Replace temporary `+maxPoise` buffs with transient **Poise Damage Reduction (`%` Hyper-Armor)**: `50%` Poise DR during `Heavy Strike` windup; `50%` Poise DR while `Arcane Shield` holds. Player Poise Break causes `1.0s` Stagger + `50%` fizzle cost + `2.0s` skill fizzle CD, then immediately restores `POISE` to **`100% MaxPOISE`** + grants **`2.5s` Stagger Immunity**.

## 3. Minority Opinions
- `@skill-designer` noted readiness to accept `40% MaxHP` Shield Cap if Phase 4 shows `45%` sustains too strongly; `@balance-analyst` & `@race-designer` concurred on `45% MaxHP` as exact middle ground between `40%` (`02`) and `50%` (`01`/`04`), subject to Phase 4 EHP stress check.
