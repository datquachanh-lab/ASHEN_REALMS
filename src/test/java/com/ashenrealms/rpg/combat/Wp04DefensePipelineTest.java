package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.stats.DamageCalculator;
import com.ashenrealms.rpg.stats.DamageInput;
import com.ashenrealms.rpg.stats.DamageType;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

class Wp04DefensePipelineTest {
    @Test
    void calculatedHitSpendsOnlyUnshieldedHpAndAlwaysReachesPoise() {
        var calculator = new DamageCalculator();
        var damage = new DamageInput(DamageType.TRUE, new DamageInput.Power(10, 0, 1),
                new DamageInput.Armor(0, 0, 0, 0), new DamageInput.Element(0, 0),
                DamageInput.Critical.disabled(), List.of(), List.of(), false, false, false);
        for (int shield : new int[]{15, 3}) {
            var key = new SessionKey(UUID.randomUUID(), 1);
            var shields = new ShieldManager();
            var poise = new PoiseManager();
            var hpPool = new Wp04PoiseTest.Pool(100, 9);
            var poisePool = new Wp04PoiseTest.Pool(100, 17);
            shields.grant(key, new ShieldGrant("ward", shield, 100), hpPool.max, 0);
            double hit = calculator.calculate(damage, 0).finalDamage();
            assertEquals(10, hit);
            var absorption = shields.absorb(key, hit, 1);
            var hpLoss = hpPool.spend(absorption.remaining());
            boolean covered = shield >= hit;
            assertEquals(covered, absorption.absorbedAll());
            assertEquals(covered ? 0 : 7, hpLoss.applied());
            assertEquals(covered ? 9 : 2, hpPool.current);
            var input = new PoiseInput(40, 1, absorption.absorbedAll(), false, TargetKind.PLAYER, false);
            var impact = poise.evaluate(key, input, 1);
            assertEquals(covered ? 20 : 40, impact.damage());
            var result = poise.onPoiseApplied(key, poisePool.spend(impact.damage()), 1);
            assertTrue(result.started());
            assertEquals(0, poisePool.current);
            assertEquals(100, poisePool.max);
        }
    }
}
