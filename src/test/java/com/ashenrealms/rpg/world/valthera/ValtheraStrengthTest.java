package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.*;
import java.nio.file.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraStrengthTest {
    @Test void bandsIncreaseAcrossTower(@TempDir Path dir)throws Exception{
        var book=TowerBestiary.load();
        var classic=HuntingAtlas.load();
        double lastHp=0,lastAtk=0;
        int entries=0;
        for(int floor=1;floor<=7;floor++){
            var world=TowerPortal.FLOORS.get(floor-1);
            Path file=dir.resolve(floor==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(file,"world: "+world+"\nterrain: v4\n");
            var atlas=floor==1?Valthera.load(file).atlas():HuntingAtlas.upper(floor,dir);
            var bosses=new java.util.ArrayList<>(atlas.lairs().keySet());
            bosses.add(atlas.guardian());
            for(String id:bosses){
                var row=book.require(world,id).mob();
                assertSame(row,atlas.huntStats(row,row.maxLevel()));
            }
            for(int pair=0;pair<6;pair+=2){
                double hp=0,atk=0;
                for(int i=pair;i<pair+2;i++){
                    var zone=atlas.zones().get(i);
                    for(int k=0;k<5;k++){
                        var id=k==4?zone.elite():zone.normal().get(k);
                        var m=book.require(world,id).mob();
                        assertSame(m,classic.get(floor).huntStats(m,m.maxLevel()));
                        assertThrows(IllegalArgumentException.class,()->atlas.huntStats(m,m.minLevel()-1));
                        double chance=k==4?zone.elitePct()/100d:(1-zone.elitePct()/100d)/4;
                        int lo=Math.max(atlas.low(i),m.minLevel()),hi=Math.min(atlas.high(i),m.maxLevel());
                        assertTrue(hi>=lo);
                        for(int lv=lo;lv<=hi;lv++){
                            var actual=atlas.huntStats(m,lv);
                            double t=(lv-atlas.minLevel())/(double)(atlas.maxLevel()-atlas.minLevel());
                            assertEquals(Math.round(m.hp()*(.90+.20*t)),actual.hp());
                            assertEquals(Math.round(m.damage()*(.92+.16*t)),actual.damage());
                            assertEquals(new Valthera.Mob(m.id(),m.tier(),m.minLevel(),m.maxLevel(),actual.hp(),
                                m.xp(),m.goldMin(),m.goldMax(),m.name(),m.defense(),m.resistance(),m.poise(),actual.damage(),m.speed()),actual);
                            hp+=chance*actual.hp()/(hi-lo+1)/2;
                            atk+=chance*actual.damage()/(hi-lo+1)/2;
                        }
                        entries++;
                    }
                }
                assertTrue(hp>lastHp&&atk>lastAtk,world+" pair "+pair);
                lastHp=hp;lastAtk=atk;
            }
        }
        assertEquals(210,entries);
    }
}
