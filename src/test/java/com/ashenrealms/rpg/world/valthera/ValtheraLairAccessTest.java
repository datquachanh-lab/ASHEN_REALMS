package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.valthera.ValtheraLairs.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraLairAccessTest {
    @Test void openArenaStaysActiveUntilLastEligibleHunterLeaves()throws Exception{
        var rules=Valthera.load();
        for(var site:rules.lairs()){
            var clock=new ValtheraPresence();
            String mob=site.mob();
            int slot=BossFragments.index(1,mob);
            var near=new Viewer(new Valthera.Point(site.x()+31,site.z()),site.y(),true);
            var owner=new Visitor(near,mob,Set.of(slot)).forBoss(1,mob);
            var mate=new Visitor(near,mob,Set.of(0,slot%4+1)).forBoss(1,mob);
            assertTrue(mate.admitted());
            assertTrue(ValtheraLairs.admits(rules,site.center(),site.y(),List.of(mate)));
            assertTrue(ValtheraLairs.admits(rules,site.center(),site.y(),List.of(mate,owner)));
            assertFalse(clock.expired(1,rules,site.center(),List.of(owner,mate)));
            assertFalse(clock.expired(2,rules,site.center(),List.of(mate)));
            assertFalse(clock.expired(2+rules.idleTicks(),rules,site.center(),List.of(mate)));
            int vacant=3+rules.idleTicks();
            assertFalse(clock.expired(vacant,rules,site.center(),List.of()));
            assertTrue(clock.expired(vacant+rules.idleTicks(),rules,site.center(),List.of()));
            var visitor=new Visitor(new Viewer(site.center(),site.y(),true),mob,Set.of()).forBoss(1,mob);
            assertFalse(ValtheraLairs.admits(rules,site.center(),site.y(),List.of(owner,visitor)));
        }
    }
    @Test void adjacentArenaAndPendingCharacterNeverCount(){
        var p=new Valthera.Point(100,200);
        for(int f=1;f<=7;f++)for(int i=1;i<=4;i++){
            var mob=BossFragments.mob(f,i);
            assertTrue(new Visitor(new Viewer(p,70,true),mob,Set.of()).forBoss(f,mob).admitted());
            assertFalse(new Visitor(new Viewer(p,70,true),BossFragments.mob(f,i%4+1),Set.of(i)).forBoss(f,mob).admitted());
            assertFalse(new Visitor(new Viewer(p,70,true),null,Set.of(i)).forBoss(f,mob).admitted());
            assertFalse(new Visitor(new Viewer(p,70,false),mob,Set.of(i)).forBoss(f,mob).admitted());
        }
    }
}
