package com.ashenrealms.rpg.world;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.*;
import java.util.*;
import java.util.random.RandomGenerator;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraTerrainV4Test {
    record End(boolean high) implements RandomGenerator {
        public long nextLong(){throw new AssertionError();}
        public int nextInt(int a,int b){assertTrue(a<b);return high?b-1:a;}
    }
    @Test void nativeLevelPairsAndSpawnRings(@TempDir Path dir)throws Exception{
        var layout=dir.resolve("valthera-layout.yml");
        for(String w:TowerPortal.FLOORS)
            Files.writeString(w.equals(TowerPortal.FLOORS.getFirst())?layout:dir.resolve(w+"-hunts.yml"),"world: "+w+"\nterrain: v4\n");
        var base=Valthera.load(layout);
        var syl=new Sylvaris(dir);
        var defaults=HuntingAtlas.load();
        assertEquals(new Point(20,-50),base.firstHunt());
        int next=1;
        for(int f=1;f<=7;f++){
            UpperHunts upper=switch(f){
                case 1->null;
                case 2->syl;
                case 3->new Khazrund(syl.book,dir);
                default->new Frontier(syl.book,f,dir);
            };
            var atlas=upper==null?base.atlas():upper.atlas();
            assertTrue(atlas.terrainV4());
            var old=defaults.get(f);
            assertFalse(old.terrainV4());
            assertEquals(old.zones(),atlas.zones());
            assertEquals(old.territories(),atlas.territories());
            assertEquals(old.arena(),atlas.arena());
            double prior=0,max=0;
            for(int i=0;i<6;i++){
                assertEquals(next,atlas.low(i));
                if(i%2==1){
                    assertEquals(atlas.high(i-1),atlas.high(i));
                    next=atlas.high(i)+1;
                }
                var c=atlas.waypoint(i).orElseThrow();
                var p=new Point(c.x()+.5,c.z()+.5);
                double d=p.distance(f==1?new Point(95,175):new Point(0,0));
                assertTrue(d>prior);
                max=Math.max(max,d);
                if(i%2==1)prior=max;
                var z=atlas.zones().get(i);
                assertSame(z,atlas.zone(p.x(),p.z()));
                int sites=0;
                for(int x=-44;x<=44;x++)for(int y=-44;y<=44;y++){
                    double dist=Math.hypot(x,y);
                    if(dist>=18 && dist<=44 && atlas.zone(p.x()+x,p.z()+y)==z)sites++;
                }
                assertTrue(sites>500,z.name());
                var ids=new ArrayList<>(z.normal());ids.add(z.elite());
                for(var id:ids){
                    var mob=syl.book.require(TowerPortal.FLOORS.get(f-1),id).mob();
                    for(boolean high:new boolean[]{false,true}){
                        var rng=new End(high);
                        int level=upper==null?base.levelAt(mob,p,rng):upper.level(mob,p,rng);
                        assertEquals(high?Math.min(atlas.high(i),mob.maxLevel()):Math.max(atlas.low(i),mob.minLevel()),level,id);
                    }
                }
            }
            assertEquals(old.maxLevel()+1,next);
        }
        assertEquals(51,next);
    }
    @Test void presetRejectsMixedLayoutsAndForeignWorld(@TempDir Path dir)throws Exception{
        var first=dir.resolve("valthera-layout.yml");
        Files.writeString(first,"terrain: v4\nworld: floor_02_sylvaris\n");
        assertThrows(IllegalArgumentException.class,()->Valthera.load(first));
        Files.writeString(dir.resolve("floor_02_sylvaris-hunts.yml"),"terrain: v4\nworld: floor_02_sylvaris\nhunts: []\n");
        assertThrows(java.io.IOException.class,()->HuntingAtlas.upper(2,dir));
    }
}
