package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraSylvarisTest {
    @Test void wardenNativePhasesAndCancellation()throws Exception{
        var forest=new Sylvaris();
        assertTrue(forest.inArena(new Point(48,850)));
        assertFalse(forest.inArena(new Point(49,850)));
        assertFalse(forest.inArena(new Point(480,480)));
        var clock=new ForestWarden();
        assertNull(clock.start(20));
        var first=clock.start(3);
        for(int i=1;i<first.windup();i++)assertEquals(-1,clock.advance(.9,false));
        assertEquals(-1,clock.advance(.65,false));
        assertEquals(2,clock.phase());
        assertNull(clock.current());
        assertTrue(ForestWarden.awakening(clock.start(18)));
        assertEquals(-1,clock.advance(.62,true));
        assertNull(clock.current());
        assertTrue(ForestWarden.pillars(clock.start(20)));
        assertEquals(-1,clock.advance(.30,false));
        assertEquals(3,clock.phase());
        assertNull(clock.current());
        clock.advance(.80,false);
        assertEquals(3,clock.phase());
        assertThrows(IllegalArgumentException.class,()->clock.advance(Double.NaN,false));
    }
    @Test void wardenEightClipsAndNoExtraContacts(){
        var clock=new ForestWarden();
        var clips=new HashSet<String>();
        for(double fraction:new double[]{1,.65,.30}){
            clock.advance(fraction,false);
            for(int n=0;n<5;n++){
                var move=clock.start(2);
                assertNotNull(move);
                clips.add(move.clip());
                for(int tick=1,hit=0;tick<=move.duration();tick++){
                    int expected=hit<move.area().hits() && move.impact(hit)==tick?hit++:-1;
                    assertEquals(expected,clock.advance(fraction,false));
                }
                assertNull(clock.current());
            }
        }
        assertEquals(8,clips.size());
    }
    @Test void fourLairsOwnTheirTerritoryClipsAndDrops()throws Exception{
        var forest=new Sylvaris();
        assertEquals(4,forest.lairs().size());
        var clips=new HashSet<String>();
        var rng=new SplittableRandom(16);
        for(var den:forest.lairs()){
            assertTrue(forest.mini(den.mob()));
            assertFalse(forest.roaming(den.mob()));
            var point=den.center();
            assertEquals(den.mob(),forest.territory(point).mob());
            assertTrue(forest.sameHabitat(point,new Point(point.x()+24,point.z())));
            assertFalse(forest.sameHabitat(point,new Point(230,220)));
            assertNull(forest.zone(point));
            var spec=forest.book.require(Sylvaris.WORLD,den.mob()).mob();
            assertEquals(16,forest.level(spec,point,rng));
            for(var other:forest.lairs())if(!other.equals(den)){
                assertFalse(forest.sameHabitat(point,other.center()));
                assertThrows(IllegalArgumentException.class,()->forest.level(spec,other.center(),rng));
            }
            var style=forest.style(den.mob());
            assertEquals(5,style.moves().size());
            var brain=new ValtheraBehaviour.Brain(style);
            var fired=new HashSet<String>();
            for(int tick=0;tick<1600;tick++){
                var m=brain.begin(tick,2,false);
                if(m!=null)fired.add(m.clip());
                brain.advance(tick);
            }
            for(var move:style.moves()){
                assertTrue(fired.contains(move.clip()),move.clip());
                if(!move.clip().equals("attack"))assertTrue(clips.add(move.clip()));
                assertTrue(move.impact(move.area().hits()-1)<move.duration());
            }
            for(int i=0;i<200;i++){
                var loot=forest.miniMaterials(den.mob(),16,16,1,rng);
                assertEquals(3,loot.size());
                assertTrue(loot.get("mat_floor_03")>=10 && loot.get("mat_floor_03")<=15);
                assertTrue(loot.get("mat_floor_04")>=5 && loot.get("mat_floor_04")<=8);
                assertTrue(loot.get("stone_t2")>=3 && loot.get("stone_t2")<=5);
            }
            assertTrue(forest.miniMaterials(den.mob(),16,16,0,rng).isEmpty());
            assertThrows(IllegalArgumentException.class,()->forest.miniMaterials(den.mob(),15,16,1,rng));
        }
        assertEquals(16,clips.size());
        assertThrows(IllegalArgumentException.class,()->forest.miniMaterials("valthera_armored_warbear",16,16,1,rng));
    }
    @Test void allZonesHaveLocalSkillsLevelsAndSharedCap()throws Exception{
        var forest=new Sylvaris();
        var rules=Valthera.load();
        var rng=new SplittableRandom(20);
        var roster=new HashSet<String>();
        var views=List.of(new Point(230,-220),new Point(230,220),new Point(-230,-220),new Point(-230,220),new Point(-230,-600),new Point(220,-590));
        for(var p:views){
            var z=forest.zone(p);
            int i=views.indexOf(p);
            assertEquals(List.of(2,3,4,4,5,6).get(i),z.elitePct());
            var ids=new ArrayList<>(z.normal());ids.add(z.elite());
            for(var id:ids){
                roster.add(id);
                var m=forest.book.require(Sylvaris.WORLD,id).mob();
                var style=forest.style(id);
                assertEquals(m.poise(),style.poise());
                assertEquals(id.equals(z.elite())?3:2,style.moves().size());
                assertNotNull(new ValtheraBehaviour.Brain(style).begin(0,2,false));
                for(int j=0;j<60;j++){
                    int lv=forest.level(m,p,rng);
                    assertTrue(lv>=m.minLevel() && lv<=m.maxLevel());
                    assertTrue(lv>=9+2*(i/2) && lv<=11+3*(i/2));
                }
            }
            assertEquals(List.of(p),rules.anchors(Collections.nCopies(50,p),rng,forest::zone));
        }
        assertEquals(18,roster.size());
        for(var p:List.of(new Point(0,0),new Point(0,850),new Point(-420,-620),new Point(-640,120),new Point(640,140),new Point(380,-650)))
            assertNull(forest.zone(p));
    }
    @Test void rewardsNeverLeakOtherFloors()throws Exception{
        var forest=new Sylvaris();
        var rng=new SplittableRandom(18);
        for(String m:List.of("sylvaris_amber_beetle","sylvaris_antler_alpha")){
            var seen=new HashSet<String>();
            for(int i=0;i<300;i++)seen.addAll(forest.materials(m,11,11,1,rng).keySet());
            assertEquals(Set.of("mat_floor_03","mat_floor_04","stone_t2"),seen);
            assertTrue(forest.materials(m,11,11,0,rng).isEmpty());
        }
        for(String m:List.of("valthera_ash_boar","sylvaris_ancient_shellback","sylvaris_ancient_forest_warden"))
            assertThrows(IllegalArgumentException.class,()->forest.materials(m,16,16,1,rng));
    }
}
