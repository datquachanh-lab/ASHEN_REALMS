package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatTarget;
import java.util.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static org.junit.jupiter.api.Assertions.*;

final class WaveAdmissionTest extends PaperBridgeHarness {
    private boolean unavailable;
    private final List<String> removed=new ArrayList<>();

    @Override public CombatTarget target(UUID id) {
        return unavailable && id.equals(defender.id()) ? null : super.target(id);
    }

    @Override public void cleanse(Cast cast,UUID id,List<String> marks) {
        removed.addAll(marks);
    }

    private void applyWave(boolean missing) {
        targetPlayer(defender);
        cast(caster,"shield_bash");
        aim();
        assertTrue(skills.casts().executor().effects().remainingStun(defender)!=null);
        unavailable=missing;
        cast(defender,"purifying_wave");
        step(.41);
        unavailable=false;
    }

    @Test void missingRecipientKeepsBothStunTimersAndGetsNoImmunity() {
        applyWave(true);
        var registry=skills.casts().executor().effects();
        assertTrue(life.peekStatus(defender.session(),now).stunRemainingNanos()>0);
        assertNotNull(registry.remainingStun(defender));
        assertEquals(0,registry.strongest(defender.id(),"cleanse-immunity"));
        assertTrue(removed.isEmpty());
    }

    @Test void retiredRecipientCannotKeepStun() {
        applyWave(true);
        skills.clearSession(defender);
        assertNull(skills.casts().executor().effects().remainingStun(defender));
    }

    @Test void missingViewDoesNotExtendDeadline() {
        applyWave(true);
        var left=life.peekStatus(defender.session(),now).stunRemainingNanos();
        assertTrue(left>0);
        now+=left;
        assertEquals(0,life.peekStatus(defender.session(),now).stunRemainingNanos());
        assertNull(skills.casts().executor().effects().remainingStun(defender));
    }

    @Test void validRecipientClearsBothTimersAndReceivesImmunity() {
        applyWave(false);
        var registry=skills.casts().executor().effects();
        assertEquals(0,life.peekStatus(defender.session(),now).stunRemainingNanos());
        assertNull(registry.remainingStun(defender));
        assertTrue(registry.strongest(defender.id(),"cleanse-immunity")>0);
        assertEquals(List.of("control-STUN"),removed);
    }
}
