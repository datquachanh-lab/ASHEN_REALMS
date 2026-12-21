package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryRoadTest {
    @Test void waitingAndLiveBearingsAcrossAllArenas(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        var classic=HuntingAtlas.load();
        var seen=new HashSet<String>();
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            Path layout=dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(layout,"world: "+world+"\nterrain: v4\n");
            var rules=f==1?Valthera.load(layout):null;
            UpperHunts upper=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var atlas=f==1?rules.atlas():upper.atlas();
            var quests=f==1?rules.quests():upper.quests();
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),quests);
            var visit=new ValtheraJournal.Visit(3,null,Map.of("elite",quests.objectives().get(1).required(),"mini",0),0,0,1,50,false);
            for(var t:atlas.territories()){
                assertTrue(seen.add(t.mob()));
                var r=ArenaRoad.match(f,atlas,t);
                assertNotNull(r,t.mob());
                assertNull(ArenaRoad.match(f,classic.get(f),t));
                assertNull(ArenaRoad.match(f%7+1,atlas,t));
                var c=t.center();
                assertNull(ArenaRoad.match(f,atlas,new HuntingAtlas.Territory(t.mob(),
                    new HuntingAtlas.Site(c.x()+1,c.y(),c.z()),t.shape(),t.radius())));
                var target=guide.targets().values().stream().filter(v->v.region()==t).findFirst().orElseThrow();
                var dest=r.waiting();
                assertTrue(target.detail().getLast().contains("X "+dest.x()+" Y "+dest.y()+" Z "+dest.z()));
                assertSame(t,atlas.territory(dest.x()+.5,dest.z()+.5));
                var waiting=Map.of(t.mob(),new HuntDirectory.Camp(false,0,c.y(),31));
                assertNull(guide.marker(t,null,0,0));
                assertNull(guide.marker(t,new HuntDirectory.Camp(false,-1,c.y(),31),0,0));
                var first=guide.marker(t,waiting.get(t.mob()),0,0);
                assertEquals(r.path().getFirst(),List.of(first.site().x(),first.site().z()));
                var liveCamp=new HuntDirectory.Camp(true,0,c.y(),31);
                assertEquals(c,guide.marker(t,liveCamp,0,0).site());
                var cooldown=new HuntDirectory.Camp(false,100,c.y(),31);
                assertEquals(first,guide.marker(t,cooldown,0,0));
                assertEquals(c,guide.marker(t,new HuntDirectory.Camp(false,0,c.y()+1,31),0,0).site());
                assertEquals(dest,guide.marker(t,cooldown,c.x()+.5,c.z()+.5).site());
                for(int i=0;i<r.path().size()-1;i++){
                    var p=r.path().get(i);
                    var q=r.path().get(i+1);
                    var line=guide.questRoute(visit,p.getFirst()+.5,p.getLast()+.5,waiting).getLast();
                    var mark=guide.marker(t,waiting.get(t.mob()),p.getFirst()+.5,p.getLast()+.5);
                    assertEquals("§b"+mark.text(p.getFirst()+.5,p.getLast()+.5),line);
                    assertEquals(q,List.of(mark.site().x(),mark.site().z()));
                    assertTrue(line.contains("X "+q.getFirst()+"  Z "+q.getLast()+" "),line);
                }
                var ready=guide.questRoute(visit,dest.x()+.5,dest.z()+.5,waiting).getLast();
                assertTrue(ready.contains("Ngay đây") && ready.contains("Điểm chờ"));
                var active=guide.questRoute(visit,0,0,Map.of(t.mob(),new HuntDirectory.Camp(true,0,c.y(),31)));
                assertTrue(active.getLast().contains("Tâm sân"));
                var cool=guide.questRoute(visit,0,0,Map.of(t.mob(),new HuntDirectory.Camp(false,201,c.y(),31)));
                assertTrue(cool.get(1).contains("11 giây"));
                assertTrue(cool.getLast().contains(r.gate()==null?"Nút phố đông":"Lối bãi "+r.gate()));
                var different=guide.questRoute(visit,0,0,Map.of(t.mob(),new HuntDirectory.Camp(false,0,c.y(),28)));
                assertTrue(different.getLast().contains("Tâm sân"));
            }
        }
        assertEquals(28,seen.size());
    }
}
