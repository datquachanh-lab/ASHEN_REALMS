package com.ashenrealms.rpg.skills;

import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.resources.ResourceType.*;

final class ResourceEdgeMTest extends PaperBridgeHarness {
    final SkillPorts.Actor actor = new SkillPorts.Actor(caster,"vanguard","human",1,100,100,0,
            Map.of("STR",10.,"DEF",20.,"AGI",10.));
    final CastArbiter casts=skills.casts();
    Optional<CastArbiter.Token> use(String id) {
        return casts.start(actor,catalog.get(id).slot(),id);
    }
    CastArbiter.CooldownView view(String id) {
        return casts.peekCooldownView(caster.session(),id,catalog.get(id).slot(),time.monotonicNanos());
    }
    @ParameterizedTest @CsvSource({"iron_wall,22","counter_stance,18","heavy_strike,26","shield_bash,18","human_resolve,12","unbreakable,40"})
    void belowQuoteCannotHoldOrCharge(String id,int cost) {
        var pool=id.equals("iron_wall")?MP:STA;
        double left=cost-1;
        assertTrue(pools.consume(caster.id(),pool,value(caster,pool)-left).isSuccess());
        var initial=casts.executor().effects().peekEffects(caster,time.monotonicNanos());
        targetMob();
        assertTrue(use(id).isEmpty());
        assertNull(casts.windup(caster.session()));
        assertEquals(0,view(id).gcdRemainingNanos());
        ticks(1);
        assertTrue(events.isEmpty());
        assertEquals(initial,casts.executor().effects().peekEffects(caster,time.monotonicNanos()));
        assertEquals(0,view(id).activeSkillRemainingNanos());
        assertEquals(left,value(caster,pool));
        assertTrue(use("basic_vanguard").isPresent());
        assertEquals(left,value(caster,pool));
    }
    @Test void exactMpAndExpiry() {
        assertTrue(pools.consume(caster.id(),MP,value(caster,MP)-22).isSuccess());
        var token=use("iron_wall").orElseThrow();
        assertEquals(CastArbiter.State.COMMITTED,token.state());
        assertEquals(0,value(caster,MP));
        ticks(18);
        assertTrue(use("iron_wall").isEmpty());
        assertEquals(0,view("iron_wall").activeSkillRemainingNanos());
        assertEquals(0,view("iron_wall").gcdRemainingNanos());
        assertEquals(0,value(caster,MP));
    }
    @Test void microAndStandardBoundaries() {
        use("iron_wall").orElseThrow();
        assertEquals(500000000L,view("human_resolve").gcdRemainingNanos());
        assertEquals(0,view("counter_stance").gcdRemainingNanos());
        ticks(.05);
        use("counter_stance").orElseThrow();
        assertEquals(250000000L,view("counter_stance").gcdRemainingNanos());
        assertEquals(0,view("basic_vanguard").gcdRemainingNanos());
        use("basic_vanguard").orElseThrow();
        ticks(.249999999);
        assertEquals(1,view("counter_stance").gcdRemainingNanos());
        ticks(.000000001);
        assertEquals(0,view("counter_stance").gcdRemainingNanos());
        ticks(.249999999);
        assertEquals(1,view("human_resolve").gcdRemainingNanos());
        double sta=value(caster,STA);
        assertTrue(use("human_resolve").isEmpty());
        assertEquals(sta,value(caster,STA));
        ticks(.000000001);
        use("human_resolve").orElseThrow();
        assertEquals(sta-12,value(caster,STA));
    }
    @Test void recastDoesNotExtendOrDebit() {
        use("iron_wall").orElseThrow();
        double mp=value(caster,MP);
        ticks(9);
        assertTrue(use("iron_wall").isEmpty());
        assertEquals(9000000000L,view("iron_wall").activeSkillRemainingNanos());
        ticks(8.999999999);
        assertTrue(use("iron_wall").isEmpty());
        assertEquals(1,view("iron_wall").activeSkillRemainingNanos());
        assertEquals(mp,value(caster,MP));
        ticks(.000000001);
        use("iron_wall").orElseThrow();
        assertEquals(mp-22,value(caster,MP));
    }
}