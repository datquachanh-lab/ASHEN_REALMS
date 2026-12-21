package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import java.nio.file.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static com.ashenrealms.rpg.gui.GuardianRoad.Pad.*;
import static com.ashenrealms.rpg.gui.GuardianRoad.State.*;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryPadTest {
    @Test void firstEndlessVisitorCanFindCenterWithoutQueue(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            Path input=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(input,"world: "+world+"\nterrain: v4\n");
            var atlas=f==1?Valthera.load(input).atlas():HuntingAtlas.upper(f,dir);
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob());
            var r=GuardianRoad.match(f,atlas).rally();
            double x=r.x()+.5,z=r.z()+.5;
            var normal=guide.route(1,31,atlas.minLevel(),x,z);
            var endless=guide.endlessRoute(1);
            assertFalse(normal.sameDestination(endless));
            assertTrue(endless.sameDestination(guide.endlessRoute(1)));
            assertFalse(endless.sameDestination(guide.endlessRoute(2)));
            assertEquals(WALK,normal.sample(0,x,r.y(),z,false));
            assertEquals(ARRIVED,endless.sample(0,x,r.y(),z,false));
            assertEquals(ARRIVED,guide.route(1,31,atlas.minLevel(),x,z).sample(0,x,r.y(),z,true));
            for(int dx:new int[]{-2,-1,1,2}){
                assertEquals(WALK,guide.endlessRoute(1).sample(0,x+dx,r.y(),z,false));
                assertEquals(ARRIVED,guide.route(1,31,atlas.minLevel(),x,z).sample(0,x+dx,r.y(),z,false));
            }
        }
    }
    @Test void fiveCellsOnEveryFloorAndQueueChanges(@TempDir Path dir)throws Exception{
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            Path input=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(input,"world: "+world+"\nterrain: v4\n");
            var road=GuardianRoad.match(f,f==1?Valthera.load(input).atlas():HuntingAtlas.upper(f,dir));
            var r=road.rally();
            double x=r.x()+.5,z=r.z()+.5;
            for(int offset=-2;offset<=2;offset++){
                for(var mode:java.util.List.of(NORMAL,ENDLESS)){
                    var walk=road.new Follow();
                    var state=walk.sample(0,x+offset,r.y(),z,mode);
                    assertEquals((offset==0)==(mode==ENDLESS)?ARRIVED:WALK,state);
                    var target=walk.target().site();
                    assertEquals(mode==ENDLESS?0:offset==0?2:offset,target.x()-r.x());
                    assertEquals(r.z(),target.z());
                    assertEquals(HEIGHT,road.new Follow().sample(0,target.x()+.5,r.y()+1,z,mode));
                    assertEquals(WALK,road.new Follow().sample(0,target.x()+.5,r.y(),z-1,mode));
                }
            }
            var walk=road.new Follow();
            assertEquals(WALK,walk.sample(0,x-1,r.y(),z-3,NORMAL));
            assertEquals(r.x()-2,walk.target().site().x());
            assertEquals(WALK,walk.sample(10,x-2,r.y(),z,ENDLESS));
            assertEquals(r,walk.target().site());
            assertEquals(WALK,walk.sample(20,x,r.y(),z,NORMAL));
            assertEquals(ARRIVED,walk.sample(30,x+1,r.y(),z,NORMAL));
        }
    }
}
