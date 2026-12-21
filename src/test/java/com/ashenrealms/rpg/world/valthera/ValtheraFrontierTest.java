package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.world.valthera.Valthera.Point;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraFrontierTest {
    @Test void stagingAreaNeverOverlapsGuardianOrSummons() throws Exception {
        var book=TowerBestiary.load();
        for(int n=4;n<=7;n++){
            var region=new Frontier(book,n);
            var center=region.arena();
            var site=region.rally();
            int radius=book.require(region.worldName(),region.guardian().id()).clearance().radius();
            assertFalse(region.atRally(new Point(center.x(),center.z())));
            assertFalse(region.atRally(new Point(site.x()+.5,site.z()+4.51)));
            for(int x=-4;x<=4;x++)for(int z=-4;z<=4;z++){
                if(x*x+z*z>16)continue;
                var p=new Point(site.x()+x+.5,site.z()+z+.5);
                assertTrue(region.atRally(p));
                assertTrue(center.z()+.5-p.z()>radius+1);
                assertTrue(center.z()+.5-p.z()>book.require(region.worldName(),region.reinforcement()).clearance().radius()+1);
            }
        }
    }
    @Test void guardianClockUsesOnlyItsOwnEightSkills() throws Exception {
        var book=TowerBestiary.load();
        for(int floor=4;floor<=7;floor++){
            var region=new Frontier(book,floor);
            var clock=new ForestWarden(region);
            var allowed=region.style(region.guardian().id()).moves().subList(0,8);
            Set<String> seen=new HashSet<>();
            for(double health:new double[]{1,.6,.25}){
                clock.advance(health,false);
                for(int n=0;n<4;n++){
                    var cast=clock.start(1);
                    assertTrue(allowed.contains(cast));
                    seen.add(cast.clip());
                    int hits=0;
                    for(int tick=0;tick<cast.duration();tick++)if(clock.advance(health,false)>=0)hits++;
                    assertEquals(cast.area().hits(),hits);
                    assertNull(clock.current());
                }
            }
            assertEquals(8,seen.size());
        }
    }
    @Test void nativeClipsNeverResolveAcrossFloors() throws Exception {
        var book=TowerBestiary.load();
        var all=HuntingAtlas.load();
        int moves=0;
        for(int floor=4;floor<=7;floor++){
            var hunts=new Frontier(book,floor);
            assertTrue(hunts.roaming(hunts.reinforcement()));
            for(var entry:all.entrySet()){
                var f=entry.getValue();
                var ids=new HashSet<>(f.lairs().keySet());
                ids.add(f.guardian());
                for(var zone:f.zones()){ids.addAll(zone.normal());ids.add(zone.elite());}
                assertEquals(23,ids.size());
                for(String id:ids){
                    if(entry.getKey()!=floor){
                        assertFalse(hunts.mini(id)||hunts.roaming(id));
                        assertThrows(IllegalArgumentException.class,()->hunts.style(id));
                        assertThrows(IllegalArgumentException.class,()->book.require(hunts.worldName(),id));
                        continue;
                    }
                    var profile=hunts.style(id);
                    assertEquals("attack",profile.moves().getLast().clip());
                    assertEquals(1,profile.moves().stream().filter(m->m.clip().equals("attack")).count());
                    for(var move:profile.moves()){
                        assertTrue(move.impact(0)>0 && move.impact(move.area().hits()-1)<move.duration());
                        assertTrue(move.cooldown()>=move.duration());
                        moves++;
                    }
                }
            }
        }
        assertEquals(284,moves);
    }

    @Test void districtsAndLairsKeepNativeLevels() throws Exception {
        var book=TowerBestiary.load();
        var rng=new Random(45);
        for(int floor=4;floor<=7;floor++){
            var hunts=new Frontier(book,floor);
            var seen=new HashSet<HuntingAtlas.Zone>();
            for(int x=-1200;x<=1200;x+=20)for(int z=-1200;z<=1200;z+=20){
                var p=new Point(x,z);
                var zone=hunts.zone(p);
                if(zone==null || !seen.add(zone))continue;
                var ids=new ArrayList<>(zone.normal());
                ids.add(zone.elite());
                for(String id:ids){
                    var mob=book.require(hunts.worldName(),id).mob();
                    int level=hunts.level(mob,p,rng);
                    assertTrue(level>=mob.minLevel() && level<=mob.maxLevel());
                }
                assertThrows(IllegalArgumentException.class,()->hunts.level(hunts.guardian(),p,rng));
            }
            assertEquals(6,seen.size());
            for(var lair:hunts.lairs()){
                var p=new Point(lair.x(),lair.z());
                assertNull(hunts.zone(p));
                for(var other:hunts.lairs()){
                    var mob=book.require(hunts.worldName(),other.mob()).mob();
                    if(other.equals(lair))assertEquals(mob.maxLevel(),hunts.level(mob,p,rng));
                    else assertThrows(IllegalArgumentException.class,()->hunts.level(mob,p,rng));
                }
            }
        }
    }
}
