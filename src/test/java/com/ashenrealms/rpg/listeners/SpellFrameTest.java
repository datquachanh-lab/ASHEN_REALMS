package com.ashenrealms.rpg.listeners;

import org.joml.Vector3f;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class SpellFrameTest {
    @Test void arcExpandsThenBreaksUpAndFlameTipsRise() {
        for (String id:List.of("basic_vanguard","heavy_strike")) {
            var early=SpellFrame.of(id,0);
            var middle=SpellFrame.of(id,.4);
            var late=SpellFrame.of(id,.8);
            assertTrue(middle.get(9).width()>early.get(9).width()*3);
            assertTrue(middle.get(9).width()>late.get(9).width()*3);
            assertTrue(middle.get(8).width()>late.get(8).width());
            assertTrue(middle.get(8).width()>middle.get(0).width());
        }
        for(int i=3;i<20;i+=4)
            assertTrue(SpellFrame.of("flame_burst",.8).get(i).b().y()>SpellFrame.of("flame_burst",.4).get(i).b().y());
        assertTrue(SpellFrame.envelope(1)<.07);
    }
    static final String[] IDS=("basic_vanguard shield_bash heavy_strike iron_wall counter_stance unbreakable "
        +"basic_arcanist arcane_bolt flame_burst frost_nova arcane_shield meteor_fall "
        +"basic_ranger precise_shot rapid_volley hunter_trap shadow_step rain_of_arrows "
        +"basic_warden healing_light sacred_shield purifying_wave guardian_bond divine_sanctuary").split(" ");

    @Test void everyFrameHasStablePartsAndDistinctMotion() {
        var signatures=new HashSet<List<SpellFrame.Stroke>>();
        for(String id:IDS) {
            var start=SpellFrame.of(id,0);
            assertTrue(start.size()>=4 && start.size()<=22,id);
            assertTrue(signatures.add(SpellFrame.of(id,.4)),id);
            for(int age=0;age<=10;age++) {
                var frame=SpellFrame.of(id,age*.1);
                assertEquals(start.size(),frame.size());
                for(int i=0;i<frame.size();i++) {
                    var line=frame.get(i);
                    assertEquals(start.get(i).hue(),line.hue());
                    assertTrue(line.width()>0 && line.width()<.2);
                    for(var p:List.of(line.a(),line.b())) {
                        assertTrue(p.y()>0 && p.y()<6 && Math.hypot(p.x(),p.z())<5,id);
                    }
                }
            }
        }
        assertTrue(SpellFrame.of("unknown",0).isEmpty());
        assertEquals(24,signatures.size());
    }

    @Test void displayEndpointsTrackYawAndOffsetWithoutSingularities() {
        for(String id:IDS) for(double yaw:new double[]{0,Math.PI/2,-Math.PI/2,Math.PI,.73})
            for(int i=0;i<=10;i++) for(var s:SpellFrame.of(id,i*.1)) {
                var matrix=SpellDisplays.transform(s,yaw);
                assertTrue(matrix.determinant()>0,id);
                for(int end=0;end<=1;end++) {
                    var p=end==0?s.a():s.b();
                    var actual=matrix.transformPosition(new Vector3f(.5f,.5f,end));
                    assertEquals(p.x()*Math.cos(yaw)-p.z()*Math.sin(yaw),actual.x,1e-5);
                    assertEquals(p.y(),actual.y,1e-5);
                    assertEquals(p.x()*Math.sin(yaw)+p.z()*Math.cos(yaw),actual.z,1e-5);
                }
            }
    }
}
