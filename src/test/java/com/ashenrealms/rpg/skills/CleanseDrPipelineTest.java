package com.ashenrealms.rpg.skills;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.skills.SkillPorts.Effect.STUN;
import static com.ashenrealms.rpg.resources.ResourceType.STA;

final class CleanseDrPipelineTest extends PaperBridgeHarness {
    private long stun() { return life.peekStatus(defender.session(),now).stunRemainingNanos(); }
    private long notices() { return outputs.stream().filter(e->e==STUN).count(); }

    @ParameterizedTest
    @ValueSource(longs={-1,0,1})
    void firstUnprotectedBashGetsCorrectDrStep(long offset) {
        aim();
        cast(defender,"purifying_wave");
        long expiry=now+1_500_000_000L;
        now=expiry-150_000_000L+offset;
        skills.advance();
        targetPlayer(defender);
        double start=value(caster,STA);
        cast(caster,"shield_bash");
        assertEquals(expiry+offset,now);
        assertEquals(1,events.size());
        assertTrue(events.getFirst().landed());
        assertEquals(35,events.getFirst().appliedPoise());
        assertEquals(start-18,value(caster,STA),1e-9);
        boolean immune=offset<0;
        assertEquals(immune?0:1,notices());
        assertEquals(immune?0:1_200_000_000L,stun());
        long first=now;
        ticks(7.1);
        assertEquals(0,stun());
        cast(caster,"shield_bash");
        assertTrue(now-first<12_000_000_000L);
        assertEquals(2,events.size());
        assertTrue(events.getLast().landed());
        assertNotEquals(events.getFirst().castId(),events.getLast().castId());
        assertEquals(immune?1:2,notices());
        assertEquals(immune?1_200_000_000L:600_000_000L,stun());
        long expiry2=now+stun();
        now=expiry2-1;
        assertEquals(1,stun());
        now++;
        assertEquals(0,stun());
    }
}
