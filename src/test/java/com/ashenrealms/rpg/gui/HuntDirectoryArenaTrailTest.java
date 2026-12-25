package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import com.ashenrealms.rpg.gui.HuntDirectory.Camp;
import java.nio.file.*;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryArenaTrailTest {
    @Test void fromCityAndFieldsToEveryStand(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        int checked=0;
        for(int floor=1;floor<=7;floor++){
            String world=TowerPortal.FLOORS.get(floor-1);
            Path input=dir.resolve(floor==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(input,"world: "+world+"\nterrain: v4\n");
            var atlas=floor==1?Valthera.load(input).atlas():HuntingAtlas.upper(floor,dir);
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob());
            var guardian=GuardianRoad.match(floor,atlas);
            var network=FarmRoad.network(floor,atlas);
            assertEquals(4,network.arenas().size());
            assertTrue(network.fields().stream().allMatch(r->r.arena==null));
            double cx=atlas.city().x()+.5,cz=atlas.city().z()+.5;
            for(var area:atlas.territories()){
                int slot=guide.targets().entrySet().stream().filter(e->e.getValue().region()==area).findFirst().orElseThrow().getKey();
                var road=network.arenas().get(area.mob());
                var end=road.arena.waiting();
                int y=end.y();
                for(var invalid:new Camp[]{new Camp(false,-1,y,31),new Camp(false,0,y+1,31),new Camp(false,0,y,30)})
                    assertNull(guide.route(1,slot,1,cx,cz,Map.of(area.mob(),invalid)));
                assertNull(guide.route(1,slot,1,cx,cz));
                var ready=Map.of(area.mob(),new Camp(false,0,y,31));
                var live=Map.of(area.mob(),new Camp(true,0,y,31));
                var cool=Map.of(area.mob(),new Camp(false,300,y,31));
                var trail=guide.route(1,slot,1,cx,cz,ready);
                assertNotNull(trail);
                assertTrue(trail.sameDestination(guide.route(1,slot,1,cx,cz,cool)));
                assertTrue(trail.sameDestination(guide.route(1,slot,1,cx,cz,live)));
                assertFalse(trail.sameDestination(guide.route(2,slot,1,cx,cz,live)));
                assertNull(guide.route(1,slot,1,end.x()+.5,end.z()+.5,ready));
                assertNull(guide.route(1,slot,1,area.center().x()+.5,area.center().z()+.5,live));
                assertTrue(trail.sameDestination(guide.route(1,slot,1,-950,950,ready)));
                assertEquals(GuardianRoad.State.HEIGHT,guardian.new Follow(road).sample(0,end.x()+.5,y+3,end.z()+.5));
                for(int start=-1;start<6;start++){
                    var p=start<0?atlas.city():atlas.waypoint(start).orElseThrow();
                    for(double step:new double[]{1,2,2.8}){
                        double x=p.x()+.5,z=p.z()+.5;
                        assertTrue(trail.sameDestination(guide.route(1,slot,1,x,z,ready)));
                        var walk=guardian.new Follow(road);
                        for(int tick=0;;tick+=10){
                            var state=walk.sample(tick,x,y,z);
                            if(state==GuardianRoad.State.ARRIVED)break;
                            String trace=area.mob()+" "+start+" "+step+" "+x+" "+z;
                            assertEquals(GuardianRoad.State.WALK,state,trace);
                            assertTrue(tick<35000,trace);
                            var mark=walk.target().site();
                            double dx=mark.x()+.5-x,dz=mark.z()+.5-z;
                            double scale=Math.min(1,step/Math.hypot(dx,dz));
                            x+=scale*dx;z+=scale*dz;
                            var territory=atlas.territory(x,z);
                            if(territory!=null)assertSame(area,territory,trace);
                        }
                        assertTrue(Math.hypot(x-end.x()-.5,z-end.z()-.5)<=1.5);
                        checked++;
                    }
                }
            }
        }
        assertEquals(588,checked);
    }
}
