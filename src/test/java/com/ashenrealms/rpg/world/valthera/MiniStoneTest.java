package com.ashenrealms.rpg.world.valthera;
import com.ashenrealms.rpg.gui.HuntDirectory;

import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class MiniStoneTest {
    private static Random fixed(double p){
        return new Random(1){
            public double nextDouble(){return p;}
            public double nextDouble(double bound){return p*bound;}
        };
    }
    @Test void everyLairMatchesDropBoundary(@TempDir Path dir)throws Exception{
        for(int f=1;f<=7;f++){
            String w=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":w+"-hunts.yml"),"world: "+w+"\nterrain: v4\n");
        }
        var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        var book=TowerBestiary.load();
        int total=0;
        for(int f=1;f<=7;f++){
            var w=TowerPortal.FLOORS.get(f-1);
            UpperHunts u=switch(f){case 1->null;case 2->new Sylvaris(dir);case 3->new Khazrund(book,dir);default->new Frontier(book,f,dir);};
            var a=u==null?rules.atlas():u.atlas();
            var q=u==null?rules.quests():u.quests();

            var src=new FieldSources(rules,u,id->book.require(w,id).mob());
            assertTrue(src.miniStonePercent(a.guardian(),50).isEmpty());
            assertTrue(src.miniStonePercent(a.zones().getFirst().elite(),50).isEmpty());
            assertTrue(src.miniStonePercent(null,50).isEmpty());
            for(var area:a.territories()){
                String id=area.mob();
                var m=book.require(w,id).mob();
                assertTrue(src.miniStonePercent(id,0).isEmpty());
                assertTrue(src.miniStonePercent(id,51).isEmpty());
                assertEquals(m.minLevel(),m.maxLevel());
                int lvl=m.minLevel();
                for(int player=1;player<=50;player++){
                    double k=rules.multiplier(player-lvl);
                    double p=src.miniStonePercent(id,player).orElseThrow()/100;
                    assertTrue(p>0 && p<=1);
                    for(double v:new double[]{p-1e-7,p+1e-7}){
                        if(v>=1)continue;
                        var rng=fixed(v);
                        var drops=switch(u){
                            case null->rules.rollMaterials(id,lvl,player,rng);
                            case Sylvaris forest->forest.miniMaterials(id,lvl,player,k,rng);
                            case Khazrund mines->mines.materials(id,lvl,player,k,rng);
                            case Frontier frontier->frontier.materials(m,lvl,player,k,rng);
                        };
                        assertEquals(v<p,drops.containsKey("stone_t"+Math.min(f,6)),id+" "+player);
                    }
                    total++;
                }
            }
        }
        assertEquals(1400,total);
    }
}
