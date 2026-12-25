package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import java.nio.file.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryFarmTest {
    @Test void fromCityAndBetweenFields(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        var classic=HuntingAtlas.load();
        int checked=0;
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            Path input=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(input,"world: "+world+"\nterrain: v4\n");
            var atlas=f==1?Valthera.load(input).atlas():HuntingAtlas.upper(f,dir);
            var guardian=GuardianRoad.match(f,atlas);
            var routes=FarmRoad.routes(f,atlas);
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob());
            assertEquals(6,routes.size());
            assertTrue(FarmRoad.routes(f,classic.get(f)).isEmpty());
            double cx=atlas.city().x()+.5,cz=atlas.city().z()+.5;
            int[] slots={10,11,12,14,15,16};
            assertNull(guide.route(1,22,0,cx,cz));
            assertNull(guide.route(1,28,1,cx,cz));
            for(var road:routes){
                int i=road.index,slot=slots[i],level=atlas.low(i);
                var trail=guide.route(1,slot,level,cx,cz);
                assertNotNull(trail);
                assertFalse(trail.sameDestination(guide.route(2,slot,level,cx,cz)));
                assertFalse(trail.sameDestination(guide.route(1,31,level,cx,cz)));
                assertFalse(trail.sameDestination(guide.route(1,slots[(i+1)%6],level,cx,cz)));
                assertEquals(guide.tip(cx,cz,level).index()==i,trail.sameDestination(guide.route(1,22,level,cx,cz)));
                assertTrue(trail.sameDestination(guide.route(1,slot,level,-950,950)));
                assertNull(guide.route(1,slot,level,road.gate.x()+.5,road.gate.z()+.5));
                assertNull(road.next(Double.NaN,cz));
                var walk=guardian.new Follow(road);
                assertEquals(GuardianRoad.State.WALK,walk.sample(0,cx,0,cz));
                assertEquals(GuardianRoad.State.WAIT,walk.sample(10,-950,0,950));
                assertEquals(GuardianRoad.State.LOST,walk.sample(110,-950,0,950));
                for(int start=-1;start<6;start++){
                    if(start==i)continue;
                    var site=start<0?atlas.city():atlas.waypoint(start).orElseThrow();
                    double x=site.x()+.5,z=site.z()+.5;
                    assertNotNull(guide.route(1,slot,level,x,z));
                    walk=guardian.new Follow(road);
                    int t=0;
                    while(true){
                        var state=walk.sample(t,x,83,z);
                        if(state==GuardianRoad.State.ARRIVED)break;
                        String info=f+" "+start+"->"+i+" at "+x+","+z;
                        assertEquals(GuardianRoad.State.WALK,state,info);
                        assertTrue(t<20000,info);
                        var target=walk.target().site();
                        double dx=target.x()+.5-x,dz=target.z()+.5-z;
                        double scale=Math.min(1,2.1/Math.hypot(dx,dz));
                        x+=dx*scale;z+=dz*scale;t+=10;
                    }
                    assertTrue(Math.hypot(x-road.gate.x()-.5,z-road.gate.z()-.5)<=1.5);
                    checked++;
                }
            }
        }
        assertEquals(252,checked);
    }
}
