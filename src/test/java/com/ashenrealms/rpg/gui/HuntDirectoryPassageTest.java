package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.XpProgression;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Visit;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryPassageTest {
    static Visit visit(int level,int goal,boolean open,boolean proof){
        return new Visit(5,null,Map.of(),0,0,level,goal,false,false,false,true,open,List.of(),
                proof?new ValtheraLoot.Result(UUID.randomUUID(),false,Map.of(),0,0):null);
    }
    @TempDir Path dir;
    HuntDirectory guide(int f)throws Exception{
        String world=TowerPortal.FLOORS.get(f-1);
        var path=dir.resolve("valthera-layout.yml");
        Files.writeString(path,"world: floor_01_valthera\nterrain: v4\n");
        if(f>1)Files.writeString(dir.resolve(world+"-hunts.yml"),"world: "+world+"\nterrain: v4\n");
        var rules=Valthera.load(path);
        var book=TowerBestiary.load();
        UpperHunts u=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
        return new HuntDirectory(world,f==1?rules.atlas():u.atlas(),id->book.require(world,id).mob(),
                f==1?rules.quests():u.quests(),rules);
    }
    @Test void routeTracksEachFloorBeforeAndAfterUnlock()throws Exception{
        int first=1;
        int[] goals={8,16,23,30,37,45,50};
        for(int f=1;f<=goals.length;f++){
            var g=guide(f);
            int goal=goals[f-1];
            for(int level=first;level<goal;level++){
                var plan=g.passage(visit(level,goal,false,true),95,175,0,r->fail());
                assertEquals(HuntDirectory.Next.TRAIN,plan.next(),"floor "+f+" level "+level);
                assertEquals("/ashen hunt guide",plan.button().clickEvent().value());
                assertTrue(plan.lines().get(1).contains(g.tip(95,175,level).label()));
            }
            var open=visit(goal,goal,true,true);
            var plan=g.passage(open,95,175,0,r->true);
            assertEquals(HuntDirectory.Next.RETURN,plan.next());
            assertEquals("/ashen tower",plan.button().clickEvent().value());
            assertNull(g.passage(open,95,175,0,r->false).button());
            assertNull(g.passage(visit(goal,goal,false,true),95,175,0,r->fail()).button());
            assertNull(g.passage(visit(goal,goal,true,false),95,175,0,r->fail()).button());
            first=goal+1;
        }
    }
    @Test void sylvarisDoesNotLeadUnderlevelledOrStaleRowsIntoCombat()throws Exception{
        var g=guide(2);
        var low=g.passage(visit(8,16,false,true),0,0,0,r->fail());
        assertNull(low.button());
        assertTrue(low.lines().stream().anyMatch(s->s.contains("Quái từ cấp 9")));
        assertNull(g.passage(visit(9,16,false,true),0,0,XpProgression.requiredXp(9),r->fail()).button());
        assertNull(g.passage(visit(9,16,false,true),0,0,-1,r->fail()).button());
        assertNull(g.passage(visit(9,16,false,true),Double.NaN,0,0,r->fail()).button());
        assertNull(g.passage(visit(9,16,true,true),0,0,0,r->fail()).button());
        assertNull(g.passage(visit(9,23,false,true),0,0,0,r->fail()).button());
    }
    @Test void unavailableNextFloorStillAllowsReturnToNexus()throws Exception{
        var g=guide(1);
        var plan=g.passage(visit(8,8,true,true),95,175,820,r->r.origin.world().equals(TowerPortal.FLOORS.getFirst()));
        assertEquals(HuntDirectory.Next.RETURN,plan.next());
        assertTrue(plan.lines().getLast().contains("chưa hoạt động"));
    }
    @Test void remainingXpToSealIsDifferentFromForecastToNextLevel()throws Exception{
        var g=guide(1);
        var hints=g.passageHints(visit(6,8,false,true),95,175,XpProgression.requiredXp(6)-1,r->fail());
        assertTrue(hints.get(0).contains((1+XpProgression.requiredXp(7))+" XP"));
        assertTrue(hints.get(1).contains("Bãi "));
        assertTrue(hints.get(2).contains("lên cấp 7"));
        assertTrue(g.passageHints(visit(7,8,false,true),95,175,XpProgression.requiredXp(7)-1,r->fail()).get(0).contains("Còn 1 XP"));
    }
    @Test void noShortcutBeforeNpcOrWithMissingProofOrStaleXp()throws Exception{
        var g=guide(1);
        assertTrue(g.passageHints(visit(8,8,false,true),95,175,0,r->fail()).isEmpty());
        assertTrue(g.passageHints(visit(8,8,true,false),95,175,0,r->fail()).isEmpty());
        assertTrue(g.passageHints(visit(7,8,false,true),95,175,XpProgression.requiredXp(7),r->fail()).isEmpty());
    }
    @Test void everyFloorUsesItsOwnReturnAndAvailableNexusArchOnly()throws Exception{
        int[] levels={8,16,23,30,37,45,50};
        for(int f=1;f<=7;f++){
            var g=guide(f);
            var v=visit(levels[f-1],levels[f-1],true,true);
            String world=TowerPortal.FLOORS.get(f-1);
            var next=f==7?TowerPortal.Route.ETERNAL:TowerPortal.entryFor(TowerPortal.FLOORS.get(f));
            var seen=new ArrayList<TowerPortal.Route>();
            var lines=g.passageHints(v,0,0,0,r->seen.add(r));
            assertEquals(world,seen.get(0).origin.world());
            assertEquals(next,seen.get(1));
            var a=next.origin;
            assertTrue(lines.get(1).endsWith("X "+a.x()+" Y "+a.y()+" Z "+a.z()));
            assertEquals(List.of("§eCổng về Nexus chưa hoạt động."),g.passageHints(v,0,0,0,r->false));
            assertTrue(g.passageHints(v,0,0,0,r->r!=next).get(1).contains("chưa hoạt động"));
        }
    }
}
