package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.TowerPortal;
import org.junit.jupiter.api.Test;
import java.util.*;
import static com.ashenrealms.rpg.gui.NexusWalk.*;
import static com.ashenrealms.rpg.world.TowerPortal.Route.*;
import static org.junit.jupiter.api.Assertions.*;

class NexusFinaleTest {
    @Test void arrivalAndReturnBelongToDifferentWorlds(){
        var walk=fromFinale(41,123);
        assertEquals(41,walk.generation);
        assertSame(TowerPortal.returnFor(TowerPortal.FINALE),walk.route);
        assertSame(ETERNAL_HOME,walk.route);
        assertEquals(TowerPortal.FINALE,walk.route.origin.world());
        assertTrue(next(walk.route,0,0)>=0);
        assertEquals(-1,next(DAWNWATCH_HOME,0,0));
        assertEquals(-1,next(ETERNAL_HOME,0,61));
        assertEquals(-1,next(ETERNAL_HOME,Integer.MIN_VALUE,0));
        assertEquals(-1,next(ETERNAL_HOME,0,24));
        assertEquals(key(0,21),next(ETERNAL_HOME,0,21));
        assertEquals(key(0,-47),next(ETERNAL,0,-47));
    }

    @Test void everyGuidedTileHasAWalkableLineToTheWaitingMark() throws Exception {
        List<String> lines;
        try(var in=NexusWalk.class.getResourceAsStream("/config/eternal_walk_v5.txt")){
            assertNotNull(in);
            lines=new String(in.readAllBytes(),java.nio.charset.StandardCharsets.UTF_8).lines().toList();
        }
        int count=0;
        Set<Integer> safe=new HashSet<>();
        safe.add(key(0,21));
        for(int i=0;i<W*W;i++){
            if(next(ETERNAL_HOME,x(i),z(i))<0)continue;
            count++;
            var seen=new HashSet<Integer>();
            int k=i;
            while(!safe.contains(k)){
                assertTrue(seen.add(k),"cycle "+k);
                int target=next(ETERNAL_HOME,x(k),z(k));
                assertTrue(target>=0);
                int dx=x(target)-x(k),dz=z(target)-z(k);
                int length=Math.abs(dx)+Math.abs(dz);
                assertTrue((dx==0 || dz==0) && length>0 && length<=6);
                for(int n=0;n<=length;n++){
                    int a=x(k)+n*Integer.signum(dx),b=z(k)+n*Integer.signum(dz);
                    assertEquals('.',lines.get(b+R).charAt(a+R));
                    assertTrue(Math.abs(a)>2 || Math.abs(b-24)>2);
                }
                k=target;
            }
            safe.addAll(seen);
        }
        assertTrue(count>12000,"connected tiles "+count);
        assertEquals(count,safe.size());
    }
}
