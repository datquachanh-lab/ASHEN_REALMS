package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.stats.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.world.valthera.Valthera.*;

class ValtheraBalanceTest {
    @Test void densityAndRegions() throws Exception {
        var w=Valthera.load();
        int[] chances={100,90,80,60,40,20,0,0};
        for (int i=0;i<chances.length;i++) assertEquals(chances[i],w.densityPercent(i));
        for (int z:new int[]{59,60}) {
            var g=new Point(-100,z);
            var site=new SpawnSite(new Point(-80,z),g,0,0,0);
            var found=new HashSet<String>();
            var rng=new Random(62);
            for(int i=0;i<2000;i++) {
                var mob=w.spawn(site,rng).orElse(null);
                if(mob==null) continue;
                int level=w.levelAt(mob,g,rng);
                assertTrue(level>=mob.minLevel() && level<=mob.maxLevel());
                assertTrue(z==59 ? level<=3 : level>=3 && level<=6);
                if(mob.tier()==Tier.NORMAL) found.add(mob.id());
            }
            assertEquals(4,found.size());
            assertEquals(z==59,found.contains("valthera_ash_boar"));
            assertEquals(z==60,found.contains("valthera_pebble_golem"));
        }
    }

    @Test void allSpeciesDropThresholdsAndBudgets() throws Exception {
        var w=Valthera.load();
        var sums=new EnumMap<Tier,int[]>(Tier.class);
        for(var m:w.registry().values()) {
            int[] sum=sums.computeIfAbsent(m.tier(),k->new int[3]);
            for(int i=0;i<100;i++) {
                double roll=i;
                var result=w.rollMaterials(m.id(),m.minLevel(),m.minLevel(),new Random(1){
                    @Override public double nextDouble(double bound) {return roll;}
                });
                int index=0;
                for(String key:List.of("mat_floor_01","mat_floor_02","stone_t1"))
                    sum[index++]+=result.containsKey(key)?1:0;
            }
        }
        assertArrayEquals(new int[]{480,180,60},sums.get(Tier.NORMAL));
        assertArrayEquals(new int[]{480,300,150},sums.get(Tier.ELITE));
        assertArrayEquals(new int[]{400,400,400},sums.get(Tier.MINI_BOSS));
        assertArrayEquals(new int[]{100,100,100},sums.get(Tier.WORLD_GUARDIAN));
    }

    @Test void neutralStrikeMatchesCore() throws Exception {
        var calc=new DamageCalculator();
        for(var m:Valthera.load().registry().values()) {
            for(var type:List.of(DamageType.PHYSICAL,DamageType.MAGICAL)) {
                double dmg=calc.calculate(new DamageInput(type,new DamageInput.Power(30,0,1),
                        new DamageInput.Armor(m.defense(),m.resistance(),0,0),new DamageInput.Element(0,0),
                        new DamageInput.Critical(false,0,1.5,0),List.of(),List.of(),false,false,false),0.5).finalDamage();
                int armor=type==DamageType.PHYSICAL?m.defense():m.resistance();
                assertEquals(Math.ceil(m.hp()*(150+armor)/4500.0),Math.ceil(m.hp()/dmg),m.id());
            }
        }
    }
}
