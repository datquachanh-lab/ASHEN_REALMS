package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.gui.HuntDirectory.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class HuntDirectoryPermissionTest {
    @Test void questPrefersAnOpenDenEvenIfTheOtherBossIsAlreadyPresent(@TempDir Path dir)throws Exception{
        for(var world:TowerPortal.FLOORS){
            Files.writeString(dir.resolve(world.equals(TowerPortal.FLOORS.getFirst())?"valthera-layout.yml":world+"-hunts.yml"),
                    "world: "+world+"\nterrain: v4\n");
        }
        var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        var book=TowerBestiary.load();
        for(int f=1;f<=7;f++){
            var world=TowerPortal.FLOORS.get(f-1);
            UpperHunts region=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var atlas=f==1?rules.atlas():region.atlas();
            var q=f==1?rules.quests():region.quests();
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),q);
            var visit=HuntDirectoryQuestTest.visit(3,1,Map.of("elite",q.objectives().get(1).required(),"mini",0));
            for(var target:atlas.territories()){
                var states=new HashMap<String,Camp>();
                for(var other:atlas.territories())states.put(other.mob(),new Camp(true,0,other.center().y(),31,Access.LOCKED));
                var pos=target.center();
                String locked=String.join(" ",guide.questRoute(visit,pos.x(),pos.z(),states));
                assertTrue(locked.contains("summon_"+f+"_"+BossFragments.index(f,target.mob())));
                assertFalse(locked.contains("hiện diện"));
                var alt=atlas.territories().stream().filter(t->t!=target).findFirst().orElseThrow();
                states.put(alt.mob(),new Camp(false,100,alt.center().y(),31,Access.OPEN));
                assertTrue(guide.questRoute(visit,pos.x(),pos.z(),states).getFirst().contains(book.require(world,alt.mob()).mob().name()));
                states.replaceAll((id,c)->new Camp(false,0,c.y(),31,Access.CHECKING));
                assertTrue(guide.questRoute(visit,pos.x(),pos.z(),states).get(1).contains("Đang xác minh"));
            }
        }
    }
}
