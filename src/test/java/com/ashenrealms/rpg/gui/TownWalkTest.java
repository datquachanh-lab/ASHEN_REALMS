package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class TownWalkTest {
    @Test void sevenTownDirectoriesAndFieldReturn(@TempDir Path dir)throws Exception {
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml"),"world: "+world+"\nterrain: v4\n");
        }
        var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        var book=TowerBestiary.load();
        int routes=0;
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            UpperHunts u=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var atlas=f==1?rules.atlas():u.atlas();
            var menu=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),f==1?rules.quests():u.quests(),rules,u);
            var c=atlas.city();
            var towns=TownWalk.forCity(f,c,f==1?rules.residents():u.givers());
            assertEquals(f==1?Set.of(38,39,41,42,43):Set.of(38,39,41),towns.keySet());
            var guardian=GuardianRoad.match(f,atlas);
            var home=FarmRoad.network(f,atlas).home();
            var portal=Arrays.stream(TowerPortal.Route.values()).filter(r->r.origin.world().equals(world)
                    && r.destinationFloor()==0).findFirst().orElseThrow().origin;
            for(var entry:towns.entrySet()){
                var service=entry.getValue();
                int slot=entry.getKey();
                assertTrue(menu.pointsTo(slot));
                var first=menu.route(7,slot,1,c.x()+.5,c.z()+.5);
                assertEquals(service.name,first.destination());
                assertTrue(first.sameDestination(menu.route(7,slot,1,c.x()+.5,c.z()+.5)));
                assertFalse(first.sameDestination(menu.route(8,slot,1,c.x()+.5,c.z()+.5)));
                assertFalse(first.sameDestination(menu.route(7,slot==38?39:38,1,c.x()+.5,c.z()+.5)));
                assertNull(menu.route(7,slot,1,Double.NaN,0));
                assertNull(service.next(portal.x()+.5,portal.z()+.5));
                assertEquals(GuardianRoad.State.HEIGHT,guardian.new Follow(home,service)
                        .sample(0,c.x()+.5,c.y()+5,c.z()+.5));
                for(int i=-1;i<6;i++){
                    var from=i==-1?c:atlas.gate(i);
                    double x=from.x()+.5,z=from.z()+.5;
                    var start=menu.route(7,slot,1,x,z);
                    assertTrue(first.sameDestination(start),service.name+" "+from);
                    assertFalse(first.sameDestination(menu.route(7,40,1,x,z)));
                    var walk=guardian.new Follow(home,service);
                    for(int tick=0;;tick+=10){
                        String detail=world+" "+service.name+" "+x+" "+z;
                        assertTrue(tick<20000,detail);
                        var state=walk.sample(tick,x,c.y(),z);
                        if(state==GuardianRoad.State.ARRIVED)break;
                        assertEquals(GuardianRoad.State.WALK,state,detail);
                        var to=walk.target().site();
                        double dx=to.x()+.5-x,dz=to.z()+.5-z;
                        double scale=Math.min(1,2.1/Math.hypot(dx,dz));
                        for(int j=1;j<=10;j++)assertFalse(portal.inside(world,(int)Math.floor(x+dx*scale*j/10),
                                c.y(),(int)Math.floor(z+dz*scale*j/10)),detail);
                        x+=dx*scale;z+=dz*scale;
                    }
                    assertTrue(Math.hypot(x-service.end.x()-.5,z-service.end.z()-.5)<=1.5);
                    routes++;
                }
            }
        }
        assertEquals(161,routes);
    }
    @Test void invalidLayoutDoesNotPublishInventedDestinations(){
        var smith=new Valthera.Giver("npc_world_01_blacksmith","smith",115,66,172);
        assertTrue(TownWalk.forCity(1,new HuntingAtlas.Site(97,66,175),List.of(smith)).isEmpty());
        assertTrue(TownWalk.forCity(2,new HuntingAtlas.Site(0,70,0),List.of(smith)).isEmpty());
        var blocked=new Valthera.Giver(smith.id(),"smith",95,66,212);
        assertTrue(TownWalk.forCity(1,new HuntingAtlas.Site(95,66,175),List.of(blocked)).isEmpty());
    }
}
