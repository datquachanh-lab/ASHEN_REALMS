package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.*;
import java.util.*;
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.world.valthera.Valthera.*;

class ValtheraMinesTest {
    private final Khazrund mines=new Khazrund(TowerBestiary.load());
    ValtheraMinesTest()throws Exception{}
    @Test void nativeRosterAndLevelBands()throws Exception{
        var rng=new SplittableRandom(416);
        var atlas=HuntingAtlas.load().get(3);
        Set<String> names=new HashSet<>();
        List<Point> sites=List.of(new Point(230,-220),new Point(230,220),new Point(-230,-220),
                new Point(-230,220),new Point(-230,-600),new Point(220,-590));
        for(int i=0;i<6;i++){
            var p=sites.get(i);
            var z=mines.zone(p);
            assertEquals(atlas.zones().get(i),z);
            Set<String> ids=new HashSet<>(z.normal());
            ids.add(z.elite());
            for(var id:ids){
                var m=mines.species(id);
                names.add(mines.style(id).moves().getFirst().name());
                assertEquals(List.of("skill_1","attack"),mines.style(id).moves().stream().map(ValtheraBehaviour.Move::clip).toList());
                for(int t=0;t<250;t++){
                    int lvl=mines.level(m,p,rng);
                    assertTrue(lvl>=17+2*(i/2) && lvl<=19+2*(i/2) && lvl>=m.minLevel() && lvl<=m.maxLevel());
                }
            }
            var elite=mines.species(z.elite());
            var other=sites.get((i+1)%6);
            assertThrows(IllegalArgumentException.class,()->mines.level(elite,other,rng));
        }
        assertEquals(18,names.size());
        assertNull(mines.zone(new Point(0,0)));
        assertNull(mines.zone(new Point(0,860)));
        atlas.lairs().values().forEach(l->assertNull(mines.zone(new Point(l.x(),l.z()))));
        assertFalse(mines.roaming("khazdrumm_forge_scorpion"));
        for(String id:List.of("sylvaris_amber_beetle",atlas.guardian()))
            assertThrows(IllegalArgumentException.class,()->mines.species(id));
    }
    @Test void fourDedicatedLairsAndNativeMoves(){
        var rng=new SplittableRandom(17);
        assertEquals(4,mines.lairs().size());
        Set<String> unique=new HashSet<>();
        for(var lair:mines.lairs()){
            var mob=mines.species(lair.mob());
            assertTrue(mines.mini(mob.id()));
            assertFalse(mines.roaming(mob.id()));
            assertEquals(23,mines.level(mob,lair.center(),rng));
            assertEquals(4014,mob.hp());
            assertEquals(5,mines.style(mob.id()).moves().size());
            for(var move:mines.style(mob.id()).moves()){
                if(!move.clip().equals("attack"))assertTrue(unique.add(move.clip()));
                assertTrue(move.impact(move.area().hits()-1)<move.duration());
            }
            for(var other:mines.lairs())if(other!=lair){
                assertFalse(mines.sameHabitat(lair.center(),other.center()));
                assertThrows(IllegalArgumentException.class,()->mines.level(mob,other.center(),rng));
            }
            assertThrows(IllegalArgumentException.class,()->mines.materials(mob.id(),22,23,1,rng));
            assertTrue(mines.materials(mob.id(),23,23,0,rng).isEmpty());
            for(int n=0;n<100;n++){
                var drop=mines.materials(mob.id(),23,23,1,rng);
                assertTrue(drop.get("mat_floor_05")>=10 && drop.get("mat_floor_05")<=15);
                assertTrue(drop.get("mat_floor_06")>=5 && drop.get("mat_floor_06")<=8);
                assertTrue(drop.get("stone_t3")>=3 && drop.get("stone_t3")<=5);
            }
        }
        assertEquals(16,unique.size());
    }
    @Test void ironColossusNeverCastsForestAnimations(){
        var clock=new ForestWarden(mines);
        assertEquals(8,ForestWarden.IRON.size());
        Set<String> seen=new HashSet<>();
        for(double hp:new double[]{1,.65,.30}){
            clock.advance(hp,false);
            for(int i=0;i<5;i++){
                var move=clock.start(3);
                assertTrue(ForestWarden.IRON.contains(move));
                assertFalse(ForestWarden.MOVES.contains(move));
                seen.add(move.clip());
                int impacts=0;
                for(int tick=0;tick<move.duration();tick++)if(clock.advance(hp,false)>=0)impacts++;
                assertEquals(move.area().hits(),impacts);
            }
        }
        assertEquals(8,seen.size());
        assertNotNull(clock.start(2));
        clock.advance(.2,true);
        assertNull(clock.current());
    }
    @Test void independentMaterialRollsAndPenalty(){
        var rng=new SplittableRandom(416);
        for(boolean elite:List.of(false,true)){
            var id=elite?"khazdrumm_clockwork_valkyrie":"khazdrumm_basalt_crab";
            for(double factor:new double[]{1,.7,.25,.05,0}){
                int[] n=new int[3];
                var keys=List.of("mat_floor_05","mat_floor_06","stone_t3");
                for(int i=0;i<30000;i++){
                    var drops=mines.materials(id,19,19,factor,rng);
                    for(var e:drops.entrySet()){
                        int k=keys.indexOf(e.getKey());
                        assertTrue(k>=0);
                        n[k]++;
                        assertTrue(e.getValue()>=(elite && k==0?3:1));
                        assertTrue(e.getValue()<=(elite?new int[]{5,3,2}:new int[]{2,1,1})[k]);
                    }
                }
                for(int j=0;j<3;j++)assertEquals(factor*(elite?new double[]{.8,.5,.25}:new double[]{.4,.15,.05})[j],
                        n[j]/30000.0,factor==0?0:.012);
            }
        }
    }
}
