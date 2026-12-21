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
