package com.ashenrealms.rpg.resources;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.resources.PassiveRecovery.Admission;
import com.ashenrealms.rpg.resources.PassiveRecovery.Event;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static com.ashenrealms.rpg.resources.PassiveRecovery.Event.*;
import static org.junit.jupiter.api.Assertions.*;

class PassiveRecoveryTest {
    private final UUID id = UUID.randomUUID();
    private final UUID world = UUID.randomUUID();
    private final Admission token = new Admission(new Life(new SessionKey(id, 1), 2, world), 3);
    private final PassiveRecovery clock = new PassiveRecovery(token, 0);
    private final Map<ResourceType,Double> caps = Map.of(HP,250.,MP,90.,STA,110.,POISE,65.);
    private final ResourceSnapshot low = snapshot(50,0,0,1);

    private ResourceSnapshot snapshot(double hp,double mp,double sta,double poise) {
        return new ResourceSnapshot(id,Map.of(HP,hp,MP,mp,STA,sta,POISE,poise),caps);
    }
    private Map<ResourceType, Double> at(long ms, Event... outcomes) {
        return clock.settle(token,ms*1_000_000,low,false,Set.of(outcomes));
    }

    @Test void noLoginCreditAndOutOfCombatRates() {
        assertTrue(at(0).isEmpty());
        var gain = at(1000);
        assertEquals(7.5,gain.get(HP),1e-9);
        assertEquals(5.4,gain.get(MP),1e-9);
        assertEquals(36,gain.get(STA),1e-9);
        assertEquals(16.25,gain.get(POISE),1e-9);
        assertTrue(at(1000).isEmpty());
    }

    @Test void combatDoesNotHealAndCrossingSixSecondsSplitsRates() {
        at(0,DEALT_DAMAGE);
        var in = at(5000);
        assertFalse(in.containsKey(HP));
        assertEquals(9.75,in.get(MP),1e-9);
        assertEquals(53.75,in.get(STA),1e-9);
        assertEquals(39,in.get(POISE),1e-9);
        var mix = at(7000);
        assertEquals(7.5,mix.get(HP),1e-9);
        assertEquals(7.35,mix.get(MP),1e-9);
        assertEquals(46.75,mix.get(STA),1e-9);
        assertEquals(24.05,mix.get(POISE),1e-9);
    }

    @Test void manaAndPoiseWaitIndependentlyAndCastRefreshesCombat() {
        at(0,TOOK_HIT,SPENT_MP);
        assertFalse(at(2500).containsKey(MP));
        var next=at(4000,COMBAT_CAST);
        assertEquals(2.925,next.get(MP),1e-9);
        assertFalse(next.containsKey(POISE));
        assertEquals(7.8,at(5000).get(POISE),1e-9);
        assertFalse(at(10000).containsKey(HP));
        assertEquals(7.5,at(11000).get(HP),1e-9);
    }

    @Test void valtheraHitThenDodgeOnlyRestoresTheMissingTwentyFive() {
        at(0,DEALT_DAMAGE);
        at(3000,DODGED);
        var player=snapshot(250,90,85,65);
        assertTrue(clock.settle(token,4_200_000_000L,player,false,Set.of()).isEmpty());
        assertEquals(Map.of(STA,19.35),clock.settle(token,6_000_000_000L,player,false,Set.of()));
        assertEquals(5.65,clock.settle(token,7_000_000_000L,snapshot(250,90,104.35,65),
                false,Set.of()).get(STA),1e-9);
    }

    @Test void shorterSkillLockCannotShortenDodge() {
        at(0,DODGED);
        at(200,SPENT_STA);
        assertFalse(at(1200).containsKey(STA));
        assertEquals(3.6,at(1300,SPENT_STA).get(STA),1e-9);
        assertFalse(at(1800).containsKey(STA));
    }

    @Test void fullPoolsDoNotAccumulateOrDirty() {
        assertTrue(clock.settle(token,80_000_000_000L,new ResourceSnapshot(id,caps,caps),
                false,Set.of()).isEmpty());
        assertTrue(at(80000).isEmpty());
        assertEquals(36,at(81000).get(STA),1e-9);
    }

    @Test void staggerDoesNotCompeteWithRefill() {
        assertFalse(clock.settle(token,5_000_000_000L,low,true,Set.of()).containsKey(POISE));
        assertEquals(16.25,at(6000).get(POISE),1e-9);
    }

    @Test void staleEventsCannotConsumeTimeOrTagCurrentLife() {
        for (var stale : Set.of(new Admission(token.life(),4),
                new Admission(new Life(new SessionKey(id,2),2,world),3),
                new Admission(new Life(token.life().session(),3,world),3),
                new Admission(new Life(token.life().session(),2,UUID.randomUUID()),3))) {
            assertTrue(clock.settle(stale,500_000_000L,low,false,Set.of(TOOK_HIT)).isEmpty());
        }
        assertEquals(7.5,at(1000).get(HP),1e-9);
        assertTrue(at(900,TOOK_HIT).isEmpty());
        assertEquals(7.5,at(2000).get(HP),1e-9);
        clock.retire();
        assertTrue(at(3000).isEmpty());
    }

    @ParameterizedTest @ValueSource(strings={"absent","wrongOwner","dead","invalid","overMax","missing"})
    void badSnapshotRetiresRatherThanBankingTime(String kind) {
        var invalid=switch(kind) {
            case "absent" -> null;
            case "wrongOwner" -> new ResourceSnapshot(UUID.randomUUID(),caps,caps);
            case "dead" -> snapshot(0,1,1,1);
            case "invalid" -> snapshot(10,Double.NaN,1,1);
            case "missing" -> new ResourceSnapshot(id,Map.of(HP,2.),caps);
            default -> snapshot(10,1,111,1);
        };
        assertTrue(clock.settle(token,1_000_000_000L,invalid,false,Set.of()).isEmpty());
        assertTrue(at(60000).isEmpty());
    }

    @Test void monotonicClockWrap() {
        var other=new PassiveRecovery(token,Long.MAX_VALUE-499_999_999);
        assertEquals(7.5,other.settle(token,Long.MIN_VALUE+500_000_000,low,false,Set.of()).get(HP),1e-9);
    }

    @Test void delaysBoundToOwnerAndCharacterGeneration() {
        var delays = clock.detach(0, Set.of(TOOK_HIT));
        assertTrue(at(10000).isEmpty());
        for (Admission other : Set.of(new Admission(token.life(), 4),
                new Admission(new Life(new SessionKey(UUID.randomUUID(), 2), 3, world), 3))) {
            var next = new PassiveRecovery(other, 0, delays);
            var initial = new ResourceSnapshot(other.life().id(),
                    Map.of(HP,50.,MP,0.,STA,0.,POISE,1.),caps);
            assertEquals(7.5, next.settle(other, 1_000_000_000L, initial, false, Set.of()).get(HP), 1e-9);
        }
    }

    @Test void resumeAcrossSignedClockWrap() {
        long start = Long.MAX_VALUE - 500_000_000;
        var delays = new PassiveRecovery(token,start).detach(start,Set.of(DEALT_DAMAGE));
        var next = new PassiveRecovery(token, start + 1_000_000_000L, delays);
        assertFalse(next.settle(token,start + 6_000_000_000L,low,false,Set.of()).containsKey(HP));
        assertEquals(7.5,next.settle(token,start + 7_000_000_000L,low,false,Set.of()).get(HP),1e-9);
    }
}
