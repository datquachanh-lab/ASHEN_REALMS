package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import static org.junit.jupiter.api.Assertions.*;

class NexusReturnTest {
    @Test void sylvarisShortTurnRemainsVisible(){
        var town=TownWalk.toNexus(2,new HuntingAtlas.Site(0,70,0));
        double x=-59.49999999999999,z=73.50000000000887;
        var mark=town.next(x,z).site();
        assertEquals(-59,mark.x());
        assertEquals(73,mark.z());
        double gap=Math.hypot(mark.x()+.5-x,mark.z()+.5-z);
        assertTrue(gap<1);
        assertEquals(1,HuntDirectory.particleCount(gap,8));
        assertEquals(1,HuntDirectory.particleCount(.45,8));
        assertEquals(0,HuntDirectory.particleCount(0,8));
        assertEquals(0,HuntDirectory.particleCount(Double.NaN,8));
        assertEquals(2,HuntDirectory.particleCount(1,8));
        assertEquals(8,HuntDirectory.particleCount(12,8));
        assertEquals(24,HuntDirectory.particleCount(12,24));
    }
    @Test void portals(){
        assertNull(TowerPortal.returnFor(null));
        assertNull(TowerPortal.returnFor("other"));
        assertNull(TowerPortal.returnFor(TowerPortal.HUB));
        assertSame(TowerPortal.Route.ETERNAL_HOME,TowerPortal.returnFor(TowerPortal.FINALE));
        for(String world:TowerPortal.FLOORS){
            var route=TowerPortal.returnFor(world);
            assertEquals(world,route.origin.world());
            assertEquals(TowerPortal.HOME,route.destination(null));
            assertEquals(route,TowerPortal.route(world,route.origin.x(),route.origin.y(),route.origin.z()));
        }
    }
    @Test void invalidTown(){
        assertNull(TownWalk.toNexus(0,null));
        assertNull(TownWalk.toNexus(8,null));
        assertNull(TownWalk.toNexus(1,new HuntingAtlas.Site(95,65,175)));
    }
    @Test void stopShortOfAllSevenGateTriggers(@TempDir Path dir)throws Exception{
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml"),"world: "+world+"\nterrain: v4\n");
        }
        var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        var book=TowerBestiary.load();
        int count=0;
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            UpperHunts u=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var atlas=f==1?rules.atlas():u.atlas();
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),f==1?rules.quests():u.quests(),rules,u);
            var town=atlas.city();
            var gate=TowerPortal.returnFor(world).origin;
            var goal=TownWalk.toNexus(f,town);
            assertEquals(gate.z()-3,goal.end.z());
            assertEquals(gate.x(),goal.end.x());
            assertNull(guide.toNexus(0,town.x(),town.z()));
            assertNull(guide.toNexus(1,Double.NaN,town.z()));
            var trail=guide.toNexus(1,town.x(),town.z());
            assertTrue(trail.toNexus());
            assertFalse(trail.sameDestination(guide.toNexus(2,town.x(),town.z())));
            assertFalse(trail.sameDestination(guide.route(1,39,1,town.x(),town.z())));
            var guardian=GuardianRoad.match(f,atlas);
            var home=FarmRoad.network(f,atlas).home();
            for(int i=-1;i<6;i++){
                var from=i==-1?town:atlas.gate(i);
                double x=from.x()+.5,z=from.z()+.5;
                assertTrue(trail.sameDestination(guide.toNexus(1,x,z)));
                var walk=guardian.new Follow(home,goal);
                for(int tick=0;;tick+=10){
                    String detail=world+" "+i+" "+x+" "+z;
                    assertTrue(tick<20000,detail);
                    var state=walk.sample(tick,x,town.y(),z);
                    if(state==GuardianRoad.State.ARRIVED)break;
                    assertEquals(GuardianRoad.State.WALK,state,detail);
                    var to=walk.target().site();
                    double dx=to.x()+.5-x,dz=to.z()+.5-z;
                    double gap=Math.hypot(dx,dz);
                    int lights=HuntDirectory.particleCount(gap,8);
                    assertTrue(lights>0,detail);
                    double scale=lights==1?1:Math.min(lights,4)*.5/gap;
                    for(int j=1;j<=10;j++)assertFalse(gate.inside(world,(int)Math.floor(x+dx*scale*j/10),
                            town.y(),(int)Math.floor(z+dz*scale*j/10)),detail);
                    x+=dx*scale;z+=dz*scale;
                }
                assertTrue(Math.hypot(x-goal.end.x()-.5,z-goal.end.z()-.5)<=1.5);
                count++;
            }
        }
        assertEquals(49,count);
    }
}
