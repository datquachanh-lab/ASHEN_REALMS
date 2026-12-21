package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import java.util.regex.Pattern;
import static org.junit.jupiter.api.Assertions.*;

class TownRoadTest {
    private static Visit state(int done,Map<String,Integer> counts,List<Supply> stock,ForgeCheck forge){
        return new Visit(done,null,counts,0,0,1,8,false,false,false,false,false,stock,null,forge);
    }
    @Test void homeFromEveryFieldAndNoEarlyHandIn(@TempDir Path dir)throws Exception{
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml"),"world: "+world+"\nterrain: v4\n");
        }
        var first=Valthera.load(dir.resolve("valthera-layout.yml"));
        var book=TowerBestiary.load();
        var marker=Pattern.compile("X (-?\\d+)  Z (-?\\d+)");
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            UpperHunts u=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var atlas=f==1?first.atlas():u.atlas();
            var q=f==1?first.quests():u.quests();
            var npcs=f==1?first.givers():u.givers();
            var menu=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),q,first,u);
            var giver=npcs.stream().filter(g->g.id().equals(q.giver(1))).findFirst().orElseThrow();
            var smith=npcs.stream().filter(g->g.id().equals(q.giver(3))).findFirst().orElseThrow();
            var start=state(0,Map.of(),List.of(),ForgeCheck.UNCHECKED);
            var full=q.materials().entrySet().stream().map(e->new Supply(e.getKey(),e.getValue(),e.getValue())).toList();
            var goal=q.objectives().getFirst();
            var counts=Map.of(goal.name(),goal.required());
            var done=state(1,counts,full,ForgeCheck.UNCHECKED);
            double sx=atlas.city().x()+.5,sz=atlas.city().z()+.5;
            java.util.function.ToIntFunction<Visit> slot=v->menu.objective(v,sx,sz,Map.of(),null).slot();
            assertEquals(38,slot.applyAsInt(start));
            assertEquals(38,slot.applyAsInt(done));
            assertEquals(39,slot.applyAsInt(state(2,Map.of(),List.of(),ForgeCheck.READY)));
            assertEquals(-1,slot.applyAsInt(state(2,Map.of(),List.of(),ForgeCheck.UNCHECKED)));
            assertEquals(-1,slot.applyAsInt(state(1,Map.of(),full,ForgeCheck.UNCHECKED)));
            assertEquals(31,slot.applyAsInt(state(4,Map.of(),List.of(),ForgeCheck.UNCHECKED)));
            assertEquals(-1,menu.objective(start,Double.NaN,sz,Map.of(),null).slot());
            var hunting=state(1,Map.of(goal.name(),0),full,ForgeCheck.UNCHECKED);
            var field=menu.targets().get(slot.applyAsInt(hunting));
            assertInstanceOf(HuntingAtlas.Zone.class,field.region());
            assertFalse(Collections.disjoint(((HuntingAtlas.Zone)field.region()).normal(),goal.species()));
            var cleared=new HashMap<String,Integer>();
            for(var o:q.objectives())if(o.step()==4)cleared.put(o.name(),o.required());
            assertEquals(41,slot.applyAsInt(state(3,cleared,List.of(),ForgeCheck.UNCHECKED)));
            cleared.put("mini",0);
            var mini=state(3,cleared,List.of(),ForgeCheck.UNCHECKED);
            assertEquals(-1,slot.applyAsInt(mini));
            for(var t:atlas.territories()){
                var camp=Map.of(t.mob(),new HuntDirectory.Camp(false,0,t.center().y(),31));
                var hint=menu.objective(mini,sx,sz,camp,null);
                assertSame(t,menu.targets().get(hint.slot()).region());
                assertEquals(menu.questRoute(mini,sx,sz,camp),hint.lines());
            }
            var low=new ArrayList<>(full);
            var a=low.removeFirst();
            low.add(new Supply(a.id(),a.required()-1,a.required()));
            assertTrue(menu.townRoute(state(1,counts,low,ForgeCheck.UNCHECKED),0,0).isEmpty());
            assertTrue(menu.townRoute(state(1,counts,List.of(a,a),ForgeCheck.UNCHECKED),0,0).isEmpty());
            assertTrue(menu.townRoute(state(1,Map.of(goal.name(),goal.required()-1),full,ForgeCheck.UNCHECKED),0,0).isEmpty());
            assertTrue(menu.townRoute(state(2,Map.of(),List.of(),ForgeCheck.NOT_PROVEN),0,0).isEmpty());
            assertTrue(menu.townRoute(state(2,Map.of(),List.of(),ForgeCheck.READY),0,0).getLast().contains(smith.name()));
            assertTrue(menu.townRoute(start,atlas.city().x(),atlas.city().z()).getLast().contains(giver.name()));
            assertTrue(menu.townRoute(start,Double.NaN,0).isEmpty());
            for(int i=0;i<6;i++){
                var source=atlas.waypoint(i).orElseThrow();
                int x=source.x(),z=source.z();
                var seen=new HashSet<String>();
                for(;;){
                    var route=menu.townRoute(done,x+.5,z+.5);
                    assertTrue(route.getLast().contains(giver.name()));
                    if(route.size()==1){
                        assertTrue(Math.hypot(x-atlas.city().x(),z-atlas.city().z())<=12 || Math.hypot(x-giver.x(),z-giver.z())<=10,world+" "+i+" "+seen);
                        break;
                    }
                    var m=marker.matcher(route.getFirst());
                    assertTrue(m.find());
                    // Noctharis has more than 50 separate turns. Every marker must be unique.
                    assertTrue(seen.add(m.group()),world+" "+i+" "+seen);
                    x=Integer.parseInt(m.group(1));z=Integer.parseInt(m.group(2));
                }
            }
        }
    }
}
