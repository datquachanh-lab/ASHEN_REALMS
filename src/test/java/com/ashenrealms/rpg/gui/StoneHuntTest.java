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

class StoneHuntTest {
    @Test void forecastIsForOneOrMoreDropsAndNeverPromisesARandomDrop(){
        assertEquals(0,HuntDirectory.twentyKills(0),0);
        assertEquals(100,HuntDirectory.twentyKills(100),0);
        assertEquals(64.1514077591458,HuntDirectory.twentyKills(5),1e-10);
        assertTrue(HuntDirectory.stoneEstimate(5).endsWith("64,2%"));
        assertTrue(HuntDirectory.stoneEstimate(99).endsWith(">99,9%"));
        assertTrue(HuntDirectory.stoneEstimate(.00001).endsWith("<0,1%"));
        for(double invalid:new double[]{-1,101,Double.NaN})
            assertThrows(IllegalArgumentException.class,()->HuntDirectory.twentyKills(invalid));
    }
    @Test void stoneRoutesUseLocalTierAndWholeFieldChance(@TempDir Path dir)throws Exception{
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
            String id="stone_t"+Math.min(f,6);
            assertEquals(ForgeSources.dropTier(f),ForgeSources.huntStone(items,id).orElseThrow());
            for(int t=1;t<=7;t++)if(t!=Math.min(f,6)){
                assertTrue(guide.stoneHint("stone_t"+t,50,x,z).isEmpty());
                foreign++;
            }
            assertTrue(guide.stoneHint(id,0,x,z).isEmpty());
            assertTrue(guide.stoneHint(id,51,x,z).isEmpty());
            assertTrue(guide.stoneHint(id,50,Double.NaN,z).isEmpty());
            for(int level=1;level<=50;level++){
                var h=guide.stoneHint(id,level,x,z).orElseThrow();
                int i=from.upgradeStone(level,x,z).source().index();
                assertEquals(23,h.slot());
                double percent=from.stonePercent(i,level);
                assertEquals(100*(1-Math.pow(1-percent/100,20)),HuntDirectory.twentyKills(percent),1e-10);
                assertEquals(HuntDirectory.stoneEstimate(percent),h.estimate());
                assertTrue(h.where().contains(atlas.zones().get(i).name()));
                assertEquals(from.stonePercent(i,level),Double.parseDouble(h.chance().replace("%","").replace(',','.')),.000501);
                assertNotNull(guide.route(1,h.slot(),level,x,z));
                local++;
            }
        }
        assertEquals(350,local);assertEquals(42,foreign);
        for(String invalid:List.of("stone_t0","stone_t7","stone_t2 extra","stone_t01","mat_floor_01"))
            assertTrue(ForgeSources.huntStone(items,invalid).isEmpty());
    }
}
