package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import com.ashenrealms.rpg.world.valthera.AetherionTrial.Phase;
import com.ashenrealms.rpg.world.valthera.AetherionArena.*;
import java.util.*;
import java.nio.file.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.world.valthera.AetherionArena.*;

class AetherionArenaTest {
    private final UUID world=UUID.randomUUID();
    private Member member(int i){
        return new Member(new Life(new SessionKey(new UUID(0,i),1),1,world),1,50);
    }
    private Point at(double x,double z){return new Point(CENTER.x()+x,CENTER.z()+z);}
    @Test void separatesPortalAndCouncilFromPlayableDisk()throws Exception{
        var grid=Files.readAllLines(Path.of("src/main/resources/config/eternal_walk_v5.txt"));
        int checked=0;
        for(int x=-60;x<=60;x++)for(int z=-60;z<=60;z++){
            if(!inside(AetherionTrial.WORLD,x+.5,100,z+.5))continue;
            assertEquals('.',grid.get(z+60).charAt(x+60));
            checked++;
        }
        assertEquals(613,checked);
        for(int z:new int[]{0,24,-12})assertFalse(inside(AetherionTrial.WORLD,.5,100,z+.5));
        assertFalse(inside("world_nexus",.5,100,-33.5));
        assertFalse(inside(AetherionTrial.WORLD,.5,104,-33.5));
        assertFalse(inside(AetherionTrial.WORLD,.5,99,-33.5));
    }
    @Test void targetLocksAtWarningAndVictimsResolveOnceAtImpact(){
        var a=member(1);
        var b=member(2);
        var clock=new Clock();
        var original=Map.of(a,at(-8,0),b,at(8,0));
        var moved=Map.of(a,at(8,0),b,at(-8,0));
        assertNull(clock.step(0,Phase.SEALS,original).cue());
        var cue=clock.step(20,Phase.SEALS,original).cue();
        assertEquals(at(-8,0),cue.target());
        assertEquals(cue,clock.step(25,Phase.SEALS,moved).cue());
        assertEquals(List.of(b),clock.step(56,Phase.SEALS,moved).victims());
        assertFalse(clock.step(56,Phase.SEALS,moved).impact());
        assertFalse(clock.step(55,Phase.SEALS,moved).impact());
        assertEquals(at(8,0),clock.step(100,Phase.SEALS,original).cue().target());
    }
    @Test void warningsBoundedAndInsideHarmfulArea(){
        for(var move:Move.values())for(var target:List.of(CENTER,at(14,0),at(-8,9),at(0,-14))){
            var cast=new Cast(move,target,0);
            var dots=cast.dots();
            assertTrue(dots.size()>=12 && dots.size()<=120);
            assertTrue(dots.stream().allMatch(cast::covers));
            assertFalse(cast.covers(at(15,0)));
        }
        var cross=new Cast(Move.CROSS,at(5,5),1);
        assertTrue(cross.covers(at(7,-7)));
        assertTrue(cross.covers(at(-7,-7)));
        assertFalse(cross.covers(at(8,0)));
    }
    @Test void coreAlternatesAndLongPauseDoesNotBurst(){
        var a=member(1);
        var b=member(2);
        var clock=new Clock();
        var party=Map.of(a,CENTER,b,at(9,0));
        clock.step(1,Phase.CORE,party);
        assertEquals(Move.PULSE,clock.step(21,Phase.CORE,party).cue().move());
        assertEquals(List.of(a),clock.step(700,Phase.CORE,party).victims());
        assertNull(clock.step(721,Phase.CORE,party).cue());
        assertEquals(Move.ECLIPSE,clock.step(722,Phase.CORE,party).cue().move());
        assertEquals(List.of(b),clock.step(768,Phase.CORE,party).victims());
        assertNull(clock.step(990,Phase.DEFEATED,party).cue());
    }
}
