package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import static com.ashenrealms.rpg.resources.ResourceType.STA;
import static org.junit.jupiter.api.Assertions.*;

class StunEpochOverlapTest extends PaperBridgeHarness {
    private void check(Life target, long remaining) {
        var mark = skills.casts().executor().effects().peekEffects(target, now).get("control-STUN");
        assertEquals(remaining, mark == null ? 0L : mark.remainingNanos());
        assertEquals(remaining, life.peekStatus(target.session(), now).stunRemainingNanos());
        assertEquals(remaining > 0, skills.stunned(target.id()));
    }

    @ParameterizedTest
    @ValueSource(longs = {1, 500_000_000, 900_000_000})
    void oldExpiryAndRepeatedRetirementCannotClearAnotherBash(long gap) {
        targetPlayer(defender);
        cast(caster, "shield_bash");
        check(defender, 1_200_000_000L);
        long firstExpiry = now + 1_200_000_000L;
        assertFalse(life.dodge(defender.session(), false, 10));
        now += gap;
        bridge.clearSession(defender);
        life.quit(defender.session());
        assertTrue(sessions.endSession(defender.id(), defender.session().sessionEpoch()));
        var next = new Life(sessions.beginSession(defender.id()), 1, realm);
        assertNotEquals(defender.session(), next.session());
        assertTrue(life.enter(next.session()));
        renew(defender, next);
        check(next, 0);
        targetPlayer(next);
        cast(player(), "shield_bash");
        long secondExpiry = now + 1_200_000_000L;
        assertTrue(now < firstExpiry);
        check(next, 1_200_000_000L);
        now = firstExpiry;
        bridge.clearSession(defender);
        bridge.advance();
        check(next, secondExpiry - now);
        assertFalse(life.dodge(next.session(), false, 10));
        now = secondExpiry - 1;
        check(next, 1);
        assertFalse(life.dodge(next.session(), false, 10));
        now++;
        bridge.advance();
        check(next, 0);
        double before = value(next, STA);
        assertTrue(life.dodge(next.session(), false, 10));
        assertEquals(before - 25, value(next, STA), 1e-8);
    }
}
