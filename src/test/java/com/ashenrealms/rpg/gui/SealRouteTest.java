package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Visit;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class SealRouteTest {
    @TempDir Path dir;
    private final ValtheraLoot.Result proof=new ValtheraLoot.Result(UUID.randomUUID(),false,Map.of(),0,0);
    private Visit state(int done,int level,boolean open,Map<String,Integer> counts,ValtheraLoot.Result receipt){
        return new Visit(done,null,counts,0,0,level,8,false,false,false,done>=4,open,List.of(),receipt);
    }
    private HuntDirectory guide(int floor)throws Exception{
        String name=TowerPortal.FLOORS.get(floor-1);
        var path=dir.resolve("valthera-layout.yml");
        Files.writeString(path,"world: floor_01_valthera\nterrain: v4\n");
        if(floor>1)Files.writeString(dir.resolve(name+"-hunts.yml"),"world: "+name+"\nterrain: v4\n");
        var first=Valthera.load(path);
        var book=TowerBestiary.load();
        UpperHunts upper=switch(floor){
            case 1->null;
            case 2->new Sylvaris(dir);
            case 3->new Khazrund(book,dir);
            default->new Frontier(book,floor,dir);
        };
        return new HuntDirectory(name,floor==1?first.atlas():upper.atlas(),id->book.require(name,id).mob(),
                floor==1?first.quests():upper.quests(),first,upper);
    }
    @Test void beginnerFollowsNorthExitAndFindsFirstHuntingZone()throws Exception{
        var g=guide(1);
        assertTrue(g.practiceDirection(95.5,175.5).contains("X 98  Z 175"));
        assertTrue(g.practiceDirection(37.5,21.5).contains("X 20  Z -50"));
        assertTrue(g.practiceDirection(20.5,-49.5).contains("Tìm quái thường"));
        assertTrue(g.practiceDirection(700,700).contains("X 37  Z 21"));
        assertNull(g.practiceDirection(Double.NaN,0));
        assertNull(guide(2).practiceDirection(0,0));
    }
    @Test void sevenWalksAvoidReturnAndStopPointingBackAfterPassingGold()throws Exception{
        for(int f=1;f<=7;f++){
            var g=guide(f);
            var v=state(4,7,false,Map.of(),proof);
            String world=TowerPortal.FLOORS.get(f-1);
            var arch=Arrays.stream(TowerPortal.Route.values()).filter(r->r.origin.world().equals(world)).findFirst().orElseThrow().origin;
            int x=arch.x(),y=arch.y(),z=arch.z(),start=f==1?175:0,bend=f==1?196:60;
            var lines=g.sealRoute(v,x+.5,start+.5);
            assertEquals(2,lines.size(),world);
            assertTrue(lines.getFirst().contains("("+(x+8)+", "+bend+") → ("+(x+8)+", "+(z+8)+")"));
            assertTrue(lines.getLast().contains("Nhận ấn"));
            assertTrue(lines.getLast().contains("X "+x+" Y "+y+" Z "+(z+8)));
            assertEquals(List.of(lines.getLast()),g.sealRoute(v,x+.5,z+2));
            assertTrue(arch.inside(world,x,y,z));
            for(int i=bend;i<=z+8;i++)assertNull(TowerPortal.route(world,x+8,y,i));
            for(int i=0;i<=8;i++)assertNull(TowerPortal.route(world,x+i,y,z+8));
        }
    }
    @Test void noClaimAdviceForMissingProofOpenPassageOrLevelGap()throws Exception{
        var g=guide(1);
        for(var v:List.of(state(4,8,false,Map.of(),null),
                state(4,8,false,Map.of(),new ValtheraLoot.Result(null,false,Map.of(),0,0)),
                state(5,8,true,Map.of(),proof),state(5,7,false,Map.of(),proof),
                state(3,8,false,Map.of(),null),state(2,8,false,Map.of(),null)))
            assertTrue(g.sealRoute(v,95,175).isEmpty());
        assertTrue(g.sealRoute(state(5,8,false,Map.of(),proof),95,175).getLast().contains("Xác nhận"));
        assertTrue(g.sealRoute(state(4,8,false,Map.of(),proof),Double.NaN,175).isEmpty());
    }
    @Test void keyRequiresBothObjectivesOnEveryFloor()throws Exception{
        for(int f=1;f<=7;f++){
            var g=guide(f);
            var counts=new HashMap<String,Integer>();
            var config=Valthera.load(dir.resolve("valthera-layout.yml"));
            var book=TowerBestiary.load();
            var chain=switch(f){
                case 1->config.quests();
                case 2->new Sylvaris(dir).quests();
                case 3->new Khazrund(book,dir).quests();
                default->new Frontier(book,f,dir).quests();
            };
            for(var o:chain.objectives())if(o.step()==4){
                assertTrue(g.sealRoute(state(3,8,false,counts,null),0,0).isEmpty());
                counts.put(o.name(),o.required());
            }
            assertTrue(g.sealRoute(state(3,8,false,counts,null),0,0).getLast().contains("Nhận chìa khóa"));
        }
    }
}
