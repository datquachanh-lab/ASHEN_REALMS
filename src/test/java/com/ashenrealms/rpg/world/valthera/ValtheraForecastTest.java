package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.character.XpProgression;
import com.ashenrealms.rpg.world.*;
import java.nio.file.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraForecastTest {
    @Test void allNativeSitesAndExactXp(@TempDir Path dir)throws Exception{
        Valthera rules=Valthera.load();
        var book=TowerBestiary.load();
        int cases=0;
        for(int floor=1;floor<=7;floor++){
            var world=TowerPortal.FLOORS.get(floor-1);
            Path file=dir.resolve(floor==1?"valthera-layout.yml":world+"-hunts.yml");
            Files.writeString(file,"world: "+world+"\nterrain: v4\n");
            var atlas=floor==1?Valthera.load(file).atlas():HuntingAtlas.upper(floor,dir);
            var plan=new HuntForecast(atlas,id->book.require(world,id).mob(),rules);
            assertNull(plan.at(-1,1));assertNull(plan.at(6,1));
            assertNull(plan.at(0,0));assertNull(plan.at(0,51));
            for(int i=0;i<6;i++){
                var zone=atlas.zones().get(i);
                for(int player=1;player<=50;player++){
                    int lo=1000,hi=0;
                    double mean=0;
                    for(int k=0;k<5;k++){
                        var id=k==4?zone.elite():zone.normal().get(k);
                        var m=book.require(world,id).mob();
                        double chance=k==4?zone.elitePct()/100d:(1-zone.elitePct()/100d)/4;
                        long subtotal=0;int n=0;
                        for(int lv=m.minLevel();lv<=m.maxLevel();lv++){
                            if(lv<atlas.low(i)||lv>atlas.high(i))continue;
                            double scale=rules.multiplier(player-lv);
                            int pct=(int)Math.round(scale*100);
                            lo=Math.min(lo,pct);hi=Math.max(hi,pct);
                            subtotal+=Math.round(m.xp()*scale);n++;
                        }
                        assertTrue(n>0);
                        mean+=chance*subtotal/n;
                    }
                    var e=plan.at(i,player);
                    assertEquals(lo,e.minPercent());assertEquals(hi,e.maxPercent());
                    assertEquals(player==50?0:mean,e.xp(),1e-8);
                    assertEquals(0,e.kills(player,-1));
                    if(player==50)assertEquals(0,e.kills(player,0));
                    else{
                        long threshold=XpProgression.requiredXp(player);
                        assertEquals(1,e.kills(player,threshold-1));
                        assertEquals(0,e.kills(player,threshold));
                        if(atlas.low(i)<=player&&player<=atlas.high(i)){
                            assertEquals((long)Math.ceil(threshold/mean),e.kills(player,0));
                            if(player==8)assertEquals(i==4?130:128,e.kills(player,0));
                        }
                    }
                    cases++;
                }
            }
        }
        assertEquals(2100,cases);
    }
    @Test void legacyMapsRemainOutsideProjection()throws Exception{
        var rules=Valthera.load();
        assertThrows(IllegalArgumentException.class,()->new HuntForecast(rules.atlas(),rules.registry()::get,rules));
    }
}
