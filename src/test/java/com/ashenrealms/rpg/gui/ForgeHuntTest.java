package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;
import net.kyori.adventure.text.event.ClickEvent;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class ForgeHuntTest {
    @Test void onlyShortfallsOfferReadOnlyLinks(){
        String id="mat_floor_02";
        var links=BlacksmithGui.ingredientCost("Lõi đá",id,1,2,true,true).children();
        assertEquals(2,links.size());
        assertEquals(ClickEvent.runCommand("/ashen hunt "+id),links.getFirst().clickEvent());
        assertEquals(ClickEvent.runCommand("/ah find "+id),links.getLast().clickEvent());
        assertEquals(1,BlacksmithGui.ingredientCost("Lõi đá",id,0,2,false,true).children().size());
        assertTrue(BlacksmithGui.ingredientCost("Lõi đá",id,2,2,true,true).children().isEmpty());
        assertTrue(BlacksmithGui.ingredientCost("Lõi đá",id,0,2,true,false).children().isEmpty());
        assertTrue(BlacksmithGui.ingredientCost("?",id+" x",0,2,true,true).children().isEmpty());
    }

    @Test void allMaterialsLeadToLocalSpeciesOnly(@TempDir Path dir)throws Exception{
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":world+"-hunts.yml"),"world: "+world+"\nterrain: v4\n");
        }
        var loader=getClass().getClassLoader();
        var items=ItemConfigLoader.loadFromStreams(loader.getResourceAsStream("config/items.yml"),loader.getResourceAsStream("config/runes.yml"));
        var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        var book=TowerBestiary.load();
        int local=0,foreign=0;
        for(int f=1;f<=7;f++){
            String world=TowerPortal.FLOORS.get(f-1);
            UpperHunts u=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var atlas=f==1?rules.atlas():u.atlas();
            var q=f==1?rules.quests():u.quests();
            var guide=new HuntDirectory(world,atlas,id->book.require(world,id).mob(),q,rules,u);
            var from=new FieldSources(rules,u,id->book.require(world,id).mob());
            double x=atlas.city().x()+.5,z=atlas.city().z()+.5;
            int level=atlas.low(0);
            for(int i=1;i<=14;i++){
                String id=String.format(Locale.ROOT,"mat_floor_%02d",i);
                var hint=guide.materialHint(id,level,x,z);
                if(items.findMaterial(id).orElseThrow().floor()!=f){
                    assertTrue(hint.isEmpty(),world+" "+id);foreign++;continue;
                }
                var h=hint.orElseThrow();
                var pick=from.pick(id,level,x,z);
                var zone=atlas.zones().get(pick.source().index());
                assertSame(zone,guide.targets().get(h.slot()).region());
                for(int lv=1;lv<=com.ashenrealms.rpg.character.XpProgression.LEVEL_CAP;lv++){
                    var selected=from.pick(id,lv,x,z).source();
                    var actual=guide.materialHint(id,lv,x,z).orElseThrow();
                    String expected=selected.mob().name()+" · Cấp "+selected.low()
                            +(selected.low()==selected.high()?"":"–"+selected.high());
                    assertEquals(expected,actual.mob(),world+" "+id+" lv "+lv);
                    assertSame(atlas.zones().get(selected.index()),guide.targets().get(actual.slot()).region());
                }
                assertTrue(pick.max()>0);
                assertTrue(h.where().contains(zone.name()));
                assertNotNull(guide.route(1,h.slot(),level,x,z),world+" "+id);
                local++;
            }
            assertTrue(guide.materialHint("gold",level,x,z).isEmpty());
            assertTrue(guide.materialHint("mat_floor_01",0,x,z).isEmpty());
        }
        assertEquals(14,local);assertEquals(84,foreign);
    }
}
