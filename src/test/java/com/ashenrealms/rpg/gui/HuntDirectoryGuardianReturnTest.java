package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryGuardianReturnTest {
    @Test void gatekeeperFromGuardian(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            var path=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(path,"world: "+world+"\nterrain: v4\n");
            var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
            UpperHunts u=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var atlas=f==1?rules.atlas():u.atlas();
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),f==1?rules.quests():u.quests(),rules,u);
            var road=GuardianRoad.match(f,atlas);
            var home=FarmRoad.network(f,atlas).home();
            var service=TownWalk.forCity(f,atlas.city(),f==1?rules.residents():u.givers()).get(41);
            var gate=java.util.Arrays.stream(TowerPortal.Route.values()).filter(r->r.origin.world().equals(world)
                    && r.destinationFloor()==0).findFirst().orElseThrow().origin;
            var start=atlas.arena();
            var points=new java.util.ArrayList<java.util.List<Integer>>();
            points.add(java.util.List.of(start.x(),start.z()));
            double x=start.x()+.5,z=start.z()+.5;
            assertEquals(service.name,guide.route(1,41,1,x,z).destination());
            var walk=road.new Follow(home,service);
            for(int tick=0;;tick+=10){
                assertTrue(tick<20000,world);
                var state=walk.sample(tick,x,atlas.city().y(),z,GuardianRoad.Pad.NORMAL);
                if(state==GuardianRoad.State.ARRIVED)break;
                assertEquals(GuardianRoad.State.WALK,state,world);
                var target=walk.target().site();
                double dx=target.x()+.5-x,dz=target.z()+.5-z;
                double scale=Math.min(1,2.1/Math.hypot(dx,dz));
                for(int j=1;j<=10;j++)assertFalse(gate.inside(world,(int)Math.floor(x+dx*scale*j/10),
                        gate.y(),(int)Math.floor(z+dz*scale*j/10)),world);
                x+=dx*scale;z+=dz*scale;
                var pair=java.util.List.of((int)Math.floor(x),(int)Math.floor(z));
                if(!points.getLast().equals(pair))points.add(pair);
            }
            assertTrue(Math.hypot(x-service.end.x()-.5,z-service.end.z()-.5)<=1.5,world);
            if(Boolean.getBoolean("ashen.trace.walk"))System.out.println("gatekeeper-path "+world+" "+points);
        }
    }
    @Test void homeFromTheBossAndAllFivePads(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        int trips=0;
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            var path=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(path,"world: "+world+"\nterrain: v4\n");
            var atlas=f==1?Valthera.load(path).atlas():HuntingAtlas.upper(f,dir);
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob());
            var road=GuardianRoad.match(f,atlas);
            var home=FarmRoad.network(f,atlas).home();
            var gate=java.util.Arrays.stream(TowerPortal.Route.values()).filter(r->r.origin.world().equals(world)
                    && r.destinationFloor()==0).findFirst().orElseThrow().origin;
            for(double speed:new double[]{1,2.1,2.8})for(int i=-2;i<=3;i++){
                var start=i==3?atlas.arena():road.rally();
                double x=start.x()+.5+(i==3?0:i),z=start.z()+.5;
                String info=world+" start "+i+" speed "+speed;
                assertNotNull(guide.route(1,40,1,x,z),info);
                var walk=road.new Follow(home);
                for(int tick=0;;tick+=10){
                    if(tick>20000)fail(info+" stuck "+x+","+z+" -> "+walk.target());
                    var state=walk.sample(tick,x,0,z,GuardianRoad.Pad.NORMAL);
                    if(state==GuardianRoad.State.ARRIVED)break;
                    assertEquals(GuardianRoad.State.WALK,state,info);
                    var target=walk.target().site();
                    double dx=target.x()+.5-x,dz=target.z()+.5-z;
                    double scale=Math.min(1,speed/Math.hypot(dx,dz));
                    for(int j=1;j<=10;j++)assertFalse(gate.inside(world,(int)Math.floor(x+dx*scale*j/10),
                            gate.y(),(int)Math.floor(z+dz*scale*j/10)),info);
                    x+=dx*scale;z+=dz*scale;
                }
                assertTrue(Math.hypot(x-atlas.city().x()-.5,z-atlas.city().z()-.5)<=1.5,info);
                trips++;
            }
        }
        assertEquals(126,trips);
    }
}
