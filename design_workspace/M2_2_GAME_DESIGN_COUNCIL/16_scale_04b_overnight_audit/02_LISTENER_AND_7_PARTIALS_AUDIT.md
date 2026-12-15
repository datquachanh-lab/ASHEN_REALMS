# M3-R4-SCALE-04B — Listener & 7-Partial Static Audit and Patch Specification

**Branch / Base Commit:** `codex/scale-04b-review` (`370eca10`)  
**Author Role:** `@paper-listener-fixer` (Swarm Read-Only Audit & Design Spec under `.agents/rules/game-design-council.md`)  
**Date:** 2026-12-15  
**Scope:**
1. Root-cause analysis, minimal Java patch specs, and deterministic JUnit test specs for `SummonWindow` (`PaperSkillScene.watchBash` / `SummonWindow.java` / `CombatSkillBridge.Scene` seam).
2. Line-verified static audit of the 7 `PARTIAL` rows in [MATRIX.md](../../../review/scale-04b/MATRIX.md) (`DMG-05`, `CC-01`, `CC-03`, `CC-04`, `ADM-01`, `ADM-03`, `ADM-04`) across `src/main/java/com/ashenrealms/rpg/listeners/` and read-only collaborators.

---

## Epistemic Status Legend

- **Measured:** Direct command or test output reported in this swarm session or recorded in immutable baseline artifacts:
  - Swarm baseline `mvn -o -B test` on `370eca10` reported by `@verifier` (board `#7`): **Tests run: 1070, Failures: 0, Errors: 0, Skipped: 0**.
  - Prior Paper/offline evidence recorded in [SCALE_04B_REVIEW.md](../../../SCALE_04B_REVIEW.md), [MATRIX.md](../../../review/scale-04b/MATRIX.md), and [results.json](../../../review/scale-04b/results.json).
- **Static Analysis:** Behavior, defects, and invariants established strictly by line-by-line inspection of source files on `370eca10`.
- **Pending Owner Unblock:** Proposed Java code changes and new JUnit tests (not compiled or executed; awaiting Project Owner authorization to lift/amend the M2.2 read-only rule in `.agents/rules/game-design-council.md`).

---

## Part 1 — `SummonWindow` Dead/Offline First-Caster Fallback (`370eca10`)

### 1.1 Root-Cause Analysis (`Static Analysis`)

1. **Single-Claim Overwrite Loss in `SummonWindow.java` (`L13, L16-18, L22-27`):**
   - `SummonWindow.pending` is `Map<NonPlayerTarget, Claim>` (`L13`), and `arm(NonPlayerTarget mob, int tick, Runnable reward)` uses `pending.putIfAbsent(mob, new Claim(tick, reward))` (`L17`).
   - If Caster A executes `shield_bash` on a warming-up Evoker at tick `T_A`, `claimA` is stored. Any subsequent `shield_bash` by Caster B at tick `T_B >= T_A` is **silently discarded** by `putIfAbsent`.
   - If Caster A quits (`PlayerQuitEvent` -> `PaperCombat.quit` -> `PaperSkills.quit` -> `retire` -> `bridge.clearSession`), dies (`DeathPenaltyListener` -> `CombatLife.claim` -> `PaperSkills.quit`), or changes worlds (`PaperSkills.world` -> `join` -> `retire`) before `EntitySpellCastEvent` (`SUMMON_VEX`), `SummonWindow.release` (`L22-27`) pops `claimA`, returns `true`, cancels `SUMMON_VEX` in `PaperSkills.spellRelease` (`PaperSkills.java:177-180`), and runs `claimA.reward` at `ServerTickEndEvent`.
   - Inside `CombatSkillBridge.resolve` (`CombatSkillBridge.java:251-253`), `claimA.reward` sees `!current(ownerA)` and awards **zero** Resolve. Caster B's legitimate claim was already dropped at `arm` time.

2. **Missing Per-Caster Active Predicate Across `CombatSkillBridge.Scene.watchBash` (`CombatSkillBridge.java:14, 244-256` & `PaperSkillScene.java:44-46`):**
   - Even if `SummonWindow` preserves an ordered list of candidate `Claim`s, `SummonWindow` must know whether each candidate claimant is still active at `waiting`, `finish`, and `release` time.
   - Currently, `CombatSkillBridge.Scene.watchBash` (`CombatSkillBridge.java:14`) accepts only `(NonPlayerTarget target, Runnable onInterrupt)`, and `PaperSkillScene.watchBash` (`PaperSkillScene.java:44-46`) receives no `Life owner` or `BooleanSupplier active` predicate.
   - Relying on `PaperSkillScene.inspect(...)` (`PaperSkillScene.java:200`) as an implicit thread/field side-channel to guess the caster would be unsafe: direct callers of `watchBash` (such as QA probe `CB` in `SCALE_04B_REVIEW.md:12`) bypass `inspect` and would read `null` or a stale caster from an earlier check.
   - Therefore, a complete fix requires:
     - **Owned listener patch:** Extending `SummonWindow` (`Claim(int tick, BooleanSupplier active, Runnable reward)`) and adding the 3-arg `PaperSkillScene.watchBash(NonPlayerTarget target, BooleanSupplier active, Runnable onInterrupt)` overload while keeping 2-arg `watchBash(NonPlayerTarget, Runnable)` delegating `() -> true`.
     - **Unowned core collaborator patch (escalated to `@coordinator` / `@combat-fixer`):** Adding a backwards-compatible default method `watchBash(NonPlayerTarget target, BooleanSupplier active, Runnable onInterrupt)` to `CombatSkillBridge.Scene` (`CombatSkillBridge.java:14`) and passing the live `stillOwner` predicate from `CombatSkillBridge.resolve` (`CombatSkillBridge.java:244-255`).

3. **Fallthrough Behaviour When All Claimants Are Inactive at `release`:**
   - Look at `PaperSkills.spellRelease` (`PaperSkills.java:177-183`):
     - If all claimants for `target` are dead/offline/expired at `SUMMON_VEX` release, `SummonWindow.waiting(target)` / `SummonWindow.release(...)` returns `false` and clears the inactive queue.
     - `spellRelease` cleanly falls through to `else if (!event.isCancelled() && stunnedAtRelease(scene.registry, target, world.getUID()))` (`L181-183`), still blocking the spell if the Evoker remains stunned without awarding phantom Resolve to an inactive caster.
   - If Caster A is active at `release`, A wins FIFO and B gets nothing (**single-reward-per-summon invariant**).
   - If Caster A became inactive either before or after Caster B bashed, `release` skips A and selects the first `valid(tick) && active.getAsBoolean()` claimant (B), cancelling `SUMMON_VEX` and rewarding B on `ServerTickEndEvent` (`finish`) provided B remains active and the event remains cancelled at tick end.

---

### 1.2 Proposed Minimal Patch Diffs (`Pending Owner Unblock`)

#### A. Owned File: `src/main/java/com/ashenrealms/rpg/listeners/SummonWindow.java`

```diff
--- a/src/main/java/com/ashenrealms/rpg/listeners/SummonWindow.java
+++ b/src/main/java/com/ashenrealms/rpg/listeners/SummonWindow.java
@@ -6,32 +6,48 @@ import java.util.function.*;
 
 /** Main thread only. One first strike per continuously observed Evoker warmup. */
 final class SummonWindow {
-    private record Claim(int tick, Runnable reward) {
+    private record Claim(int tick, BooleanSupplier active, Runnable reward) {
         boolean valid(int now) { return Integer.compareUnsigned(now-tick,20)<=0; }
+        boolean usable(int now) { return valid(now) && active.getAsBoolean(); }
     }
-    private record Release(int tick, Runnable reward, BooleanSupplier cancelled) {}
-    private final Map<NonPlayerTarget,Claim> pending=new HashMap<>();
+    private record Release(int tick, BooleanSupplier active, Runnable reward, BooleanSupplier cancelled) {}
+    private final Map<NonPlayerTarget,List<Claim>> pending=new HashMap<>();
     private final List<Release> released=new ArrayList<>();
 
     void arm(NonPlayerTarget mob,int tick,Runnable reward) {
-        pending.putIfAbsent(mob,new Claim(tick,reward));
+        arm(mob,tick,()->true,reward);
     }
-    boolean waiting(NonPlayerTarget mob) { return pending.containsKey(mob); }
+    void arm(NonPlayerTarget mob,int tick,BooleanSupplier active,Runnable reward) {
+        pending.computeIfAbsent(Objects.requireNonNull(mob),ignored->new ArrayList<>())
+                .add(new Claim(tick,Objects.requireNonNull(active),Objects.requireNonNull(reward)));
+    }
+    boolean waiting(NonPlayerTarget mob) {
+        List<Claim> claims=pending.get(mob);
+        return claims!=null && claims.stream().anyMatch(c->c.active.getAsBoolean());
+    }
     void retire(NonPlayerTarget mob) { pending.remove(mob); }
 
     boolean release(NonPlayerTarget mob,int tick,BooleanSupplier cancelled) {
-        Claim first=pending.remove(mob);
-        if (first==null || !first.valid(tick) || cancelled.getAsBoolean()) return false;
-        released.add(new Release(tick,first.reward,cancelled));
-        return true;
+        List<Claim> claims=pending.remove(mob);
+        if (claims==null || cancelled.getAsBoolean()) return false;
+        for (Claim claim:claims) {
+            if (claim.usable(tick)) {
+                released.add(new Release(tick,claim.active,claim.reward,cancelled));
+                return true;
+            }
+        }
+        return false;
     }
 
     void finish(int tick,Predicate<NonPlayerTarget> warming) {
         // Check the final event result after other listeners. Never retain events across ticks.
         var check=List.copyOf(released);
         released.clear();
-        pending.entrySet().removeIf(e -> !e.getValue().valid(tick) || !warming.test(e.getKey()));
-        for (Release r:check) if (r.tick==tick && r.cancelled.getAsBoolean()) r.reward.run();
+        pending.entrySet().removeIf(e -> {
+            e.getValue().removeIf(claim -> !claim.usable(tick));
+            return e.getValue().isEmpty() || !warming.test(e.getKey());
+        });
+        for (Release r:check) if (r.tick==tick && r.cancelled.getAsBoolean() && r.active.getAsBoolean()) r.reward.run();
     }
     void clear() { pending.clear(); released.clear(); }
 }
```

#### B. Owned File: `src/main/java/com/ashenrealms/rpg/listeners/PaperSkillScene.java`

```diff
--- a/src/main/java/com/ashenrealms/rpg/listeners/PaperSkillScene.java
+++ b/src/main/java/com/ashenrealms/rpg/listeners/PaperSkillScene.java
@@ -11,6 +11,7 @@ import org.bukkit.persistence.PersistentDataType;
 import org.bukkit.util.BoundingBox;
 import org.bukkit.util.Vector;
 import java.util.*;
+import java.util.function.BooleanSupplier;
 import java.util.concurrent.ThreadLocalRandom;
 import static com.ashenrealms.rpg.combat.CombatTarget.*;
 import static com.ashenrealms.rpg.skills.SkillPorts.*;
@@ -42,7 +43,10 @@ final class PaperSkillScene implements CombatSkillBridge.Scene {
     }
     final SummonWindow summons=new SummonWindow();
     @Override public void watchBash(NonPlayerTarget target, Runnable onInterrupt) {
-        if (summoning(target, true)) summons.arm(target, Bukkit.getCurrentTick(), onInterrupt);
+        watchBash(target, () -> true, onInterrupt);
+    }
+    @Override public void watchBash(NonPlayerTarget target, BooleanSupplier active, Runnable onInterrupt) {
+        if (summoning(target, true)) summons.arm(target, Bukkit.getCurrentTick(), active, onInterrupt);
     }
 
     boolean summoning(NonPlayerTarget target, boolean warming) {
```

#### C. Unowned Collaborator Patch Required: `src/main/java/com/ashenrealms/rpg/skills/CombatSkillBridge.java`

*(Reported to `@coordinator`; NOT edited by `@paper-listener-fixer`)*

```diff
--- a/src/main/java/com/ashenrealms/rpg/skills/CombatSkillBridge.java
+++ b/src/main/java/com/ashenrealms/rpg/skills/CombatSkillBridge.java
@@ -11,6 +11,9 @@ import static com.ashenrealms.rpg.skills.SkillPorts.*;
 public final class CombatSkillBridge implements WorldPort,Ledger,Sink,AutoCloseable {
     public interface Scene {
         Life lifeOf(UUID id);
         default void watchBash(NonPlayerTarget target, Runnable onInterrupt) {}
+        default void watchBash(NonPlayerTarget target, java.util.function.BooleanSupplier active, Runnable onInterrupt) {
+            watchBash(target, onInterrupt);
+        }
         CombatTarget target(UUID id);
         Target playerView(PlayerTarget player);
@@ -243,14 +246,18 @@ public final class CombatSkillBridge implements WorldPort,Ledger,Sink,AutoCloseable {
                     && i.cast().skill().behavior()==SkillBehaviorId.SHIELD_BASH) {
                 Life owner=i.cast().life();
                 var entry=resources.getResources(owner.id()).orElse(null);
-                if (entry!=null) scene.watchBash(mob, new Runnable() {
-                    private boolean consumed;
-                    public void run() {
-                        if (consumed) return;
-                        consumed=true;
-                        if (current(owner) && resources.hasActiveEntry(owner.id()) && !resources.isCustodyPending(owner.id())
-                                && resources.getResources(owner.id()).orElse(null)==entry)
-                            casts.executor().nativeInterrupt(r);
-                    }
-                });
+                if (entry!=null) {
+                    java.util.function.BooleanSupplier active = () -> current(owner)
+                            && resources.hasActiveEntry(owner.id())
+                            && !resources.isCustodyPending(owner.id())
+                            && resources.getResources(owner.id()).orElse(null)==entry;
+                    scene.watchBash(mob, active, new Runnable() {
+                        private boolean consumed;
+                        public void run() {
+                            if (consumed) return;
+                            consumed=true;
+                            if (active.getAsBoolean()) casts.executor().nativeInterrupt(r);
+                        }
+                    });
+                }
             }
```

### 1.3 Deterministic JUnit Test Specs for `SummonWindowTest.java` (`Pending Owner Unblock`)

Append to `src/test/java/com/ashenrealms/rpg/listeners/SummonWindowTest.java` (using `java.util.concurrent.atomic.AtomicBoolean` / `AtomicInteger`):

1. **`inactiveFirstCasterFallsBackToSecondActiveCasterBeforeAndAfterArm`:**
   - Case A (A quits/dies after B bashes): `activeA = true`, `activeB = true`; `arm(mob, 100, activeA::get, a::incrementAndGet)` and `arm(mob, 102, activeB::get, b::incrementAndGet)`. Set `activeA = false` at tick 105, `finish(105, t -> true)`. Assert `window.waiting(mob)` is `true`, `release(110)` returns `true`, `cancelled = true`, `finish(110, t -> false)` yields `a == 0, b == 1`.
   - Case B (A quits/dies before B bashes): `arm(mob, 100, activeA::get, a::incrementAndGet)`, set `activeA = false`, then `arm(mob, 103, activeB::get, b::incrementAndGet)` (also test with/without an intervening `finish(102, t -> true)`). Assert `release(112)` returns `true`, `cancelled = true`, `finish(112, t -> false)` yields `a == 0, b == 1`.
2. **`expiredFirstCasterFallsBackToSecondValidCasterAndThirdStaysSingleReward`:**
   - Arm A at tick `100` (`active = true`), B at tick `105` (`active = true`), C at tick `106` (`active = true`). Without calling `finish` between `120` and `121`, call `release(121)`: A is expired (`121 - 100 = 21 > 20`), B is valid (`121 - 105 = 16 <= 20`). Assert `release(121)` returns `true`, `cancelled = true`, `finish(121, t -> false)` awards `b == 1` only (`a == 0, c == 0`).
3. **`allInactiveClaimantsNeverCancelOrCreditAndClearPending`:**
   - Arm A (`activeA = true`) at tick `100` and B (`activeB = true`) at tick `102`; flip both `activeA = false`, `activeB = false`. Assert `window.waiting(mob)` is `false` and `release(105)` returns `false`; even if `activeA` is flipped back `true` afterward and `cancelled = true`, `finish(105, t -> false)` awards `0` rewards.
4. **`casterBecomesInactiveBetweenReleaseAndTickEndAwardsZero`:**
   - Arm A (`activeA = true`) at tick `100`; `release(105)` returns `true`; set `activeA = false`; `cancelled = true`; `finish(105, t -> false)` awards `0` rewards.
5. **`generationFenceAndRetireApplyAcrossMultipleClaimants`:**
   - Arm A and B on `mob` (`gen = 1`); assert `release(gen2Mob, 102)` returns `false` while `mob` (`gen = 1`) still waits; call `retire(mob)` and assert `waiting(mob)` is `false` and `release(102)` returns `false`.

---

## Part 2 — Deep Static Audit of the 7 `PARTIAL` Rows in `review/scale-04b/MATRIX.md`

### Summary Matrix of Audit Findings

| Row | Status in `MATRIX.md` | Verified Owned Listener Defects | Verified Unowned Collaborator Defects | Offline Unit Test Gaps | Live Paper / Client QA Required |
|---|---|---|---|---|---|
| **DMG-05** | `PARTIAL` | None found | None found | `PaperSkillPipelineTest` lacks `ENTITY_SWEEP_ATTACK` cancellation & multi-mob sweep tests | Real client hold-click + live primary swing vs Golem + controlled `ENTITY_SWEEP_ATTACK` on Paper |
| **CC-01** | `PARTIAL` | `SummonWindow` / `PaperSkillScene.watchBash` dead/offline first-caster blocks second caster | `CombatSkillBridge.Scene.watchBash` missing active predicate; `PassiveEngine.Context.nativeBash` AoE overwrite (`@combat-fixer`) | `SummonWindowTest` multi-caster fallback; `NativeBashTest` AoE Evoker + 2nd mob (`@combat-fixer`) | Live player `shield_bash` on warming-up Evoker + Resolve delta check |
| **CC-03** | `PARTIAL` | Same as `CC-01`; also scope note: `PaperSkills` cancels `EntityMoveEvent` & `EntitySpellCastEvent`, **not** mob melee/ranged/targeting | Same as `CC-01`; `MobCombatSink` / `CcDrTracker` verified clean to 1 ns | `MobSpellReleaseTest` + `SummonWindowTest` multi-caster | Real player `shield_bash` interrupting warm-up, exact 1 ns immunity boundary on Paper, multi-caster Evoker |
| **CC-04** | `PARTIAL` | `PaperSkills.immobilized` (`L197-204`) ignores `CombatLife` stun/root deadlines (`peekStatus`) | `ActiveEffectRegistry.putBuff` (`L40`) leaves `control-ROOT`/`control-STAGGER` source-owned; `CombatSkillBridge.cc` (`L266`) maps `STAGGER` to `HARD_CC`; `CombatSkillBridge.cleanse` (`L319-323`) only syncs `STUN`, not `ROOT`/`STAGGER` | Offline listener test for `PaperSkills.immobilized` under `CombatLife` root/stun + core `ROOT`/`STAGGER` logout & cleanse tests (`@combat-fixer`) | Caster reconnect within CC deadline on Paper; real client move + dodge under `control-ROOT` and `heavy_strike` / `purifying_wave` |
| **ADM-01** | `PARTIAL` | `PaperSkills.tick()` (`L229-231`) omits `combat.hud.onLifeReady(l)` on `awaitingWorldLoad` admission | `PlayerConnectionListener.java` (`L117,123,153,190`) aborts `completeJoinAsync` if `PlayerChangedWorldEvent` replaces `Life`; `L144-148` admits `skillLoaded` before `completeAliveJoin` confirms success; `L205` lacks null guard on `blacksmithGui` | Unit test for `awaitingWorldLoad` + world change during `LOADING`/`CUSTODY_PENDING` + `completeAliveJoin == false` | Live client real clicks, target damage, and transition across `LOADING -> TICKET -> READY` in one session |
| **ADM-03** | `PARTIAL` | None found (`PaperCombat.quit` -> `PaperSkills.quit` -> `CastArbiter.clearSession` refunds before `unloadAndSaveAsync`) | None found (`pendingRetrySaves` caches refunded STA synchronously before DB flush) | Listener-level `PaperSkills.quit` / `world` during windup test verifying STA refund + `recent`/`aim` cleanup | Live client quit mid-windup + immediate reconnect confirming zero late hit/buff and exact STA persistence |
| **ADM-04** | `PARTIAL` | None found (`PaperHotbar` generation PDC fence + `PaperSkills.Profile.generation` verified clean) | None found (`PaperWeapons` + `EquipmentManager` + `WeaponPowerBridge` + `AshenCommand` verified clean; `CooldownManager` UUID persistence is intentional per `AO (CD)`) | Listener-level cross-generation `PaperHotbar.authentic`/`sync` + `PaperSkills.input` rejection test | Real client cross-generation reset testing cast rights, custody checks, and `WeaponPowerBridge` |

---

### 2.1 `DMG-05` — Primary Cancel & Vanilla Sweep Suppression (`MATRIX.md:11`, `SCALE_04B_REVIEW.md:77-86`)

- **Static Analysis (`src/main/java/com/ashenrealms/rpg/listeners/CombatDamageListener.java`, `PaperSkills.java`, `PaperCastInput.java`, `SkillHotbar.java`):**
  1. `CombatDamageListener.damage` (`CombatDamageListener.java:57-68`, `EventPriority.HIGH, ignoreCancelled = true`) routes any `ENTITY_ATTACK` or `ENTITY_SWEEP_ATTACK` in a managed world through `PaperSkills.ownsDamage(event)` (`PaperSkills.java:262-270`).
  2. `PaperSkills.ownsDamage` (`L262-270`) checks:
     - `publishingMob.contains(victimId)` (`L263`) -> suppresses re-entrant damage events while `publishMobHit` (`L252-261`) writes mob HP.
     - Matches `(Player damager, Entity target)` in `receipts` for `Bukkit.getCurrentTick()` where `receipt.owner.cancelVanilla(receipt.key)` is `true` (`L266-268`).
     - Otherwise falls back to `input(p, true, true)` (`L269`).
  3. Inside `PaperSkills.input(p, true, true)` (`L278-309`):
     - Slots `0..6` (`index < 7`) in managed worlds ALWAYS return `accepted || marked || left` = **`true`** (`L296, L308`) because `left == true`! This holds even when `basic_vanguard` is on cooldown, not `ready(p)`, staggered, or deferred due to full inventory (`matches == false`).
     - `SkillHotbar.Input.admit` (`SkillHotbar.java:71-75`) deduplicates `(owner, index, left)` within the same tick, so a `PlayerInteractEvent(LEFT_CLICK_AIR/BLOCK)` followed by `EntityDamageByEntityEvent(ENTITY_ATTACK/ENTITY_SWEEP_ATTACK)` (or vice versa) produces at most **one** skill cast per tick and cancels both vanilla events.
     - Slots `7..8` (`index >= 7`, `L282-289`) return `marked` (`false` for non-skill items), intentionally allowing vanilla sword hits/sweeps only in utility slots.
  4. Collaborator check (`review/scale-04b/verify_sweep.py` / `BU`): Static bytecode inspection of Paper 1.21.4 build 232 confirms `LivingEntity.actuallyHurt` (`L11-18`) -> `LivingEntity.hurtServer` -> `IronGolem.hurtServer` -> `Entity.hurtOrSimulate` -> `Player.attack` (`575-582 -> 1580`) skips `ENTITY_SWEEP_ATTACK` (`910-918`) whenever the primary `ENTITY_ATTACK` is cancelled before `actuallyHurt`.
- **Verified Code Defects:** None found in `listeners/` or `skills/`.
- **Offline Unit Test Gap (`Pending Owner Unblock`):**
  - Add a test in `PaperSkillPipelineTest.java` verifying that `CombatDamageListener.damage` cancels `EntityDamageEvent` / `EntityDamageByEntityEvent` with `DamageCause.ENTITY_SWEEP_ATTACK` for both (a) a target with a valid same-tick `Receipt` and (b) an unhit bystander without a `Receipt`, while firing zero duplicate `basic_vanguard` casts.
- **Live Paper / Client QA Runbook:**
  1. Real client holds left-click on slot 1 (`basic_vanguard`) against Iron Golem + adjacent mob: verify no block-break leaks, cooldown gating holds, and zero `ENTITY_SWEEP_ATTACK` damage leaks.
  2. Controlled `EntityDamageByEntityEvent(..., ENTITY_SWEEP_ATTACK)` injection in managed world against slot `0..6`: verify `isCancelled() == true` and 0 extra `HitReport`s.

---

### 2.2 `CC-01` — Evoker `SUMMON_VEX` Interruption & Resolve Grant (`MATRIX.md:13`, `SCALE_04B_REVIEW.md:4-60`)

- **Static Analysis:**
  1. `PaperSkills.spellRelease` (`PaperSkills.java:170-184`) runs at `EventPriority.HIGHEST`:
     - If `SUMMON_VEX` has `scene.summons.waiting(target)` and `scene.summoning(target, false)` (`EVOKER_SUMMON_SPELL` running with `shouldStayActive() == false`) and `scene.summons.release(target, tick, event::isCancelled)` returns `true`, cancels the spell (`event.setCancelled(true)`).
     - Otherwise, if not already cancelled and `stunnedAtRelease(scene.registry, target, world.getUID())` (`L191-195`), cancels any mob spell.
  2. `PaperSkills.finishSummons` (`L186-189`) runs on `ServerTickEndEvent`: retires expired/non-warming claims and invokes `r.reward.run()` iff `r.tick == tick && r.cancelled.getAsBoolean()`.
  3. `CombatSkillBridge.resolve` (`CombatSkillBridge.java:235-256`): because Paper never sets `NonPlayerCombatRegistry.casting(mob, true)` (`SCALE_04B_REVIEW.md:73`), `MobCombatSink.apply` (`MobCombatSink.java:19`) returns `interrupted = false`, so `resolve` calls `scene.watchBash(mob, onInterrupt)` whenever `mob.kind() == MOB && i.interruptCast() && !r.castInterrupted() && r.landed() && r.appliedHp() > 0 && registry.alive(mob) && behavior == SHIELD_BASH`.
- **Verified Code Defects:**
  1. **Owned (`SummonWindow.java:13,16-35`, `PaperSkillScene.java:44-46`) + Unowned Collaborator (`CombatSkillBridge.java:14,246`):** Dead/offline first-caster blocks second active caster from claiming Resolve (full root cause and patch spec in **Part 1**).
  2. **Unowned Collaborator (`PassiveEngine.java:20,63-69,81-84` — owned by `@combat-fixer`):** `shield_bash` has `aoe-targets: 2` (`skills.yml:156`). Hitting an Evoker plus a second mob in one `shield_bash` cast overwrites `Context.nativeBash = report` on the second hit, causing `nativeInterrupt(evokerReport)` to reject `context.nativeBash != report` and drop Resolve.
- **Offline Unit Test Gaps (`Pending Owner Unblock`):**
  - `SummonWindowTest`: 5 new tests specified in §1.3.
  - `NativeBashTest` (`@combat-fixer` scope): (a) Evoker + second mob in one `shield_bash` cast, (b) two Evokers in one cast.
- **Live Paper / Client QA Runbook:**
  1. Single Vanguard player casts real `shield_bash` on an AI Evoker during `SUMMON_VEX` warmup (after `STUN` DR has shrunk stun < warmup, or 1st bash if warmup remaining > stun? Note: on 1st bash `stun-sec: 1.2` = 24 ticks > 18-tick warmup so `stunnedAtRelease` OR `SummonWindow` cancels `SUMMON_VEX` — verify `SummonWindow` awards +1 Resolve stack (`+0.04` Poise DR) to player!).
  2. Two Vanguard players A & B bash the same warming-up Evoker; A dies/quits before spell release; verify B claims Resolve and 0 Vexes spawn.

---

### 2.3 `CC-03` — Multi-Source Stun DR, Immunity & Mob Control (`MATRIX.md:15,48-60`, `SCALE_04B_REVIEW.md:4-60`)

- **Static Analysis:**
  1. `MobCombatSink.control` (`MobCombatSink.java:35-46`) + `CcDrTracker.apply` (`CcDrTracker.java:59-79`) enforce 12s DR window (`1.0x -> 0.5x -> 0.25x -> 0s + 3s immunity`) across all attackers (`p.cc` lives on the target mob pool). `CombatClock.Deadline.isActiveAt` (`CombatClock.java:34-36`) uses `Long.compareUnsigned(now - startedAt, durationNanos) < 0` (exact to 1 ns).
  2. `PaperSkills.moveMob` (`PaperSkills.java:208-210`) cancels `EntityMoveEvent` (`e.hasChangedPosition()`) when `scene.trackedMob(id) != null && immobilized(id)`.
  3. **Verified AI/Event Coverage Scope (`MATRIX.md:58`):** `PaperSkills` cancels ONLY `EntityMoveEvent` (`L208-210`) and `EntitySpellCastEvent` (`L171-184`) on stunned mobs. Mob melee (`EntityDamageByEntityEvent` where mob is damager), mob ranged (`EntityShootBowEvent` / `ProjectileLaunchEvent` — `CombatDamageListener.launch` checks `sourceEntity instanceof Player`), and target acquisition (`EntityTargetLivingEntityEvent` — `PaperSkills.target` `L218-220` only checks `concealed(...)`) are **not** suppressed by mob stun. (Note as design boundary unless Project Owner requests full AI pause.)
- **Verified Code Defects:** Same as `CC-01` (`SummonWindow` multi-caster fallback + `CombatSkillBridge.Scene.watchBash` + `PassiveEngine.nativeBash` AoE overwrite). No listener defect found in `MobSpellReleaseTest` / `stunnedAtRelease` / `moveMob` timing logic.
- **Offline Unit Test Gaps:** Covered by `TwoSourceBoundaryABTest`, `SharedBashUTest`, `MobSpellReleaseTest`, plus `SummonWindowTest` (§1.3).
- **Live Paper / Client QA Runbook:**
  1. Hit AI mob right at exact 3.0s `CC-Immunity` expiry edge on Paper (previous test `BN` missed exact boundary by `+49.04 ms` before / `-2.14 ms` after).
  2. Real player `shield_bash` interrupting Evoker `SUMMON_VEX` after short (300 ms) stun expires before spell release.

---

### 2.4 `CC-04` — CC Persistence & Cleanse Synchronization Across Caster Logout/Reconnect (`MATRIX.md:16`, `SCALE_04B_REVIEW.md:88-96,151-180`)

- **Static Analysis & Verified Code Defects:**
  1. **Owned Listener Defect — `PaperSkills.immobilized(UUID id)` (`PaperSkills.java:197-204`):**
     ```java
     private boolean immobilized(UUID id) {
         var effects=bridge.casts().executor().effects();
         if(effects.strongest(id,"control-ROOT")>0 || effects.strongest(id,"control-STUN")>0 || effects.strongest(id,"control-STAGGER")>0)return true;
         var l=sessions.current.get(id);
         if(l!=null)return combat.life.staggered(l.session());
         var t=scene.trackedMob(id);
         return t!=null && scene.registry.snapshot(t).map(s->s.staggered() || s.rooted() || s.stunned()).orElse(false);
     }
     ```
     - For a player (`l != null`), `immobilized(id)` only checks `effects` marks and `combat.life.staggered(l.session())` — it **ignores** `CombatLife` stun and root deadlines (`combat.life.peekStatus(l.session(), now).stunRemainingNanos() > 0 || rootRemainingNanos() > 0`)!
     - **Impact:** Any player `ROOT` or `HARD_CC` active in `CombatLife` whose `ActiveEffectRegistry` mark was removed (e.g., caster logout for `control-ROOT` / `control-STAGGER`, or core `CombatLife.applyControl` independent root/stun) keeps `CombatLife.dodge` locked and HUD CC timers > 0 while **`PlayerMoveEvent` allows free movement**!
  2. **Unowned Collaborator Defect A — `ActiveEffectRegistry.putBuff` (`ActiveEffectRegistry.java:40-43`) & `remainingStun` (`L51-58`):**
     - `entry.recipientOwned = true` is set **only** when `"control-STUN".equals(key.name()) && entry.recipientLife != null`.
     - When `frost_nova` / `hunter_trap` applies `control-ROOT` or `counter_stance` applies `control-STAGGER` to a player target and the caster quits (`clearSession`), `ActiveEffectRegistry.clearSession` (`L153-156`) deletes `control-ROOT` / `control-STAGGER`, while `CcDrTracker.state.root` / `state.stun` and `CombatLife.state.immobilized` stay active until expiry. (Note: if `recipientOwned` is enabled for `control-ROOT`/`control-STAGGER`, `ActiveEffectRegistry.remainingStun` at `L51-58` must also filter by `"control-STUN".equals(key.name())` so root/stagger durations do not leak into `CcDrTracker.state.skillStun`.)
  3. **Unowned Collaborator Defect B — `CombatSkillBridge.cleanse` (`CombatSkillBridge.java:316-325`), `CombatLife.java:179-194`, `CcDrTracker.java:37-56`:**
     - `CombatSkillBridge.cleanse` (`L319-323`) only calls `life.syncSkillStun(...)` if `removed.contains("control-STUN")`.
     - If `purifying_wave` cleanses `"control-ROOT"`, `ActiveEffectRegistry` deletes `"control-ROOT"`, **but `CcDrTracker.state.root` and `CombatLife.state.immobilized` are never cleared/recomputed**, leaving victim unable to dodge and HUD showing root remaining after cleanse!
  4. **Unowned Collaborator Defect C — `CombatSkillBridge.cc(Effect)` (`CombatSkillBridge.java:264-267`):**
     - `cc(Effect)` maps `Effect.STAGGER` (used by `counter_stance` at `SkillExecutor.java:286`) via `default -> CcInput.Kind.HARD_CC`, writing `CcDrTracker.state.stun` and consuming a Hard-CC DR tier instead of stagger, and never clears it on `purifying_wave` cleanse of `"control-STAGGER"`.
  5. **Reconnect Lifecycle Check (`Static Analysis`):**
     - Victim quits and reconnects within stun window: `PlayerConnectionListener.onPlayerQuit` (`L371`) -> `PaperCombat.quit` -> `PaperSkills.quit` -> `retire` -> `bridge.clearSession` + `life.quit` (`clearEffects`) clears both `ActiveEffectRegistry` marks and `CombatLife`/`CcDrTracker` state. New login gets a fresh `SessionKey` & `Life`.
     - Caster quits and reconnects within victim's stun window: `ActiveEffectRegistry.targetCurrent` (`L149`) checks `world.liveTarget(key.target(), key.source().world())` (using immutable captured `source.world()`) and `world.current(entry.recipientLife)` (victim's `Life`), so caster reconnect in any world does not disrupt or revive on the wrong player.

- **Proposed Minimal Patch Spec for `PaperSkills.java` (`Pending Owner Unblock` — MUST pair with collaborator `syncSkillRoot` / `recipientOwned` fix in `ActiveEffectRegistry` + `CombatSkillBridge` + `CombatLife` + `CcDrTracker`):**
  > **Warning:** Applying `PaperSkills.immobilized` below *alone* before `CombatSkillBridge.cleanse` clears `CcDrTracker.state.root` on `control-ROOT` cleanse would prevent `purifying_wave` from unblocking movement after cleansing a skill root. Ship both sides together.

```diff
--- a/src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java
+++ b/src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java
@@ -198,7 +198,10 @@ public final class PaperSkills implements Listener,AutoCloseable {
         var effects=bridge.casts().executor().effects();
         if(effects.strongest(id,"control-ROOT")>0 || effects.strongest(id,"control-STUN")>0 || effects.strongest(id,"control-STAGGER")>0)return true;
         var l=sessions.current.get(id);
-        if(l!=null)return combat.life.staggered(l.session());
+        if(l!=null) {
+            var status=combat.life.peekStatus(l.session(),combat.life.clock.monotonicNanos());
+            return status.staggerRemainingNanos()>0 || status.stunRemainingNanos()>0 || status.rootRemainingNanos()>0;
+        }
         var t=scene.trackedMob(id);
         return t!=null && scene.registry.snapshot(t).map(s->s.staggered() || s.rooted() || s.stunned()).orElse(false);
     }
```

- **Offline Unit Test Gap:** Add deterministic test verifying `PaperSkills.immobilized` contract when `CombatLife.applyControl` / `syncSkillStun` holds active stun or root vs after `clearEffects` / `cleanse`.
- **Live Paper / Client QA Runbook:**
  1. Caster A stuns B with `shield_bash`, A quits and reconnects before 1.2s expiry: verify B's movement (`PlayerMoveEvent`), dodge lock, and HUD remain active until exact expiry, while A has 0 self-stun.
  2. B quits and reconnects within 1.2s expiry: verify B has 0 stun, 0 movement lock, 0 HUD timer on reconnect.
  3. Repeat with `frost_nova` (`control-ROOT`), `heavy_strike`, and `purifying_wave` cleanse + real client WASD movement.

---

### 2.5 `ADM-01` — Admission Gate Across `LOADING` -> `TICKET` (`CUSTODY_PENDING`) -> `READY` (`MATRIX.md:39`)

- **Static Analysis & Verified Code Defects:**
  1. **Pre-admission Gating (`PaperSkills.java`, `DodgeListener.java`, `CombatDamageListener.java`, `PlayerConnectionListener.java`):**
     - `onPlayerJoin` (`PlayerConnectionListener.java:113-117`) calls `resourceManager.openingSession(uuid, joinEpoch)`, `combat.joined(key)`, and `combat.skillJoin(player, key)` (`admitted` does NOT include `uuid`).
     - During `LOADING` and `CUSTODY_PENDING`: `PaperSkills.ready(p)` is `false`, `PaperSkills.refresh` (`L130`) skips hotbar sync, `PaperSkills.input` (`L290-296`) rejects casts while returning `marked || left` to cancel left-clicks/marked-item clicks, `DodgeListener.eligible` (`L61`) is `false`, and `CombatDamageListener` (`L54, L60`) cancels projectiles/melee via `hits.outgoingPending(uuid)` (`ResourceManager.isCustodyPending`).
  2. **Owned Listener Defect — `PaperSkills.tick()` (`PaperSkills.java:229-231`):**
     ```java
     if(p!=null && awaitingWorldLoad.contains(l.id()) && combat.plugin.getResourceManager().hasActiveEntry(l.id())) {
         awaitingWorldLoad.remove(l.id());loaded(l.session(),l);
     }
     ```
     - Unlike `PlayerConnectionListener.java:147`, `PaperSkills.java:374`, and `PaperSkills.java:385`, `tick()` calls `loaded(l.session(), l)` **without calling `combat.hud.onLifeReady(l)`**!
     - If a player hits `awaitingWorldLoad` (e.g., joined while `p.isDead()` outside custody or transitioned world before admission), `admitted` is populated and hotbar syncs, **yet `PaperHudBridge` (`ActionBarPublisher.admit` and `VanillaHealthBridge.setBridgeReady`) is never notified** (and was retired if `onWorldTransition` fired!).
  3. **Unowned Listener Collaborator Defect A — `PlayerConnectionListener.java:117, 123, 153, 190` vs `PaperSkills.java:368-376` (`PlayerChangedWorldEvent` during `LOADING`/`CUSTODY_PENDING`):**
     - `onPlayerJoin` captures `Life skillLife = combat.skillJoin(player, key)` (`L117`), and async continuations abort if `!combat.skillLifeCurrent(skillLife)` (`L123, L153, L190`).
     - `PaperSkills.world(PlayerChangedWorldEvent)` (`L371`) calls `join(p, key)` which retires `prior` (`skillLife`) when world changes even though `SessionKey` (`epoch`) is unchanged!
     - Result: if a plugin/portal moves the player across worlds while `completeJoinAsync` or `CUSTODY_PENDING` is running, `completeJoinAsync` silently aborts at `L123` — skipping `admit`, `openRaceSelection`, `weapons.joined`, and `finishOpening` (leaking `resourceManager.loading` until disconnect if `CUSTODY_PENDING`).
  4. **Unowned Listener Collaborator Defect B — `PlayerConnectionListener.java:144-148`:**
     - `combat.skillLoaded(key, skillLife)` runs at `L144` **before** checking `combat.completeAliveJoin(online, key)` at `L145`. If `completeAliveJoin` returns `false` (e.g., sanctuary teleport fails for 0-HP reconnect at `PaperCombat.java:256`), `admitted` still contains `uuid` (`ready(p) == true`) while `HP <= 0` and `notifyHudReady` is skipped.
  5. **Minor Null-Guard Asymmetry — `PlayerConnectionListener.java:205` vs `L174`:**
     - `L174` checks `plugin.getBlacksmithGui() != null` while `L205` calls `plugin.getBlacksmithGui().reconcilePendingDeliveriesForPlayer(online)` unconditionally.

- **Proposed Minimal Patch Spec for `PaperSkills.java` (`Pending Owner Unblock`):**

```diff
--- a/src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java
+++ b/src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java
@@ -228,6 +228,10 @@ public final class PaperSkills implements Listener,AutoCloseable {
             Player p=online(l);
             if(p!=null && awaitingWorldLoad.contains(l.id()) && combat.plugin.getResourceManager().hasActiveEntry(l.id())) {
                 awaitingWorldLoad.remove(l.id());loaded(l.session(),l);
+                if(combat.hud!=null && ready(p) && combat.life.alive(l.session())) {
+                    var data=combat.data(p);
+                    if(data!=null && data.hasRace()) combat.hud.onLifeReady(l);
+                }
             }
             if(p!=null)refresh(p);
         }
```

- **Unowned Collaborator Patch Note (`PlayerConnectionListener.java`, report to `@coordinator`):**
  - Guard `completeJoinAsync` / `CUSTODY_PENDING` by `SessionKey` (`isCurrentSession` + `combat.life.current(key)`) rather than the world-scoped `skillLife` reference (fetching current `Life` inside `admit`), and invoke `combat.skillLoaded` only after `completeAliveJoin` succeeds for `data != null && data.hasRace()`. Null-guard `plugin.getBlacksmithGui()` at `L205`.
- **Offline Unit Test Gap:** Add test verifying `awaitingWorldLoad` admission invokes `hud.onLifeReady`, and a `PlayerConnectionListener` test verifying `world` transition during `LOADING` does not strand `openingSession` / `admit`.
- **Live Paper / Client QA Runbook:** Single real client join sequence measuring real mouse clicks across `LOADING` -> `CUSTODY_PENDING` (weapon pickup/custody) -> `READY` (attacking Golem and verifying actual HP damage only after `READY`).

---

### 2.6 `ADM-03` — Quit During Windup, STA Refund & Epoch Fence (`MATRIX.md:41`, `SCALE_04B_REVIEW.md:88-96`)

- **Static Analysis:**
  1. Windup reservation: `CastArbiter.start` (`CastArbiter.java:84`) -> `CombatSkillBridge.reserve` (`CombatSkillBridge.java:183-188`) consumes full quote from `ResourceManager` and holds `(owner, entry, pool, quote)`.
  2. Quit sequence: `PlayerConnectionListener.onPlayerQuit` (`PlayerConnectionListener.java:365-384`):
     - `L371`: `plugin.getCombat().quit(key)` -> `PaperCombat.quit` (`PaperCombat.java:178`) -> `PaperSkills.quit` (`L389-391`) -> `retire(l)` (`L392-398`):
       - `bridge.clearSession(l)` -> `CastArbiter.clearSession(l)` (`CastArbiter.java:156-163`) sets `token.invalid = true`, settles `charge = 0`, and `CombatSkillBridge.settle` (`L189-193`) checks `resources.getResources(owner.id()).orElse(null) == h.entry` (still present because `unloadAndSaveAsync` is on `L376`!) and restores 100% of `quote`!
       - `recent`, `receipts`, `aim`, `flightDistances`, `admitted`, `issuances`, `items.clean(p, 0)` are all cleaned synchronously.
     - `L373`: `characterManager.unloadPlayer(uuid, epoch)` ends session in `SessionRegistry`.
     - `L376`: `resourceManager.unloadAndSaveAsync(uuid)` atomically removes `ManagedEntry` and synchronously writes the refunded snapshot into `pendingRetrySaves` (`ResourceManager.java:652, 667`) before submitting the async SQLite write.
  3. Rapid reconnect before async flush completes: `ResourceManager.loadOrInitializeAsync` (`L304`) and `readCustody` (`L198`) read `pendingRetrySaves` before querying SQLite, so the refunded STA is preserved across instant reconnect without stale-epoch callback leaks.
  4. World change mid-windup: `PaperSkills.world` (`L371`) -> `join` -> `retire(prior)` -> `bridge.clearSession(prior)` refunds 100% windup STA cleanly.
- **Verified Code Defects:** None found in `listeners/` or core collaborators for `ADM-03`.
- **Offline Unit Test Gap (`Pending Owner Unblock`):**
  - Add a listener-level test in `PaperSkillLifecycleTest.java` verifying `PaperSkills.retire` (quit / world-change mid-windup) invalidates the windup token, refunds 100% STA, clears `recent` / `PaperSkillScene.aim`, and prevents late `commit` / `advance` from emitting `HitReport`s.
- **Live Paper / Client QA Runbook:** Real client starts `heavy_strike` (0.55s windup, 26 STA), disconnects mid-windup (`~250-450 ms`), immediately reconnects, and confirms full STA + zero late hit/debuff/cooldown across epochs in SQLite and live HUD.

---

### 2.7 `ADM-04` — Cross-Generation Isolation (`MATRIX.md:42`, `SharedRegistryAOTest.java`)

- **Static Analysis:**
  1. **Hotbar / Skill Icons (`PaperHotbar.java:101-104, 159-163, 183-188` & `PaperSkills.java:21, 121-128, 300`):**
     - `PaperHotbar` stores `ashenrpg:character_generation` (`lifeKey`) on every stamped skill icon/weapon projection (`L162`) and rejects any icon where `life <= 0 || b.generation() != life || !Objects.equals(typed(data, lifeKey, LONG), life)` (`L102-103`).
     - `PaperSkills.Profile` (`L21`) includes `long generation`, so a new generation forces `PaperHotbar.sync` to overwrite or wipe stale icons (`generated(stack)` returns `true`, `matches(...)` returns `false`).
  2. **Physical Weapons & Custody (`PaperWeapons.java:85-107, 263, 273, 529, 555, 612` & `EquipmentManager.java:75-125` & `WeaponPowerBridge.java:71-101`):**
     - `EquipmentManager.getLoadout` (`L78`) rejects any loaded item whose `item.generation() != current(ownerUuid)`.
     - `PaperWeapons.usable` (`L88`) and `retained` (`L99-102` -> `DeathWindow.sameCustody`) verify `proof.life() == row.generation()` and `proof.epoch() == epoch(id)`.
     - `PaperWeapons.command` (`L263, L273`) blocks equipping any physical stack with `foreign(p, life)` or `proof.life() != life`.
     - `WeaponPowerBridge.resolve` (`L71`) reads `equipmentManager.forAttack(actor.life().id(), actor.life().session().sessionEpoch())`, returning `UNEQUIPPED` (or `INVALID` on ownership/class mismatch) rather than carrying over prior-generation weapon power.
  3. **Cooldown Persistence Boundary (`AO (CD)` / `SharedRegistryAOTest.java`):**
     - `CooldownManager` (`L23`) and `CastCooldowns` (`L13`) key cooldowns by `UUID` (not `generation`), matching the verified specification tested by `SharedRegistryAOTest.newRowSameUuidWithinCooldown`.
- **Verified Code Defects:** None found in `listeners/` or collaborators (`PaperHotbar`, `PaperSkills`, `PaperWeapons`, `EquipmentManager`, `WeaponPowerBridge`).
- **Offline Unit Test Gap (`Pending Owner Unblock`):**
  - Add deterministic unit test in `PaperEquipmentAdapterTest` or `SkillHotbarAdapterTest` exercising `PaperHotbar.matches` / `PaperHotbar.sync` with `generation` callback bound (`gen 1` stamped icon vs `gen 2` binding -> rejected & replaced) and `WeaponPowerBridge.resolve` when `EquipmentManager.bindGeneration` advances from `1` to `2`.
- **Live Paper / Client QA Runbook:** Real player in generation 1 with equipped RPG weapon undergoes full `/ashen admin reset <player>` -> `confirm` -> rejoins as generation 2 -> selects Race/Class -> tests cast rights across all 7 slots, custody/equip denial on any legacy item stack, and live `WeaponPowerBridge` damage output.

---

## Part 3 — Escalation Summary for `@coordinator` / `@combat-fixer` (Unowned Files)

1. **`CombatSkillBridge.java:14, 244-255`** *(Task 1 / `CC-01` / `CC-03`)*: Extend `CombatSkillBridge.Scene` with `default void watchBash(NonPlayerTarget target, BooleanSupplier active, Runnable onInterrupt)` and pass the owner-session `active` check in `resolve` so `PaperSkillScene.watchBash` can enforce dead/offline fallback in `SummonWindow`.
2. **`ActiveEffectRegistry.java:40, 51-58`, `CombatSkillBridge.java:264-267, 319-323`, `CombatLife.java:179-194`, `CcDrTracker.java:37-56`** *(`CC-04`)*: Align `control-ROOT` and `control-STAGGER` recipient-ownership on caster logout (filtering `remainingStun` by `"control-STUN"`), `STAGGER` CC-kind mapping, and `purifying_wave` root/stagger cleanse synchronization alongside `PaperSkills.immobilized`.
3. **`PlayerConnectionListener.java:123, 144-148, 153, 190, 205`** *(`ADM-01`)*: Guard join completion by `SessionKey` / `combat.life.current(key)` rather than world-scoped `skillLife`, admit `skillLoaded` only after `completeAliveJoin` succeeds when `data.hasRace()`, and null-guard `plugin.getBlacksmithGui()` on `L205`.
4. **`PassiveEngine.java:20, 63-69, 81-84`** *(`CC-01` / `CC-03` — already assigned to `@combat-fixer`)*: Replace single `HitReport nativeBash` with per-cast collection to prevent `aoe-targets: 2` overwrite.
