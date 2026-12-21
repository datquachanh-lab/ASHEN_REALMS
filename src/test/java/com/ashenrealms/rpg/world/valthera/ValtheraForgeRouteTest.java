package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.crafting.CraftingConfigLoader;
import com.ashenrealms.rpg.gui.ForgeSources;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.world.*;
import java.nio.file.Path;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraForgeRouteTest {
    @Test void allHuntDistrictsSupplyTheirSmithAndDoNotRequireFutureTravel() throws Exception{
        Path root=Path.of("src/main/resources/config");
        var items=ItemConfigLoader.loadFromPaths(root.resolve("items.yml"),root.resolve("runes.yml"));
        var recipes=CraftingConfigLoader.loadRecipes(root.resolve("recipes.yml"));
        var config=CraftingConfigLoader.loadEnhancement(root.resolve("enhancement.yml"));
        var first=Valthera.load();
        var second=new Sylvaris();
        var atlas=HuntingAtlas.load();
        var book=TowerBestiary.load();
        var third=new Khazrund(book);
        var earned=new HashSet<String>();
        var rng=new Random(343716);
        int districts=0;
        for(int floor=1;floor<=7;floor++){
            var upper=floor>=4?new Frontier(book,floor):null;
            String world=TowerPortal.FLOORS.get(floor-1);
            var expected=new HashSet<String>();
            for(var mat:items.getMaterials().values())if(mat.floor()==floor){
                assertTrue(ForgeSources.supplies(items,floor).contains(mat.displayName()));
                expected.add(mat.id());
            }
            assertEquals(2,expected.size());
            var stone=items.findStone(ForgeSources.dropTier(floor)).orElseThrow();
            expected.add(stone.id());
            assertEquals(3,ForgeSources.supplies(items,floor).size());
            for(var zone:atlas.get(floor).zones()){
                districts++;
                var pool=new ArrayList<>(zone.normal());
                pool.add(zone.elite());
                for(var id:pool){
                    var mob=book.require(world,id).mob();
                    int level=mob.minLevel();
                    var found=new HashSet<String>();
                    for(int i=0;i<1024 && !found.equals(expected);i++){
                        var output=switch(floor){
                            case 1->first.rollMaterials(id,level,level,rng);
                            case 2->second.materials(id,level,level,1,rng);
                            case 3->third.materials(id,level,level,1,rng);
                            default->upper.materials(mob,level,level,1,rng);
                        };
                        assertTrue(output.values().stream().allMatch(n->n>0));
                        found.addAll(output.keySet());
                    }
                    assertEquals(expected,found,id);
                    earned.addAll(found);
                }
            }
            if(floor<=6){
                var rule=config.findUpgradeRule(ForgeSources.dropTier(floor)).orElseThrow();
                assertEquals(floor+1,rule.toTier().getValue());
                assertEquals(stone.tier(),rule.stoneTier());
            }
            for(var r:recipes.getRecipes().values()){
                int available=Math.max(items.findMaterial(r.materialAId()).orElseThrow().floor(),
                        items.findMaterial(r.materialBId()).orElseThrow().floor());
                if(available<=floor)assertTrue(earned.containsAll(List.of(r.materialAId(),r.materialBId())));
            }
        }
        assertEquals(42,districts);
        assertEquals(20,earned.size());
        assertEquals(18,recipes.getRecipes().size());
        assertTrue(ForgeSources.supplies(items,8).isEmpty());
        assertFalse(earned.contains("stone_t7"));
    }
}
