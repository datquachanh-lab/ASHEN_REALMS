package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import java.nio.file.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryFieldGuardianTest {
    @Test void oneSelectionFromAllFieldsAndWaitingPads(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        int count=0;
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            Path input=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(input,"world: "+world+"\nterrain: v4\n");
            var atlas=f==1?Valthera.load(input).atlas():HuntingAtlas.upper(f,dir);
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob());
            var road=GuardianRoad.match(f,atlas);
            var home=FarmRoad.network(f,atlas);
            var points=new ArrayList<HuntingAtlas.Site>();
            for(int i=0;i<6;i++)points.add(atlas.waypoint(i).orElseThrow());
            for(var arena:home.arenas().values())points.add(arena.arena.waiting());
            assertEquals(10,points.size());
            var portal=Arrays.stream(TowerPortal.Route.values()).filter(r->r.origin.world().equals(world)
                    && r.destinationFloor()==0).findFirst().orElseThrow().origin;
            for(var p:points)for(var pad:List.of(GuardianRoad.Pad.NORMAL,GuardianRoad.Pad.ENDLESS)){
                var walk=road.fromFields(home.home());
                double x=p.x()+.5,z=p.z()+.5;
                String ctx=world+" "+p+" "+pad;
                assertNotNull(guide.route(1,31,50,x,z),ctx);
                assertTrue(guide.guardianHint(x,z).startsWith("Qua thành"),ctx);
                boolean joined=false;
                for(int t=0;;t+=10){
                    assertTrue(t<30000,ctx);
                    var state=walk.sample(t,x,road.rally().y(),z,pad);
                    if(!walk.returning()&&!joined){
                        assertTrue(Math.hypot(x-atlas.city().x()-.5,z-atlas.city().z()-.5)<=1.5,ctx);
                        joined=true;
                    }
                    if(state==GuardianRoad.State.ARRIVED)break;
                    assertEquals(GuardianRoad.State.WALK,state,ctx);
                    var target=walk.target().site();
                    double dx=target.x()+.5-x,dz=target.z()+.5-z;
                    double k=Math.min(1,2.1/Math.hypot(dx,dz));
                    for(int i=1;i<=10;i++)assertFalse(portal.inside(world,(int)Math.floor(x+dx*k*i/10),
                            portal.y(),(int)Math.floor(z+dz*k*i/10)),ctx);
                    x+=dx*k;z+=dz*k;
                }
                assertTrue(joined,ctx);
                assertEquals(road.rally().z(),(int)Math.floor(z));
                assertEquals(pad==GuardianRoad.Pad.ENDLESS,Math.floor(x)==road.rally().x());
                count++;
            }
            assertEquals(GuardianRoad.State.LOST,road.fromFields(home.home()).sample(0,-950,80,950));
        }
        assertEquals(140,count);
    }
}
