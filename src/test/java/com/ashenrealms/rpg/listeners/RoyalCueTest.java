package com.ashenrealms.rpg.listeners;

import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class RoyalCueTest {
    @Test void thirtyOneDistinctBoundedTrajectories() {
        Set<List<CastCue.Point>> unique=new HashSet<>();
        for(String id: "shield_bash heavy_strike iron_wall counter_stance unbreakable arcane_bolt flame_burst frost_nova arcane_shield meteor_fall precise_shot rapid_volley hunter_trap shadow_step rain_of_arrows healing_light sacred_shield purifying_wave guardian_bond divine_sanctuary human_resolve elven_focus mountain_stance dragon_roar predator_instinct veil_of_shadow celestial_blessing basic_arcanist basic_vanguard basic_warden basic_ranger".split(" ")) {
            List<CastCue.Point> points=new ArrayList<>();
            for(int f=0;f<=4;f++) for(int i=f%2;i<12;i+=2) {
                var p=CastCue.frame(id,i,f*.25);
                assertTrue(p.up()>0 && p.up()<3 && Math.hypot(p.side(),p.forward())<4,id);
                points.add(p);
            }
            assertTrue(unique.add(points),id);
        }
        assertEquals(31,unique.size());
    }
}
