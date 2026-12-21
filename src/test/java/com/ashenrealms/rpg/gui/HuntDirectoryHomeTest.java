package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryHomeTest {
    @Test void returnFromHuntingGroundsAndAllWaitingPads(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        int walks=0;
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            var path=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(path,"world: "+world+"\nterrain: v4\n");
            var atlas=f==1?Valthera.load(path).atlas():HuntingAtlas.upper(f,dir);
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob());
            var network=FarmRoad.network(f,atlas);
            var road=GuardianRoad.match(f,atlas);
            var gate=java.util.Arrays.stream(TowerPortal.Route.values()).filter(r->r.origin.world().equals(world)
                    && r.destinationFloor()==0).findFirst().orElseThrow().origin;
            for(var area:atlas.territories()){
                var exit=network.arenas().get(area.mob()).arena.waiting();
                var center=area.center();
                walkHome(guide,network.home(),road,gate,exit.x()+.5,exit.z()+.5);
                walkHome(guide,network.home(),road,gate,center.x()+.5,center.z()+.5);
                double farX=2*center.x()-exit.x()+.5,farZ=2*center.z()-exit.z()+.5;
                assertNull(guide.route(1,40,1,farX,farZ),area.mob());
                walks+=2;
            }
            for(int i=0;i<6;i++){
                var center=atlas.waypoint(i).orElseThrow();
                int samples=0;
                for(int a=0;a<16;a++){
                    double x=center.x()+.5+26*Math.cos(a*Math.PI/8),z=center.z()+.5+26*Math.sin(a*Math.PI/8);
                    if(atlas.zone(x,z)!=atlas.zones().get(i))continue;
                    if(network.fields().getFirst().next(x,z)!=null)continue;
                    assertNull(guide.route(1,40,1,Double.NaN,z));
                    walkHome(guide,network.home(),road,gate,x,z);
                    if(++samples==4)break;
                }
                assertEquals(4,samples,world+" "+i);
                walks+=samples;
            }
        }
        assertEquals(224,walks);
    }
    private void walkHome(HuntDirectory guide,FarmRoad home,GuardianRoad road,TowerPortal.Arch gate,double x,double z){
        String info=gate.world()+" "+x+" "+z;
        assertNotNull(guide.route(1,40,1,x,z),info);
        var walk=road.new Follow(home);
        for(int tick=0;;tick+=10){
            assertTrue(tick<20000,info);
            var state=walk.sample(tick,x,0,z);
            if(state==GuardianRoad.State.ARRIVED)break;
            assertEquals(GuardianRoad.State.WALK,state,info);
            var target=walk.target().site();
            double dx=target.x()+.5-x,dz=target.z()+.5-z;
            double scale=Math.min(1,2.1/Math.hypot(dx,dz));
            for(int j=1;j<=10;j++)assertFalse(gate.inside(gate.world(),(int)Math.floor(x+dx*scale*j/10),gate.y(),
                    (int)Math.floor(z+dz*scale*j/10)),info);
            x+=dx*scale;z+=dz*scale;
        }
        assertTrue(Math.hypot(x-home.gate.x()-.5,z-home.gate.z()-.5)<=1.5,info);
    }
    @Test void lightsLeadHomeWithoutCrossingReturnGate(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        var classic=HuntingAtlas.load();
        int walks=0;
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            var path=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(path,"world: "+world+"\nterrain: v4\n");
            var atlas=f==1?Valthera.load(path).atlas():HuntingAtlas.upper(f,dir);
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob());
            assertFalse(new HuntDirectory(world,classic.get(f),id->book.require(world,id).mob()).pointsTo(40));
            assertTrue(guide.pointsTo(40));
            var home=FarmRoad.network(f,atlas).home();
            var gate=java.util.Arrays.stream(TowerPortal.Route.values()).filter(r->r.origin.world().equals(world)
                    && r.destinationFloor()==0).findFirst().orElseThrow().origin;
            assertNull(guide.route(1,40,1,-999,999));
            assertNull(guide.route(1,40,1,home.gate.x()+.5,home.gate.z()+.5));
            for(int i=0;i<6;i++){
                var pos=atlas.waypoint(i).orElseThrow();
                double x=pos.x()+.5,z=pos.z()+.5;
                var trail=guide.route(1,40,1,x,z);
                assertEquals("trung tâm thành",trail.destination());
                assertTrue(trail.sameDestination(guide.route(1,40,1,x,z)));
                assertFalse(trail.sameDestination(guide.route(2,40,1,x,z)));
                var road=GuardianRoad.match(f,atlas);
                var lost=road.new Follow(home);
                assertEquals(GuardianRoad.State.WALK,lost.sample(0,x,0,z));
                assertEquals(GuardianRoad.State.WAIT,lost.sample(10,-999,0,999));
                assertEquals(GuardianRoad.State.LOST,lost.sample(110,-999,0,999));
                var walk=road.new Follow(home);
                for(int t=0;;t+=10){
                    assertTrue(t<20000,world+" field "+i);
                    var state=walk.sample(t,x,0,z);
                    if(state==GuardianRoad.State.ARRIVED)break;
                    assertEquals(GuardianRoad.State.WALK,state);
                    var target=walk.target().site();
                    double dx=target.x()+.5-x,dz=target.z()+.5-z;
                    double k=Math.min(1,2.1/Math.hypot(dx,dz));
                    for(int j=1;j<=10;j++)assertFalse(gate.inside(world,(int)Math.floor(x+dx*k*j/10),gate.y(),
                            (int)Math.floor(z+dz*k*j/10)),world+" field "+i);
                    x+=dx*k;z+=dz*k;
                }
                assertTrue(Math.hypot(x-home.gate.x()-.5,z-home.gate.z()-.5)<=1.5);
                walks++;
            }
        }
        assertEquals(42,walks);
    }
}
