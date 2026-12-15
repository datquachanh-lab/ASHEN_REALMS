package com.ashenrealms.rpg.hud;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.skills.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicLong;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import static com.ashenrealms.rpg.hud.ActionBarDecision.Reason.*;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;

class HudPresentationTest {
    private final SkillPorts.Life life = new SkillPorts.Life(new SessionKey(UUID.randomUUID(),1), 1, UUID.randomUUID());
    private static final String BASE = "HP 50/100 | MP 60/100 | STA 70/100 | POISE 80/100";
    private static final long SEC = 1_000_000_000L;

    private HudPlayerSnapshot sample(double hp, double shield, int priority, boolean casting) {
        var readings = new ResourceSnapshot(life.id(), Map.of(HP,hp, MP,60., STA,70., POISE,80.),
                Map.of(HP,100., MP,100., STA,100., POISE,100.));
        // Each lower-priority signal remains active when a higher one is enabled.
        var status = new CombatLife.Status(true,false, priority<=1?SEC:0,0, priority<=2?SEC:0,
                priority<=3?SEC:0,.2,priority<=4?SEC:0,0,priority<=5?SEC:0,priority<=6?SEC:0,priority<=7?SEC:0,0,shield);
        var cd = new CastArbiter.CooldownView(2*SEC,0,true,SEC,0,casting?"heavy_strike":"",
                casting?250_000_000L:0,casting?SEC:0);
        var buffs = new PassiveEngine.BuffView(3,2,1,1,1,1,1);
        return new HudPlayerSnapshot(life, 0, true, new HudPlayerSnapshot.Readings(readings), status, "heavy_strike", 3, cd, buffs);
    }

    @ParameterizedTest @CsvSource({"1,STAGGER","2,STUN","3,ROOT","4,SLOW","5,COMBAT","6,GRACE","7,IFRAME"})
    void goldenPriorityAndAsciiFields(int priority, String label) {
        var key = ActionBarFormatter.format(sample(50,0,priority,false));
        assertEquals(BASE+" | "+label+" 1.0s | CD 2.0s | FOCUS | RES x3 | GRC x2 | VOW | WALL | UNBRK | VEIL | CNTR", key.text());
        assertEquals(key,ActionBarFormatter.format(sample(50.0001,0,priority,false)));
    }

    @Test void shieldAndWindupReplaceOnlyTheirVisibleFields() {
        assertEquals(BASE.replace("50/100","50/100 (+15)")+" | CAST heavy_strike 0.8s | FOCUS | RES x3 | GRC x2 | VOW | WALL | UNBRK | VEIL | CNTR",
                ActionBarFormatter.format(sample(50,15,8,true)).text());
    }

    @Test void dirtyBurstIdleTtlAndClockJumpNeverSendCatchupPackets() {
        var time = new AtomicLong();
        var policy = new HudThrottlePolicy(new CombatClock(time::get),life);
        var key = ActionBarFormatter.format(sample(50,0,8,false));
        assertEquals(CHANGED,policy.evaluate(life,0,key).reason());
        var different = ActionBarFormatter.format(sample(51,0,8,false));
        assertEquals(SKIPPED_THROTTLED,policy.evaluate(life,0,different).reason());
        time.set(199_999_999);
        assertEquals(SKIPPED_THROTTLED,policy.evaluate(life,3,different).reason());
        time.set(200_000_000);
        assertEquals(CHANGED,policy.evaluate(life,4,different).reason());
        assertEquals(SKIPPED_UNCHANGED,policy.evaluate(life,4,ActionBarFormatter.format(sample(51.0001,0,8,false))).reason());
        time.addAndGet(1_499_000_000L);
        assertEquals(SKIPPED_UNCHANGED,policy.evaluate(life,33,different).reason());
        time.addAndGet(1_000_000L);
        assertEquals(TTL_REFRESH,policy.evaluate(life,34,different).reason());
        time.addAndGet(10*SEC);
        assertEquals(TTL_REFRESH,policy.evaluate(life,234,different).reason());
        assertFalse(policy.evaluate(life,234,different).shouldSend());
        assertEquals(new HudThrottlePolicy.Telemetry(9,2,2,0,3,2,0),policy.telemetry());
    }

    @Test void alertPriorityExpiryAndLifeFenceRestoreLatestBackground() {
        var time = new AtomicLong();
        var policy = new HudThrottlePolicy(new CombatClock(time::get),life);
        var old = new HudRenderedKey("old");
        var latest = new HudRenderedKey("new");
        var stale = new SkillPorts.Life(life.session(),2,life.world());
        policy.offerAlert(stale,new HudThrottlePolicy.Alert(100,"stale",10*SEC));
        assertEquals(SKIPPED_UNAVAILABLE,policy.evaluate(stale,0,old).reason());
        policy.offerAlert(life,new HudThrottlePolicy.Alert(2,"priority",SEC));
        policy.offerAlert(life,new HudThrottlePolicy.Alert(1,"ignored",2*SEC));
        assertEquals(new ActionBarDecision(true,"priority",ALERT),policy.evaluate(life,0,old));
        time.set(SEC-1);
        assertEquals(SKIPPED_UNCHANGED,policy.evaluate(life,19,latest).reason());
        time.incrementAndGet();
        assertEquals(new ActionBarDecision(true,"new",CHANGED),policy.evaluate(life,20,latest));
        assertEquals(new HudThrottlePolicy.Telemetry(4,1,0,1,1,0,1),policy.telemetry());
    }
}
