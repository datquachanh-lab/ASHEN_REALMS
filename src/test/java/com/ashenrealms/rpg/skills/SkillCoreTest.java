package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatClock;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicLong;
import static org.junit.jupiter.api.Assertions.*;

class SkillCoreTest {
    private static final long S = 1_000_000_000L;
    private final AtomicLong nanos = new AtomicLong();
    private final CooldownManager cooldown = new CooldownManager(new CombatClock(nanos::get), profile(SkillBehaviorId.ELVEN_FOCUS, 22));
    private final UUID player = UUID.randomUUID();

    private static SkillDefinition profile(SkillBehaviorId id, double seconds) {
        boolean focus = id == SkillBehaviorId.ELVEN_FOCUS;
        Map<String, Double> params = focus ? Map.of("action-floor-sec", .5, "cdr", .15,
                "total-cdr-cap", .35, "ultimate-shave-sec", 4.0, "skill-floor-sec", 1.5) : Map.of();
        return new SkillDefinition(id.id(), id.slot == 6 ? SkillDefinition.OwnerType.RACE : SkillDefinition.OwnerType.CLASS,
                id.owner, id.slot, id, SkillDefinition.Resource.NONE, 0, seconds, 0, focus ? 8 : 0, 0, 1, 1, "NONE", "NONE",
                0, 1, 0, 0, 0, id.slot == 7, false, false, false, id.microGcd(),
                List.of(new SkillPhase(SkillPhase.Kind.UTILITY, false, false, false, false)), params);
    }

    @Test
    void halfEvenExcessThresholdAndZeroCost() {
        var mp = SkillDefinition.Resource.MP;
        assertEquals(2, SkillCostCalculator.quote(mp, 2.5, 1, 219).amount());
        assertEquals(2, SkillCostCalculator.quote(mp, 2.5, 1, 220).amount());
        assertEquals(3, SkillCostCalculator.quote(mp, 2.5, 1, 221).amount());
        assertEquals(4, SkillCostCalculator.quote(mp, 3.5, 1, 220).amount());
        assertEquals(15, SkillCostCalculator.quote(SkillDefinition.Resource.STA, 11, 25, 900).amount());
        assertFalse(SkillCostCalculator.quote(mp, 0, 50, 900).requiresConsume());
        assertFalse(SkillCostCalculator.quote(SkillDefinition.Resource.NONE, 7, 50, 900).requiresConsume());
    }

    @Test
    void tierBoundariesCadenceFloorAndExactDeadline() {
        int[] levels = {1,4,5,16,17,30,31,44,45,46,50};
        int[] expected = {10,10,13,13,18,18,24,24,24,30,30};
        for (int i = 0; i < levels.length; i++) assertEquals(expected[i], BasicAttackRules.weaponPower(levels[i]));
        var bow = profile(SkillBehaviorId.BASIC_RANGER, .9);
        for (double agi : new double[]{0, 150, 800, 1e6}) {
            double sec = Math.max(.6, .9 / (1 + .45 * agi / (agi + 150)));
            assertEquals(sec, BasicAttackRules.cadence(bow, agi));
            var deadline = BasicAttackRules.nextAttack(bow, agi, Long.MAX_VALUE - 100);
            long end = deadline.startedAt() + Math.round(sec * S);
            assertTrue(deadline.isActiveAt(end - 1));
            assertFalse(deadline.isActiveAt(end));
        }
        assertEquals(.6, BasicAttackRules.cadence(profile(SkillBehaviorId.BASIC_RANGER, .61), 150));
    }

    @Test
    void focusConsumesOnceOnlyOnSuccessfulClassCommit() {
        var old = profile(SkillBehaviorId.IRON_WALL, 18);
        assertTrue(cooldown.commit(player, old, true, 0));
        assertTrue(cooldown.activateElvenFocus(player, 0));
        assertFalse(cooldown.activateElvenFocus(player, 0));
        nanos.set(S);
        var bash = profile(SkillBehaviorId.SHIELD_BASH, 10);
        assertTrue(cooldown.commit(player, profile(SkillBehaviorId.BASIC_VANGUARD, 1), true, 0));
        assertFalse(cooldown.commit(player, bash, false, 0));
        // Dodge has no skill commit; an ICD on the same UUID must leave readiness intact.
        assertTrue(cooldown.tryInternal(player, "dodge", S));
        assertTrue(cooldown.commit(player, profile(SkillBehaviorId.HUMAN_RESOLVE, 24), true, 0));
        assertTrue(cooldown.focusReady(player));
        nanos.set(2*S);
        assertTrue(cooldown.commit(player, bash, true, 0));
        assertFalse(cooldown.commit(player, bash, true, 0));
        assertFalse(cooldown.focusReady(player));
        assertEquals(8_500_000_000L, cooldown.remaining(player, bash.id()));
        assertEquals(22*S, cooldown.remaining(player, "elven_focus"));
        assertEquals(16*S, cooldown.remaining(player, old.id()));
    }

    @Test
    void focusCombinesCdrAndBoundsUltimateAndSkillFloor() {
        assertFocusedDuration(SkillBehaviorId.METEOR_FALL, 50, 0, 46);
        assertFocusedDuration(SkillBehaviorId.SHIELD_BASH, 10, .10, 7.65);
        assertFocusedDuration(SkillBehaviorId.SHIELD_BASH, 10, .30, 6.5);
        assertFocusedDuration(SkillBehaviorId.SHIELD_BASH, 1.6, 0, 1.5);
    }

    private void assertFocusedDuration(SkillBehaviorId id, double base, double cdr, double expectedSec) {
        UUID user = UUID.randomUUID();
        assertTrue(cooldown.activateElvenFocus(user, nanos.get()));
        nanos.addAndGet(S);
        assertTrue(cooldown.commit(user, profile(id, base), true, cdr));
        assertEquals(Math.round(expectedSec * S), cooldown.remaining(user, id.id()));
    }

    @Test
    void expiryPrecedesCommitAtBoundaryAndStartsOnlyOneDeadline() {
        assertTrue(cooldown.activateElvenFocus(player, 0));
        nanos.set(8*S - 1);
        assertTrue(cooldown.focusReady(player));
        nanos.incrementAndGet();
        assertTrue(cooldown.commit(player, profile(SkillBehaviorId.ARCANE_BOLT, 3), true, 0));
        assertEquals(3*S, cooldown.remaining(player,"arcane_bolt"));
        assertEquals(22*S, cooldown.remaining(player,"elven_focus"));
        nanos.set(29*S);
        cooldown.pruneExpired(nanos.get());
        assertEquals(S, cooldown.remaining(player,"elven_focus"));
        nanos.set(30*S);
        assertTrue(cooldown.activateElvenFocus(player,nanos.get()));
        cooldown.onQuit(player);
        nanos.set(60*S);
        cooldown.pruneExpired(nanos.get());
        assertEquals(0, cooldown.trackedPlayers());
    }

    @Test
    void deathUsesGrantedNanosecondsAndQuitPreservesDeadlines() {
        var shortCd = profile(SkillBehaviorId.SHIELD_BASH, 15);
        var longCd = profile(SkillBehaviorId.HEAVY_STRIKE, 15.000000001);
        assertTrue(cooldown.commit(player, shortCd, true, 0));
        nanos.set(S);
        assertTrue(cooldown.commit(player, longCd, true, 0));
        assertTrue(cooldown.tryInternal(player, "proc", 3*S));
        cooldown.onQuit(player);
        assertEquals(14*S, cooldown.remaining(player, shortCd.id()));
        assertFalse(cooldown.tryInternal(player, "proc", 3*S));
        nanos.set(2*S);
        cooldown.onDeath(player);
        assertEquals(0, cooldown.remaining(player, shortCd.id()));
        assertEquals(14*S+1, cooldown.remaining(player, longCd.id()));
        assertTrue(cooldown.tryInternal(player, "proc", S));
        assertTrue(cooldown.activateElvenFocus(player, nanos.get()));
        cooldown.onDeath(player);
        assertFalse(cooldown.focusReady(player));
        assertTrue(cooldown.activateElvenFocus(player, nanos.get()));
        nanos.set(10*S);
        cooldown.onDeath(player);
        assertEquals(22*S,cooldown.remaining(player,"elven_focus"));
    }

    @Test
    void microAndStandardGcdAndIcdAreIndependentAndExpireExactly() {
        var bash = profile(SkillBehaviorId.SHIELD_BASH,7);
        var heavy = profile(SkillBehaviorId.HEAVY_STRIKE,9);
        var parry = profile(SkillBehaviorId.COUNTER_STANCE,12);
        var veil = profile(SkillBehaviorId.VEIL_OF_SHADOW,28);
        assertTrue(cooldown.commit(player,bash,true,0));
        assertTrue(cooldown.commit(player,parry,true,0));
        nanos.set(S/4-1);
        assertFalse(cooldown.commit(player,veil,true,0));
        nanos.incrementAndGet();
        assertTrue(cooldown.commit(player,veil,true,0));
        nanos.set(3*S/4-1);
        assertFalse(cooldown.commit(player,heavy,true,0));
        nanos.incrementAndGet();
        assertTrue(cooldown.commit(player,heavy,true,0));
        assertTrue(cooldown.tryInternal(player,"heal",S));
        assertTrue(cooldown.tryInternal(UUID.randomUUID(),"heal",S));
        assertFalse(cooldown.tryInternal(player,"heal",S));
        nanos.addAndGet(S);
        assertTrue(cooldown.tryInternal(player,"heal",S));
    }
}
