package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class NativeBashTest extends PaperBridgeHarness {
    private Runnable confirm;
    @Override public void watchBash(CombatTarget.NonPlayerTarget mob,Runnable onInterrupt) {
        assertEquals(events.getLast().targetId(),mob.id());
        confirm=onInterrupt;
    }
    private double reduction() { return bridge.casts().executor().poiseReduction(caster.id()); }
    private void hit() {
        targetMob();
        cast(caster,"shield_bash");
        assertNotNull(confirm);
        assertFalse(events.getLast().castInterrupted());
        assertEquals(0,reduction());
    }
    @Test void delayedCancellationAwardsOneStackWithoutReplayingDamage() {
        hit();
        confirm.run();
        confirm.run();
        assertEquals(.04,reduction(),1e-9);
        assertEquals(1,events.size());
    }
    @Test void noRewardAfterSessionClear() {
        hit();
        bridge.clearSession(caster);
        confirm.run();
        assertEquals(0,reduction());
    }
    @Test void noRewardOnLateReturn() {
        hit();
        lives.remove(caster.id());
        confirm.run();
        lives.put(caster.id(),caster);
        confirm.run();
        assertEquals(0,reduction());
    }
    @Test void heavyStrikeCannotClaim() {
        targetMob();
        cast(caster,"shield_bash");
        assertNotNull(confirm);
        confirm=null;
        cast(defender,"heavy_strike");
        assertNull(confirm);
    }
}
