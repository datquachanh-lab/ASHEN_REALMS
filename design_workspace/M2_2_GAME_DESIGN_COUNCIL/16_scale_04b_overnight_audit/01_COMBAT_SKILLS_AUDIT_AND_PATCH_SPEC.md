# SCALE-04B Combat & Skills Audit and Patch Specification

- **Base Commit:** `370eca10` (`Link Shield Bash to Evoker summon interruption and defer Resolve until final cancellation`)
- **Workspace Mode:** Design-Only / Read-Only Source Audit (per `.agents/rules/game-design-council.md`, `trigger: always_on`)
- **Date:** `2026-12-15`
- **Author:** `@combat-fixer`
- **Scope (Read-Only Audited Files):**
  - Core skills: `src/main/java/com/ashenrealms/rpg/skills/PassiveEngine.java`, `CombatSkillBridge.java`, `ActiveEffectRegistry.java`, `SupportKits.java` (plus read-only collaborators `SkillExecutor.java`, `SkillPorts.java`, `SoloTargetResolver.java`, `src/main/resources/config/skills.yml`)
  - Combat & listeners: `src/main/java/com/ashenrealms/rpg/combat/CombatLife.java`, `CcDrTracker.java` (plus read-only collaborators `PaperSkills.java`, `ActionBarFormatter.java`, `TargetKind.java`)
  - Unit tests: `src/test/java/com/ashenrealms/rpg/skills/NativeBashTest.java`, `StunOwnerTest.java` (plus read-only collaborators `StunBoundaryTest.java`, `PaperBridgeHarness.java`, `BridgeFixture.java`, `KitFixture.java`, `ClassPassivesTest.java`, `HudDomainViewTest.java`)

---

## 1. Epistemic Classification & Baseline

### 1.1 Measured
- **Baseline Maven Suite (`370eca10`, reported by `@verifier` in board message `#7`):**
  - Command: `mvn -o -B test` on clean `codex/scale-04b-review` (`370eca10`)
  - Result: **`Tests run: 1070, Failures: 0, Errors: 0, Skipped: 0`**
- **No Patch Execution Performed:** Under `.agents/rules/game-design-council.md` Rules 1, 2, 5, 10, and 11, **zero `.java` files were edited and `mvn` was NOT executed after `370eca10`**. All patch diffs and new JUnit test specifications below are **Static Analysis** artifacts and remain uncompiled/unexecuted until Project Owner unblock.

### 1.2 Static Analysis
All root causes, line references, control-flow traces, proposed minimal Java patch diffs, and JUnit test specs in Sections 2–5 are verified directly against commit `370eca10`.

### 1.3 Pending Owner Unblock
See Section 6 for:
1. Rule unblock needed to apply the `skills/*` patches and run `mvn -o -B test`.
2. Design confirmation / cross-module scope items (`combat/CcDrTracker.java`, `combat/CombatLife.java`, `listeners/PaperSkills.java`) discovered during Item 4 (`control-ROOT` / `control-STAGGER`).

---

## 2. Item 1 — `PassiveEngine.Context.nativeBash` AoE (`aoe-targets: 2`) Overwrite Bug

### 2.1 Line-Verified Static Audit
- **`src/main/resources/config/skills.yml` (`L140-L173`):** `shield_bash` configures `aoe-targets: 2` (`L156`), `range: 4.5` (`L157`), `radius: 2.5` (`L158`), `angle-deg: 90` (`L159`), and `parameters.stun-sec: 1.2` (`L172`).
- **`SkillExecutor.java` (`L164-L175`, `L230-L237`):** `primary(c, DIRECT_AOE, 0)` calls `area(...)`, which loops over up to `aoeTargets = 2` distinct targets (`t1`, `t2`) in `contacts(...)` and calls `hit(...)` -> `deliver(...)` sequentially for each target. Each impact produces a distinct `HitReport.ImpactId(c.id(), DIRECT_AOE, 0, t.id())`.
- **`CombatSkillBridge.java` (`L235-L256`):** In `resolve(Impact i)` for `NonPlayerTarget mob`:
  - `L240`: `writer.mob(r)` notifies `hits.observe(casts.executor()::onHit)` -> `PassiveEngine.onHit(r)` **before** `watchBash` is registered.
  - `L241-L255`: When `mob.kind() == TargetKind.MOB && i.interruptCast() && !r.castInterrupted() && r.landed() && r.appliedHp() > 0 && registry.alive(mob) && i.cast().skill().behavior() == SkillBehaviorId.SHIELD_BASH` and the caster's `ResourceManager` entry exists, `scene.watchBash(mob, ...)` captures `r` in a single-use `Runnable` (`consumed` guard) that calls `casts.executor().nativeInterrupt(r)`.
- **`PassiveEngine.java` (`L17-L23`, `L43-L51`, `L62-L69`, `L71-L84`):**
  - `L20`: `Context` stores a single scalar field `HitReport nativeBash;`.
  - `L75`: `onHit(HitReport report)` deduplicates replays via `!context.seen.add(report.impactId()) || !report.landed()`.
  - `L81-L84`:
    ```java
    case SHIELD_BASH -> {
        if (report.castInterrupted()) stack(c,"resolve");
        else if (report.appliedHp()>0) context.nativeBash=report;
    }
    ```
  - `L63-L69`:
    ```java
    void nativeInterrupt(HitReport report) {
        Context context=casts.get(report.castId());
        if (context==null || context.nativeBash!=report) return;
        context.nativeBash=null;
        if (world.current(context.cast.life()) && context.lifetime.isActiveAt(clock.monotonicNanos()))
            stack(context.cast,"resolve");
    }
    ```

### 2.2 Root Cause
Because `shield_bash` has `aoe-targets: 2`, a single cast can land on two mobs sequentially (`r1` then `r2`, both with `castInterrupted() == false` and `appliedHp() > 0`):
1. **Evoker + second non-Evoker (or non-casting) mob:** `onHit(r1)` records `context.nativeBash = r1`; `onHit(r2)` immediately **overwrites** `context.nativeBash = r2`. When Evoker 1's `SUMMON_VEX` is later cancelled via `watchBash`, `nativeInterrupt(r1)` checks `context.nativeBash != r1` (false because `nativeBash == r2`) and silently returns. **The earned Resolve stack is lost.**
2. **Two Evokers warming up `SUMMON_VEX` in one cast:** `r1` is overwritten by `r2`. Evoker 1's cancellation callback is dropped, and only Evoker 2 (the last hit) can grant Resolve.

### 2.3 Resolve Stacking Rules Check & Design Justification
Checked across `PassiveEngine.java` (`L43-L51`, `L78-L84`), `ClassPassivesTest.java` (`L12-L23`), and `SCALE_04B_REVIEW.md` (`L11`, `L18`):
- **Rule 1 (Per-target/per-hit Resolve stacking up to cap 3):**
  - `stack(c, "resolve")` (`PassiveEngine.java:44-46`) writes `Math.min(3, stacks(c, name) + 1)` under key `Key(c.life(), c.life().id(), Kind.TEMP_BUFF, "resolve")` (`8s` duration, `+0.04` poise DR and `+4%` Heavy Strike damage per stack, max `3` stacks = `0.12`).
  - `BASIC_VANGUARD` (`aoe-targets: 3`, `PassiveEngine.java:80`) calls `stack(c, "resolve")` **once per landed `HitReport`** (each target has a distinct `ImpactId` in `context.seen`).
  - `SHIELD_BASH` (`aoe-targets: 2`, `PassiveEngine.java:82`) with Core-side `report.castInterrupted() == true` also calls `stack(c, "resolve")` **once per interrupted target `HitReport`**.
- **Rule 2 (Exact-report identity & single-use consumption):**
  - `PassiveEngine.java:62` requires consuming only the exact accepted `HitReport` reference (`context.nativeBash != report` in `370eca10`), never replaying an impact or permitting a synthetic/equal copy to claim Resolve.
  - Using `Collections.newSetFromMap(new IdentityHashMap<>())` preserves **reference identity (`==`)** semantics per `HitReport` while supporting multiple targets in the same AoE cast.
  - Calling `context.nativeBash.remove(report)` **before** checking `world.current(...) && context.lifetime.isActiveAt(...)` preserves the `NativeBashTest.noRewardOnLateReturn` invariant: a callback fired while the caster is offline/retired is permanently consumed and cannot award Resolve if the caster later returns.
  - Consistent with `BASIC_VANGUARD` and Core `report.castInterrupted()`, interrupting **two distinct Evokers** in one `shield_bash` cast awards **2 Resolve stacks (`+0.08` poise DR, clamped at `3`)**—one per interrupted target `HitReport`—while duplicate callbacks for the same Evoker remain blocked (`remove` returns `false` on the second call).
  - Any un-triggered `HitReport` for a non-Evoker second mob stays harmlessly in `context.nativeBash` until `Context.lifetime` expires (`max(30, durationSec + 2)` seconds) and `prune()` / `clear(life)` reclaims the `Context` (`PassiveEngine.java:41, 140-150`).

### 2.4 Proposed Minimal Java Patch (`PassiveEngine.java`)
```diff
--- a/src/main/java/com/ashenrealms/rpg/skills/PassiveEngine.java
+++ b/src/main/java/com/ashenrealms/rpg/skills/PassiveEngine.java
@@ -17,7 +17,11 @@ public final class PassiveEngine implements SkillEventObserver {
     private static final class Context {
         final Cast cast;
         final CombatClock.Deadline lifetime;
-        HitReport nativeBash;
+        // Track candidate reports by object identity so AoE Shield Bash (aoe-targets: 2)
+        // does not overwrite an earlier Evoker hit before delayed SUMMON_VEX cancellation,
+        // while preserving per-target Resolve stacking (cap 3) and one-shot consumption.
+        final Set<HitReport> nativeBash = Collections.newSetFromMap(new IdentityHashMap<>());
         final Set<HitReport.ImpactId> seen = new HashSet<>();
         Context(Cast cast, CombatClock.Deadline lifetime) { this.cast = cast; this.lifetime = lifetime; }
     }
@@ -62,8 +66,7 @@ public final class PassiveEngine implements SkillEventObserver {
     // Consume only the exact accepted report. Never replay an impact to award Resolve.
     void nativeInterrupt(HitReport report) {
         Context context=casts.get(report.castId());
-        if (context==null || context.nativeBash!=report) return;
-        context.nativeBash=null;
+        if (context==null || !context.nativeBash.remove(report)) return;
         if (world.current(context.cast.life()) && context.lifetime.isActiveAt(clock.monotonicNanos()))
             stack(context.cast,"resolve");
     }
@@ -80,7 +83,7 @@ public final class PassiveEngine implements SkillEventObserver {
                 case BASIC_VANGUARD -> stack(c,"resolve");
                 case SHIELD_BASH -> {
                     if (report.castInterrupted()) stack(c,"resolve");
-                    else if (report.appliedHp()>0) context.nativeBash=report;
+                    else if (report.appliedHp()>0) context.nativeBash.add(report);
                 }
                 case BASIC_WARDEN -> {
                     if (cooldowns.proc(report.sourceId(),"radiant",1.5)) ledger.restore(report.sourceId(),SkillDefinition.Resource.MP,3);
```

### 2.5 JUnit Test Specification (`NativeBashTest.java`)
Note on existing `NativeBashTest.java` (`L8-L12`): currently stores a single `private Runnable confirm;` field, which itself overwrites on multi-target `shield_bash` casts. Update the test harness to record `Map<UUID, Runnable> confirms = new LinkedHashMap<>()` alongside `confirm` so both existing single-target tests and new multi-target AoE tests inspect each mob's callback independently.

```java
// In src/test/java/com/ashenrealms/rpg/skills/NativeBashTest.java
private final java.util.Map<java.util.UUID, Runnable> confirms = new java.util.LinkedHashMap<>();

@Override public void watchBash(CombatTarget.NonPlayerTarget mob, Runnable onInterrupt) {
    assertEquals(events.getLast().targetId(), mob.id());
    confirm = onInterrupt;
    confirms.put(mob.id(), onInterrupt);
}

@Test void evokerPlusSecondMobInOneCastKeepsResolveWhenEvokerCancels() {
    var evoker = spawn(java.util.UUID.randomUUID(), 1, TargetKind.MOB, 900, 120);
    var golem = spawn(java.util.UUID.randomUUID(), 1, TargetKind.MOB, 900, 120);
    aim(evoker, golem);
    cast(caster, "shield_bash");
    assertEquals(2, events.size());
    assertEquals(2, confirms.size());
    assertEquals(0, reduction());
    confirms.get(evoker.id()).run();
    confirms.get(evoker.id()).run();
    assertEquals(.04, reduction(), 1e-9);
    assertEquals(2, events.size());
}

@Test void twoEvokersInOneCastAwardPerInterruptedTargetUpToCap() {
    var first = spawn(java.util.UUID.randomUUID(), 1, TargetKind.MOB, 900, 120);
    var second = spawn(java.util.UUID.randomUUID(), 1, TargetKind.MOB, 900, 120);
    aim(first, second);
    cast(caster, "shield_bash");
    assertEquals(2, confirms.size());
    confirms.get(first.id()).run();
    assertEquals(.04, reduction(), 1e-9);
    confirms.get(second.id()).run();
    assertEquals(.08, reduction(), 1e-9);
    // Replays after consumption add nothing.
    confirms.get(first.id()).run();
    confirms.get(second.id()).run();
    assertEquals(.08, reduction(), 1e-9);
    // Cap at 3 stacks (0.12) across subsequent casts.
    ticks(7);
    var third = spawn(java.util.UUID.randomUUID(), 1, TargetKind.MOB, 900, 120);
    var fourth = spawn(java.util.UUID.randomUUID(), 1, TargetKind.MOB, 900, 120);
    aim(third, fourth);
    cast(caster, "shield_bash");
    confirms.get(third.id()).run();
    confirms.get(fourth.id()).run();
    assertEquals(.12, reduction(), 1e-9);
}
```

---

## 3. Item 2 — `CombatSkillBridge.trackedControl` `cleanse-immunity` DR Tier Leak & Premature `scene.effect`

### 3.1 Line-Verified Static Audit
- **`SkillExecutor.java` (`L317-L324`):** `SkillExecutor.control(...)` checks `if (effects.strongest(t.id(), "cc-immune") > 0 || effects.strongest(t.id(), "cleanse-immunity") > 0) return;` (`L318`) before calling `sink.trackedControl(...)` (`L322`).
- **`CombatSkillBridge.java` (`L268-L285`):** `CombatSkillBridge.trackedControl(...)` is a **`public`** method implementing `SkillPorts.Sink`:
  - `L270-L273`: Non-`STUN` or non-`PLAYER` calls delegate to `Sink.super.trackedControl(c, target, effect, amount, seconds, effects)` (`SkillPorts.java:72-77`), which calls `CombatSkillBridge.control(...)` (`CombatSkillBridge.java:287-294`) -> `life.applyControl(...)` / `mobs.control(...)` -> `scene.effect(...)` **without** checking `cleanse-immunity`, and then `effects.buff(...)` drops `"control-*"` at `ActiveEffectRegistry.java:34`.
  - `L274-L284` (`STUN` + `PLAYER`):
    - `L279`: `var deadline = life.acceptSkillStun(player.session(), input);` — calls `CcDrTracker.applySkillStun(...)` (`CcDrTracker.java:32-35` -> `CcDrTracker.apply(state, input, now)` `L59-L79`), incrementing `state.accepted++` (consuming a DR tier or triggering 3s `state.immunity` on the 4th hit) **before** `ActiveEffectRegistry` is consulted.
    - `L282`: `effects.putBuff(key, amount, deadline.startedAt() + deadline.durationNanos(), true);` — inside `ActiveEffectRegistry.putBuff` (`L34`), `if (cleanseable && strongest(key.target(), "cleanse-immunity") > 0) return;` silently discards `"control-STUN"`.
    - `L283`: `life.syncSkillStun(player.session(), effects.remainingStun(receiver));` — sets `CombatLife.immobilized` / `skillStun` to `null` (unless a prior stun survived), masking the movement lock while leaving the leaked DR tier inside `CcDrTracker.state.accepted`!
    - `L284`: `scene.effect(c, target.id(), effect, amount, deadline.durationNanos()/1e9);` — **still invokes `scene.effect(...)` for the rejected stun**!

### 3.2 Root Cause
`CombatSkillBridge.trackedControl(...)` relies solely on `SkillExecutor.control(...)` having checked `cleanse-immunity` earlier. Any direct `Sink.trackedControl(...)` / `bridge.trackedControl(...)` call (including tests or adapter calls) bypasses `SkillExecutor.control(...)`, causing:
1. `CcDrTracker` to consume a DR tier (`state.accepted++` or prematurely enter 3s `immunity`) via `life.acceptSkillStun(...)` (for `STUN`+`PLAYER`) or `control(...)` -> `life.applyControl` / `mobs.control` (for `ROOT`, `STAGGER`, or mob `STUN`).
2. `scene.effect(...)` to fire even though `ActiveEffectRegistry.putBuff(...)` rejects the cleanseable `"control-*"` mark.

### 3.3 Proposed Minimal Java Patch (`CombatSkillBridge.java`)
Placing the `effects.strongest(target.id(), "cleanse-immunity") > 0` check at the very entry of `trackedControl(...)` (before both the `Sink.super.trackedControl(...)` delegation and `life.acceptSkillStun(...)`) closes the leak uniformly for `STUN` on players as well as `ROOT`/`STAGGER`/non-player calls through `trackedControl`.

```diff
--- a/src/main/java/com/ashenrealms/rpg/skills/CombatSkillBridge.java
+++ b/src/main/java/com/ashenrealms/rpg/skills/CombatSkillBridge.java
@@ -267,6 +267,7 @@ public final class CombatSkillBridge implements WorldPort,Ledger,Sink,AutoClosea
     }
     @Override public void trackedControl(Cast c, Target target, Effect effect, double amount, double seconds,
                                          ActiveEffectRegistry effects) {
+        if (effects.strongest(target.id(), "cleanse-immunity") > 0) return;
         if (effect != Effect.STUN || target.kind() != TargetKind.PLAYER) {
             Sink.super.trackedControl(c, target, effect, amount, seconds, effects);
             return;
```

*(Note: checking `effects.strongest(target.id(), "cc-immune") > 0` at the same guard is also safe if desired, though `cc-immune` is currently enforced in `SkillExecutor.control` at `L318` rather than `ActiveEffectRegistry.putBuff`; keeping the minimal patch scoped strictly to `"cleanse-immunity"` matches Task 2 directly without altering `cc-immune` direct-port semantics.)*

### 3.4 JUnit Test Specification (`StunBoundaryTest.java` or new `TrackedControlCleanseImmunityTest.java`)
```java
// In src/test/java/com/ashenrealms/rpg/skills/StunBoundaryTest.java (or TrackedControlCleanseImmunityTest.java)
@Test void directTrackedControlDuringCleanseImmunityDoesNotLeakDrOrNotifyScene() {
    bash(); // Tier 0 consumed -> 1.2s stun (accepted == 1)
    assertEquals(1_200_000_000L, stun());
    wave(); // Cleanses stun and grants 1.5s cleanse-immunity (~1.09s remaining after wave() step)
    assertEquals(0, stun());

    targetPlayer(defender);
    Cast sampleBash = cast(player(), "shield_bash"); // SkillExecutor skips control due to cleanse-immunity
    Target victimView = new Target(defender.id(), com.ashenrealms.rpg.combat.TargetKind.PLAYER, "human", 0, 0,
            pools.getMax(defender.id(), com.ashenrealms.rpg.resources.ResourceType.HP), 1, 0);
    int stunEffectsBefore = java.util.Collections.frequency(outputs, Effect.STUN);

    // Direct Sink.trackedControl calls while cleanse-immunity is active must neither consume DR nor call scene.effect.
    for (int i = 0; i < 3; i++) {
        bridge.trackedControl(sampleBash, victimView, Effect.STUN, 1, 1.2, reg);
    }
    assertEquals(stunEffectsBefore, java.util.Collections.frequency(outputs, Effect.STUN));
    assertFalse(bridge.stunned(defender.id()));
    assertEquals(0, stun());

    // After cleanse-immunity expires, the next real stun must still be Tier 1 (600ms), not 300ms or 0ms immunity.
    step(1.2);
    assertEquals(0, reg.strongest(defender.id(), "cleanse-immunity"));
    targetPlayer(defender);
    cast(player(), "shield_bash");
    assertEquals(600_000_000L, stun());
}
```

---

## 4. Item 3 — `SupportKits.wave` / `CombatSkillBridge.cleanse` Ordering Desync

### 4.1 Line-Verified Static Audit
- **`SupportKits.java` (`L58-L69`):**
  ```java
  private List<Target> recipients(Cast c) {
      List<Target> result=new ArrayList<>(targets.allies(c.actor(),c.skill().radius()));
      result.add(world.self(c.actor()));
      return result;
  }
  void wave(Cast c) {
      for (Target target:recipients(c)) {
          sink.cleanse(c,target.id(),effects.cleanse(target.id(),(int)c.param("cleanse-count")));
          buff(c,target.id(),"cleanse-immunity",Effect.CLEANSE_IMMUNE,1,c.param("immunity-sec"));
          heal(c,target,secondary(c,"heal-base","heal-multiplier"));
      }
  }
  ```
- **`CombatSkillBridge.java` (`L260-L263`, `L316-L325`):**
  ```java
  private CombatTarget recipient(Cast c,UUID id) {
      var t=scene.target(id); Flight f=flights.get(c.id());
      return usable(f) && t!=null && t.worldId().equals(c.life().world().toString()) && same(f,t)?t:null;
  }
  public void cleanse(Cast c,UUID target,List<String> removed) {
      CombatTarget recipient = recipient(c, target);
      if (recipient == null) return;
      if (recipient instanceof PlayerTarget player && removed.contains("control-STUN")) {
          Life receiver = lifeOf(target);
          if (receiver != null && receiver.session().equals(player.session()))
              life.syncSkillStun(player.session(), casts.executor().effects().remainingStun(receiver));
      }
      scene.cleanse(c,target,List.copyOf(removed));
  }
  ```

### 4.2 Root Cause
Java evaluates method arguments left-to-right before entering `sink.cleanse(...)`:
1. In `SupportKits.wave(c)` (`L65`), `effects.cleanse(target.id(), ...)` **mutates `ActiveEffectRegistry` first** (removing `"control-STUN"`), and then passes `removed` into `CombatSkillBridge.cleanse(c, target.id(), removed)`.
2. Inside `CombatSkillBridge.cleanse` (`L317-L318`), `recipient(c, target)` can return `null` even when `target` is still a live stunned player in `CombatLife` — for example:
   - `SupportKits.wave(c)` is called when `Flight` (`flights.get(c.id())`) is missing/expired/cleared, or `c.life()` became non-current, or `self` lacks an active `ResourceManager` entry (`recipients(c)` appends `world.self(c.actor())` at `L60` without checking `world.liveTarget` or `world.current(c.life())`!).
   - In a multi-recipient party cast (`recipients(c)` snapshots `[ally1, ..., self]` before the loop), an earlier `cleanse`/`heal` callback retires `c.life()` or invalidates a later recipient, or a target's `Pin` mismatches `same(f, t)` (`CombatSkillBridge.java:142-144`).
3. When `recipient(c, target)` returns `null`, `CombatSkillBridge.cleanse` early-returns at `L318`:
   - `effects.cleanse(...)` has **already removed `"control-STUN"`** (`bridge.stunned(target)` becomes `false`, and `PaperSkills.immobilized(target)` unlocks movement).
   - `life.syncSkillStun(...)` (`L322`) is **skipped**, leaving `CombatLife.state.immobilized` and `CcDrTracker.state.skillStun` active on `target` (dodge remains blocked and HUD continues showing `STUN`).
   - `SupportKits.wave` then even proceeds to `L66` (`buff(..., "cleanse-immunity", ...)`), polluting `ActiveEffectRegistry` with `"cleanse-immunity"` while `sink.effect` drops `CLEANSE_IMMUNE` and `HEAL`.

### 4.3 Proposed Minimal Java Patch (`SupportKits.java` + `CombatSkillBridge.java`)
Using a two-layer defense strictly within owned files (`SkillPorts` does not need signature changes, preserving `KitFixture` compatibility):
1. **`SupportKits.wave(Cast c)`:** Pre-validate `world.current(c.life())`, `world.liveTarget(target.id(), c.life().world())`, and (when `sink` is `CombatSkillBridge`) `bridge.canDeliver(c, target.id())` **before** calling `effects.cleanse(...)`, and re-check before `buff(...)`/`heal(...)` in case `scene.cleanse(...)` invalidated the session mid-step.
2. **`CombatSkillBridge.cleanse(Cast c, UUID target, List<String> removed)`:** Expose package-private `boolean canDeliver(Cast c, UUID target)`, AND defensively sync `life.syncSkillStun(...)` for any live matching `PlayerTarget` whenever `removed.contains("control-STUN")` **before** returning early on `recipient(c, target) == null` for `scene.cleanse(...)`. Because `remainingStun(receiver)` reads the actual state of `ActiveEffectRegistry`, this is idempotent if `"control-STUN"` was not removed and heals any desync if a caller already removed `"control-STUN"` directly before invoking `bridge.cleanse`.

```diff
--- a/src/main/java/com/ashenrealms/rpg/skills/CombatSkillBridge.java
+++ b/src/main/java/com/ashenrealms/rpg/skills/CombatSkillBridge.java
@@ -260,6 +260,9 @@ public final class CombatSkillBridge implements WorldPort,Ledger,Sink,AutoClosea
     private CombatTarget recipient(Cast c,UUID id) {
         var t=scene.target(id); Flight f=flights.get(c.id());
         return usable(f) && t!=null && t.worldId().equals(c.life().world().toString()) && same(f,t)?t:null;
     }
+    boolean canDeliver(Cast c, UUID id) {
+        return recipient(c, id) != null;
+    }
     private CcInput.Kind cc(Effect effect) {
         return switch(effect) { case KNOCKBACK -> CcInput.Kind.KNOCKBACK; case ROOT -> CcInput.Kind.ROOT;
             case SLOW -> CcInput.Kind.SLOW; default -> CcInput.Kind.HARD_CC; };
@@ -314,12 +317,15 @@ public final class CombatSkillBridge implements WorldPort,Ledger,Sink,AutoClosea
         }
     }
     public void cleanse(Cast c,UUID target,List<String> removed) {
+        // If a caller already removed control-STUN from ActiveEffectRegistry, never leave
+        // CombatLife/CcDrTracker desynced even if the cast's Flight is no longer deliverable.
+        if (removed.contains("control-STUN") && scene.target(target) instanceof PlayerTarget player) {
+            Life receiver = lifeOf(target);
+            if (receiver != null && receiver.session().equals(player.session()))
+                life.syncSkillStun(player.session(), casts.executor().effects().remainingStun(receiver));
+        }
         CombatTarget recipient = recipient(c, target);
         if (recipient == null) return;
-        if (recipient instanceof PlayerTarget player && removed.contains("control-STUN")) {
-            Life receiver = lifeOf(target);
-            if (receiver != null && receiver.session().equals(player.session()))
-                life.syncSkillStun(player.session(), casts.executor().effects().remainingStun(receiver));
-        }
         scene.cleanse(c,target,List.copyOf(removed));
     }
```

```diff
--- a/src/main/java/com/ashenrealms/rpg/skills/SupportKits.java
+++ b/src/main/java/com/ashenrealms/rpg/skills/SupportKits.java
@@ -61,9 +61,15 @@ final class SupportKits {
         return result;
     }
     void wave(Cast c) {
+        if (!world.current(c.life())) return;
         for (Target target:recipients(c)) {
+            if (!eligibleWaveTarget(c, target)) continue;
             sink.cleanse(c,target.id(),effects.cleanse(target.id(),(int)c.param("cleanse-count")));
+            if (!eligibleWaveTarget(c, target)) continue;
             buff(c,target.id(),"cleanse-immunity",Effect.CLEANSE_IMMUNE,1,c.param("immunity-sec"));
             heal(c,target,secondary(c,"heal-base","heal-multiplier"));
         }
     }
+    private boolean eligibleWaveTarget(Cast c, Target target) {
+        return world.current(c.life()) && world.liveTarget(target.id(), c.life().world())
+                && (!(sink instanceof CombatSkillBridge bridge) || bridge.canDeliver(c, target.id()));
+    }
```

### 4.4 JUnit Test Specification (`StunBoundaryTest.java`)
Add an optional hook on `StunBoundaryTest` (`onCleanse`) so existing tests keep `super.cleanse(...)` no-op behavior while the new test simulates mid-party caster session invalidation:

```java
// In src/test/java/com/ashenrealms/rpg/skills/StunBoundaryTest.java
private java.util.function.BiConsumer<Cast, java.util.UUID> onCleanse = (c, id) -> {};
@Override public void cleanse(Cast c, java.util.UUID id, java.util.List<String> removed) {
    onCleanse.accept(c, id);
}

@Test void midPartyInvalidationAndStaleCleanseNeverDesyncStunFromCombatLife() {
    Life firstAlly = player();
    Life secondAlly = player();
    Life partyCaster = player();
    targetPlayer(secondAlly);
    cast(caster, "shield_bash");
    assertTrue(bridge.stunned(secondAlly.id()));
    assertTrue(life.peekStatus(secondAlly.session(), now).stunRemainingNanos() > 0);
    assertFalse(life.dodge(secondAlly.session(), false, 0));

    party.add(new Target(firstAlly.id(), com.ashenrealms.rpg.combat.TargetKind.PLAYER, "human", 0, 0, 100, 0.2, 1));
    party.add(new Target(secondAlly.id(), com.ashenrealms.rpg.combat.TargetKind.PLAYER, "human", 0, 0, 100, 0.8, 1));
    // Clear partyCaster's session during firstAlly's cleanse before the loop reaches secondAlly.
    onCleanse = (c, id) -> { if (id.equals(firstAlly.id())) bridge.clearSession(partyCaster); };
    Actor warden = new Actor(partyCaster, "warden", "human", 1, 100,
            pools.getMax(partyCaster.id(), com.ashenrealms.rpg.resources.ResourceType.HP), 0, java.util.Map.of("WIS", 10.));
    bridge.casts().start(warden, catalog.get("purifying_wave").slot(), "purifying_wave").orElseThrow();
    bridge.advance();

    // secondAlly must NOT lose control-STUN in ActiveEffectRegistry while CombatLife remains stunned.
    assertTrue(bridge.stunned(secondAlly.id()));
    assertTrue(life.peekStatus(secondAlly.session(), now).stunRemainingNanos() > 0);
    assertEquals(0, reg.strongest(secondAlly.id(), "cleanse-immunity"));
    assertFalse(life.dodge(secondAlly.session(), false, 0));

    // Direct bridge.cleanse with an uncommitted cast (recipient == null) after effects.cleanse must still sync CombatLife.
    Cast stale = new Cast(java.util.UUID.randomUUID(), warden, catalog.get("purifying_wave"));
    var removed = reg.cleanse(secondAlly.id(), 2);
    assertEquals(java.util.List.of("control-STUN"), removed);
    bridge.cleanse(stale, secondAlly.id(), removed);
    assertFalse(bridge.stunned(secondAlly.id()));
    assertEquals(0, life.peekStatus(secondAlly.session(), now).stunRemainingNanos());
    assertTrue(life.dodge(secondAlly.session(), false, 0));
}
```

---

## 5. Item 4 — Audit of `control-ROOT` (and `control-STAGGER`) Caster-Logout Asymmetry

### 5.1 Line-Verified State Matrix (`370eca10`)

Sources generating CC marks via `SkillExecutor.landed` (`L283-L309`) -> `SkillExecutor.control` (`L317-L324`):
- `SHIELD_BASH` (`L284`), `METEOR_FALL` (`L297`) -> `Effect.STUN` -> `CombatSkillBridge.trackedControl` (`L268-L285`) -> `"control-STUN"`
- `FROST_NOVA` (`L288`), `HUNTER_TRAP` (`L299`) -> `Effect.ROOT` -> `Sink.super.trackedControl` (`SkillPorts.java:72-77`) -> `"control-ROOT"`
- `COUNTER_STANCE` (`L286`) -> `Effect.STAGGER` -> `Sink.super.trackedControl` (`SkillPorts.java:72-77`) -> `"control-STAGGER"`

Comparison when a **player victim** receives CC from **player caster A**, and **caster A logs out / retires** (`bridge.clearSession(A); life.quit(A.session());`):

| Layer | File & Lines (`370eca10`) | `control-STUN` (`SHIELD_BASH` / `METEOR_FALL`) | `control-ROOT` (`FROST_NOVA` / `HUNTER_TRAP`) | `control-STAGGER` (`COUNTER_STANCE`) |
|---|---|---|---|---|
| **1. `ActiveEffectRegistry`** | `ActiveEffectRegistry.java:40-43, 144-146, 153-156` | `entry.recipientOwned = true` (when `entry.recipientLife != null`). **Survives** `clearSession(caster)` and `valid()` until deadline, cleanse, or victim logout. | `entry.recipientOwned = false` (line `40` checks `"control-STUN"` only). **Immediately deleted** on `clearSession(caster)` and rejected by `valid()`. | `entry.recipientOwned = false`. **Immediately deleted** on `clearSession(caster)` and rejected by `valid()`. |
| **2. `PaperSkills.immobilized`** | `PaperSkills.java:197-204` | Reads `effects.strongest(id, "control-STUN") > 0` (`L199`) -> stays **`true`** (`PlayerMoveEvent` remains cancelled). | Reads `effects.strongest(id, "control-ROOT") > 0` (`L199`) -> drops to **`false`** (`combat.life.staggered` checks `PoiseManager` only, NOT `CcDrTracker.state.root`!). **Victim walks freely.** | Reads `effects.strongest(id, "control-STAGGER") > 0` (`L199`) -> drops to **`false`** (`combat.life.staggered` checks `PoiseManager`, NOT `CcDrTracker`!). **Victim walks freely.** |
| **3. `CcDrTracker`** | `CcDrTracker.java:16-17, 32-57, 111-113` | `state.skillStun` owned by victim's session. **Remains active** (`ActionBarFormatter:41` shows `STUN`). | `state.root` owned by victim's session (`apply` `L53-L55`). **Remains active** (`ActionBarFormatter:42` shows `ROOT`). | `cc(Effect.STAGGER)` maps to `CcInput.Kind.HARD_CC` (`CombatSkillBridge.java:266`), writing `state.stun` (`L51-L52`). **Remains active** (`ActionBarFormatter:41` shows `STUN`). |
| **4. `CombatLife.state.immobilized`** | `CombatLife.java:25, 150, 179-193` | Updated via `syncSkillStun`. **Remains active** (`CombatLife.dodge` `L150` stays locked). | Updated via `applyControl` (`L187-L192`). **Remains active** (`CombatLife.dodge` `L150` stays locked). | Updated via `applyControl` (`L187-L192`). **Remains active** (`CombatLife.dodge` `L150` stays locked). |

### 5.2 Root Cause & Scope Split

#### Part A — Safe `skills/*`-Only Fix (Consistent With All Existing Tests)
- **Cause:** Commit `4545fd7` (`StunOwnerTest`) set `entry.recipientOwned = true` in `ActiveEffectRegistry.putBuff` (`L40`) only for `"control-STUN"`, missing `"control-ROOT"` and `"control-STAGGER"`. In addition, `ActiveEffectRegistry.remainingStun(Life target)` (`L51-L58`) previously filtered only on `e.recipientOwned && target.equals(e.recipientLife)`, relying on `"control-STUN"` being the sole `recipientOwned` entry; extending `recipientOwned = true` to `"control-ROOT"` and `"control-STAGGER"` therefore also requires filtering `"control-STUN".equals(item.getKey().name())` in `remainingStun(...)` so `ROOT`/`STAGGER` never leak into `CcDrTracker.state.skillStun` via `CombatSkillBridge` (`L283`, `L322`).
- **Effect:** On caster logout, `"control-ROOT"` and `"control-STAGGER"` are purged from `ActiveEffectRegistry` while `CcDrTracker` (`state.root` / `state.stun`) and `CombatLife.state.immobilized` stay active on the victim. The victim can walk freely in Paper (`PaperSkills.immobilized` = `false`) while `CombatLife.dodge` stays blocked and the HUD still shows `| ROOT` / `| STUN`.
- **Compatibility Check Against Existing Tests:**
  - `StunOwnerTest.noScheduledActionOrBuffSurvivesCaster` (`L69-L77`): only checks `Kind.DOT` (`"dot"`) and `Kind.TEMP_BUFF` (`"other"`) -> unaffected.
  - `StunOwnerTest.mobRemainsSourceBound` (`L78-L85`): mobs have `entry.recipientLife == null`, so mob `"control-ROOT"` / `"control-STAGGER"` remain source-bound in `ActiveEffectRegistry` (while `PaperSkills.immobilized` `L203` keeps mob Paper movement locked via `s.rooted() || s.stunned()`).
  - `HudDomainViewTest.samplingAcrossDeadlinesDoesNotAdvanceExpireNotifyOrRefill` (`L39-L60`): tests `"control-ROOT"` with live caster & defender -> unaffected.
  - `StunBoundaryTest.independentRootKeepsDodgeLocked` (`L62-L69`): applies `ROOT` directly via `life.applyControl`, not via `ActiveEffectRegistry` -> unaffected.

#### Part B — Residual Asymmetries Requiring Design Confirmation & Unowned `combat/*` / `listeners/*` Scope
Even after making `"control-ROOT"` and `"control-STAGGER"` `recipientOwned` in `ActiveEffectRegistry`, **four** structural asymmetries remain outside `skills/*` ownership and are escalated as `Pending Owner Confirmation`:
1. **Cleanse vs `CcDrTracker` / `CombatLife.state.immobilized` Desync (`Purifying Wave`):**
   - `CombatSkillBridge.cleanse` (`L319-L323`) only calls `life.syncSkillStun(...)` when `removed.contains("control-STUN")`.
   - `CcDrTracker` separates `state.stun` (independent) from `state.skillStun` (`CcDrTracker.java:16, 32-44`), **but has NO `state.skillRoot`** (only `state.root`), and `Effect.STAGGER` writes `state.stun` via `applyControl` rather than `state.skillStun` via `acceptSkillStun`.
   - Result: If a victim cleanses a skill-applied `"control-ROOT"` (`FROST_NOVA` / `HUNTER_TRAP`) or `"control-STAGGER"` (`COUNTER_STANCE`) via `Purifying Wave`, `ActiveEffectRegistry` removes the mark (`PaperSkills.immobilized` becomes `false`), **but `CcDrTracker.state.root`/`stun` and `CombatLife.state.immobilized` remain locked until natural expiry** (HUD shows `ROOT`/`STUN` and `dodge` stays blocked). Fixing this requires Owner approval and edits to `CcDrTracker.java` + `CombatLife.java` (preserving `StunBoundaryTest.independentRootKeepsDodgeLocked` by keeping direct `applyControl(ROOT)` in `state.root` and adding `state.skillRoot` for skill roots).
2. **Deadline Float Round-Trip Drift (`Sink.super.trackedControl`):**
   - `CombatSkillBridge.trackedControl` (`L270-L285`) only uses exact nanosecond `deadline.startedAt() + deadline.durationNanos()` for `STUN + PLAYER`.
   - `ROOT` and `STAGGER` fall through to `Sink.super.trackedControl` (`SkillPorts.java:72-77`), which converts `effectiveDuration / 1e9` to `double` and recomputes `clock.monotonicNanos() + nanos(accepted)` — allowing drift if `scene.effect(...)` advances the clock (the exact bug fixed for `STUN` in `StunBoundaryTest.expiryUsesAcceptedStart` / `421d39b`).
3. **`Effect.STAGGER` Semantic Mapping (`COUNTER_STANCE`):**
   - `CombatSkillBridge.cc(Effect.STAGGER)` (`L266`) maps `Effect.STAGGER` (`stagger-sec: 1` in `skills.yml:278`) to `CcInput.Kind.HARD_CC` (`CcDrTracker.state.stun`, consuming a CC DR tier and displaying `| STUN` on HUD) rather than `PoiseManager` stagger (`| STAGGER` + poise refill). Any change to `Effect.STAGGER` routing requires explicit Owner sign-off.
4. **Independent `combat.life.applyControl` vs `PaperSkills.immobilized` (`PaperSkills.java:197-204`):**
   - For a player (`sessions.current.get(id) != null`), `PaperSkills.immobilized(id)` checks `effects.strongest(id, "control-ROOT" | "control-STUN" | "control-STAGGER")` and `combat.life.staggered(l.session())`, but does **not** fall back to `combat.life.peekStatus(l.session(), now)` (`rootRemainingNanos() > 0 || stunRemainingNanos() > 0`). Thus an independent `life.applyControl(...)` locks dodge and HUD without cancelling `PlayerMoveEvent` (cross-reference for `@paper-listener-fixer`).

### 5.3 Proposed Minimal Java Patch (`ActiveEffectRegistry.java`)
*(Part A only — strictly within `skills/*` ownership and consistent with all 1070 baseline tests; includes `remainingStun` `"control-STUN"` name filter so `control-ROOT` / `control-STAGGER` cannot leak into `CcDrTracker.state.skillStun`; Part B remains `Pending Owner Unblock`.)*

```diff
--- a/src/main/java/com/ashenrealms/rpg/skills/ActiveEffectRegistry.java
+++ b/src/main/java/com/ashenrealms/rpg/skills/ActiveEffectRegistry.java
@@ -35,14 +35,26 @@ public final class ActiveEffectRegistry {
         Entry entry = new Entry();
         entry.recipientLife = world.lifeOf(key.target());
         entry.nonPlayerGeneration = world.nonPlayerGeneration(key.target());
-        // A landed player stun follows the target's accepted DR duration. Keep the
+        // Landed player CC marks (STUN, ROOT, STAGGER) follow the target's accepted DR duration. Keep the
         // source in the key to distinguish concurrent marks, never to run a callback.
-        if (key.kind() == Kind.MARK && "control-STUN".equals(key.name()) && entry.recipientLife != null) {
+        if (key.kind() == Kind.MARK && entry.recipientLife != null
+                && ("control-STUN".equals(key.name()) || "control-ROOT".equals(key.name()) || "control-STAGGER".equals(key.name()))) {
             if (!world.current(key.source()) || !targetCurrent(key, entry)) return;
             entry.recipientOwned = true;
         }
         entry.value = amount;
         entry.ends = ends;
         entry.cleanseable = cleanseable;
         entries.remove(key);
         entries.put(key, entry);
     }
 
     CombatClock.Deadline remainingStun(Life target) {
         long now = clock.monotonicNanos();
         long left = 0;
-        for (Entry e : entries.values()) {
-            if (e.recipientOwned && target.equals(e.recipientLife)) left = Math.max(left, e.ends - now);
+        for (var item : entries.entrySet()) {
+            Entry e = item.getValue();
+            if (e.recipientOwned && target.equals(e.recipientLife)
+                    && "control-STUN".equals(item.getKey().name())) {
+                left = Math.max(left, e.ends - now);
+            }
         }
         return left > 0 ? new CombatClock.Deadline(now, left) : null;
     }
```

### 5.4 JUnit Test Specification (`StunOwnerTest.java`)
```java
// In src/test/java/com/ashenrealms/rpg/skills/StunOwnerTest.java
@Test void playerRootAndStaggerSurviveCasterLogoutWhileNonControlMarksRemainSourceBound() {
    aim(target(victim.id()));
    cast(owner, "frost_nova");
    assertTrue(effects.strongest(victim.id(), "control-ROOT") > 0);
    assertTrue(effects.strongest(victim.id(), "chill") > 0);
    long rootDuration = life.peekStatus(victim.session(), now).rootRemainingNanos();
    assertEquals(1_250_000_000L, rootDuration);
    assertFalse(life.dodge(victim.session(), false, 0));

    quit(owner);
    // Non-control marks (chill) remain source-bound; control-ROOT stays aligned with CcDrTracker & CombatLife.
    assertEquals(0, effects.strongest(victim.id(), "chill"));
    now += rootDuration - 1;
    bridge.advance();
    assertTrue(effects.strongest(victim.id(), "control-ROOT") > 0);
    assertEquals(1, life.peekStatus(victim.session(), now).rootRemainingNanos());
    assertFalse(life.dodge(victim.session(), false, 0));
    now++;
    assertEquals(0, effects.strongest(victim.id(), "control-ROOT"));
    assertEquals(0, life.peekStatus(victim.session(), now).rootRemainingNanos());
    assertTrue(life.dodge(victim.session(), false, 0));
    // Advance past victim's 0.4s i-frame and 1.2s dodge cooldown before testing Counter Stance riposte.
    step(1.2);

    // Verify control-STAGGER (via Counter Stance riposte) also remains symmetric across caster logout.
    var secondCaster = player();
    aim(target(victim.id()));
    cast(secondCaster, "counter_stance");
    var incoming = new com.ashenrealms.rpg.combat.CombatHits.Attack(
            com.ashenrealms.rpg.stats.DamageType.PHYSICAL,
            new com.ashenrealms.rpg.stats.DamageInput.Power(12, 0, 1),
            com.ashenrealms.rpg.stats.DamageInput.Critical.disabled(), .9, 10, 1, false, false, null);
    hits.hit(secondCaster.session(), null, com.ashenrealms.rpg.combat.CombatHits.Cause.DIRECT,
            new com.ashenrealms.rpg.combat.CombatHits.Policy(true, false, true, true, true), false, incoming, 0);
    assertTrue(effects.strongest(victim.id(), "control-STAGGER") > 0);
    assertNull(effects.remainingStun(victim));
    long staggerDuration = life.peekStatus(victim.session(), now).stunRemainingNanos();
    assertTrue(staggerDuration > 0);

    quit(secondCaster);
    now += staggerDuration - 1;
    bridge.advance();
    assertTrue(effects.strongest(victim.id(), "control-STAGGER") > 0);
    assertEquals(1, life.peekStatus(victim.session(), now).stunRemainingNanos());
    assertFalse(life.dodge(victim.session(), false, 0));
    now++;
    assertEquals(0, effects.strongest(victim.id(), "control-STAGGER"));
    assertEquals(0, life.peekStatus(victim.session(), now).stunRemainingNanos());
    assertTrue(life.dodge(victim.session(), false, 0));
}

@Test void remainingStunIgnoresRootAndStaggerAcrossApplyAndCleanse() {
    // Part 1: Active ROOT (1.25s) must not inflate subsequent STUN (600ms Tier 1) via remainingStun().
    aim(target(victim.id()));
    cast(owner, "frost_nova");
    assertNull(effects.remainingStun(victim));
    cast(owner, "shield_bash");
    var stunDeadline = effects.remainingStun(victim);
    assertNotNull(stunDeadline);
    assertEquals(600_000_000L, stunDeadline.durationNanos());
    assertEquals(600_000_000L, life.peekStatus(victim.session(), now).stunRemainingNanos());
    assertEquals(1_100_000_000L, life.peekStatus(victim.session(), now).rootRemainingNanos());

    // Part 2: Cleansing control-STUN via Purifying Wave while a longer control-ROOT remains active
    // must clear remainingStun() and CcDrTracker.skillStun to 0 instead of leaking ROOT duration.
    var target2 = player();
    var bashCaster = player();
    var rootCaster = player();
    effects.buff(new Key(bashCaster, target2.id(), Kind.MARK, "prior"), 1, 9, true);
    aim(target(target2.id()));
    cast(bashCaster, "shield_bash"); // 1.2s STUN
    step(0.65); // 0.55s STUN left
    cast(rootCaster, "frost_nova"); // 0.625s Tier-1 ROOT; 0.40s STUN left
    assertEquals(400_000_000L, life.peekStatus(target2.session(), now).stunRemainingNanos());
    assertEquals(625_000_000L, life.peekStatus(target2.session(), now).rootRemainingNanos());

    aim();
    cast(target2, "purifying_wave"); // FIFO cleanses "prior" and "control-STUN", leaving "control-ROOT"
    assertTrue(effects.strongest(target2.id(), "control-ROOT") > 0);
    assertNull(effects.remainingStun(target2));
    assertFalse(bridge.stunned(target2.id()));
    assertEquals(0, life.peekStatus(target2.session(), now).stunRemainingNanos());
    assertEquals(625_000_000L, life.peekStatus(target2.session(), now).rootRemainingNanos());
}
```

---

## 6. Pending Owner Unblock & Action Items

| ID | Category | Details & Required Owner Decision |
|---|---|---|
| `UNBLOCK-01` | Rule / Engineering Execution | `.agents/rules/game-design-council.md` has `trigger: always_on` on commit `370eca10`, blocking edits to `src/` and Maven execution (`target/`). Owner must switch that rule to `manual` (or explicitly authorize Java implementation) before applying the Section 2–5 patches and running `mvn -o -B test`. |
| `DESIGN-01` | `control-ROOT` / `control-STAGGER` Cleanse Sync (`CcDrTracker` + `CombatLife`) | Confirm whether `Purifying Wave` cleansing skill-applied `control-ROOT` (`FROST_NOVA`, `HUNTER_TRAP`) and `control-STAGGER` (`COUNTER_STANCE`) should unlock `CombatLife.dodge` and clear HUD status symmetrically with `control-STUN`. Requires adding `skillRoot` / `replaceSkillRoot` (and routing `STAGGER` via `acceptSkillStun` or `skillStagger`) in `combat/CcDrTracker.java` and `combat/CombatLife.java` while keeping direct `applyControl(ROOT)` isolated for `StunBoundaryTest.independentRootKeepsDodgeLocked`. |
| `DESIGN-02` | `ROOT` / `STAGGER` Exact Deadline Alignment (`CombatSkillBridge.trackedControl`) | Confirm extending `CombatSkillBridge.trackedControl` to accept exact `CombatClock.Deadline` bounds for `ROOT` and `STAGGER` (avoiding `double seconds` round-trip drift in `Sink.super.trackedControl`). |
| `DESIGN-03` | `Effect.STAGGER` vs `PoiseManager` Semantics | Confirm keeping `CombatSkillBridge.cc(Effect.STAGGER)` mapped to `CcInput.Kind.HARD_CC` (`state.stun`, CC DR, `HUD | STUN`) or migrating it to `PoiseManager` stagger. |
| `LISTENER-01` | `PaperSkills.immobilized` Independent CC Fallback (Cross-Ref `@paper-listener-fixer`) | `PaperSkills.java:197-204` checks `ActiveEffectRegistry` marks and `combat.life.staggered`, not `combat.life.peekStatus(...).rootRemainingNanos() / stunRemainingNanos()`. Reported for `@paper-listener-fixer` / Owner review. |
