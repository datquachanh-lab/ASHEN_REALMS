package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class MobSpellReleaseTest {
    private long now;
    private final CombatClock clock = new CombatClock(() -> now);
    private final NonPlayerCombatRegistry registry = NonPlayerCombatRegistry.forGlobalSpawnSequence(clock);
    private final MobCombatSink sink = new MobCombatSink(registry, clock);
    private final UUID world = UUID.randomUUID(), id = UUID.randomUUID();
    private final NonPlayerTarget mob = spawn(1, TargetKind.MOB);

    private NonPlayerTarget spawn(long generation, TargetKind kind) {
        var t = new NonPlayerTarget(id, world.toString(), generation, kind);
        registry.spawn(t, 100, 90, 0, 0);
        return t;
    }
    private void stun(NonPlayerTarget t) {
        sink.control(t, new CcInput(CcInput.Kind.HARD_CC, 1_200_000_000L, false, 0, 35));
    }
    private boolean blocked(NonPlayerTarget t) {
        return PaperSkills.stunnedAtRelease(registry, t, world);
    }

    @Test void stunVetoStopsAtExactDeadline() {
        assertFalse(blocked(mob));
        stun(mob);
        assertTrue(blocked(mob));
        now = 1_199_999_999L;
        assertTrue(blocked(mob));
        now++;
        assertFalse(blocked(mob));
        now++;
        assertFalse(blocked(mob));
    }
    @Test void rootAndSlowAloneAreNotStun() {
        sink.control(mob, new CcInput(CcInput.Kind.ROOT, 500_000_000L, false, 0, 0));
        sink.control(mob, new CcInput(CcInput.Kind.SLOW, 500_000_000L, false, .2, 0));
        assertTrue(registry.snapshot(mob).orElseThrow().rooted());
        assertFalse(blocked(mob));
    }
    @Test void bossConversionDoesNotCancelSpell() {
        var boss = spawn(2, TargetKind.BOSS);
        stun(boss);
        assertEquals(55, registry.snapshot(boss).orElseThrow().poise());
        assertFalse(blocked(boss));
    }
    @Test void staleWorldAndGenerationCannotBlockReplacement() {
        stun(mob);
        assertFalse(PaperSkills.stunnedAtRelease(registry, mob, UUID.randomUUID()));
        assertFalse(blocked(null));
        registry.despawn(mob);
        var next = spawn(2, TargetKind.MOB);
        assertFalse(blocked(mob));
        assertFalse(blocked(next));
    }
    @Test void repeatedChecksDoNotRenewOrSpendControl() {
        stun(mob);
        for (int i = 0; i < 100; i++) assertTrue(blocked(mob));
        now = 1_200_000_000L;
        var next = sink.control(mob, new CcInput(CcInput.Kind.HARD_CC, 1_200_000_000L, false, 0, 0));
        assertEquals(600_000_000L, next.effectiveDuration());
        now += next.effectiveDuration();
        assertFalse(blocked(mob));
    }
}
