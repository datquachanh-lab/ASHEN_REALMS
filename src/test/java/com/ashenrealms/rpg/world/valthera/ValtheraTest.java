package com.ashenrealms.rpg.world.valthera;

import org.junit.jupiter.api.*;
import java.io.IOException;
import java.util.*;
import static com.ashenrealms.rpg.world.valthera.Valthera.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraQuests.Facts;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraTest {
    static Valthera world;
    static final Point ORIGIN = new Point(0,0);
    static final SpawnSite OPEN = new SpawnSite(ORIGIN,new Point(18,0),5,119,600);
    @BeforeAll static void loadConfig() throws IOException { world = Valthera.load(); }

    @Test void everySpawnTicket() {
        assertEquals(23,world.registry().size());
        int[] counts = new int[4];
        var north=new SpawnSite(new Point(95,-445),new Point(95,-465),0,0,600);
        for (int i=0;i<10000;i++){
            var coast=world.spawn(OPEN,ticket(i));
            var high=world.spawn(north,ticket(i));
            assertEquals(i<9800?Tier.NORMAL:Tier.ELITE,coast.orElseThrow().tier());
            assertEquals(i<9400?Tier.NORMAL:Tier.ELITE,high.orElseThrow().tier());
            counts[coast.orElseThrow().tier().ordinal()]++;
        }
        assertArrayEquals(new int[]{9800,200,0,0},counts);
        for (Mob mob : world.registry().values()) {
            assertTrue(mob.minLevel()>0 && mob.minLevel()<=mob.maxLevel() && mob.hp()>0);
            assertTrue(mob.goldMin()<=mob.goldMax());
        }
    }
    private static Random ticket(int index) {
        return new Random(0) {
            @Override public int nextInt(int bound) { return bound==10000 ? index : 0; }
        };
    }
    @Test void exclusionsAndCooldown() {
        for (SpawnSite blocked : List.of(
                new SpawnSite(ORIGIN,new Point(17,0),0,0,600),
                new SpawnSite(ORIGIN,new Point(-45,0),0,0,600),
                new SpawnSite(ORIGIN,new Point(-44,0),6,6,600),
                new SpawnSite(ORIGIN,new Point(-44,0),0,120,600),
                new SpawnSite(new Point(235,175),new Point(215,175),0,0,600),
                new SpawnSite(new Point(215,175),new Point(235,175),0,0,600),
                new SpawnSite(new Point(550,480),new Point(525,480),0,0,600),
                new SpawnSite(new Point(-90,0),new Point(-110,0),0,0,599)))
            assertTrue(world.spawn(blocked,ticket(9999)).isEmpty(),blocked.toString());
        // Both are 44 blocks away, but the eastern edge of Pine Coast ends at X=40.
        assertTrue(world.spawn(new SpawnSite(ORIGIN,new Point(44,0),0,0,0),ticket(0)).isEmpty());
        assertTrue(world.spawn(new SpawnSite(ORIGIN,new Point(-44,0),0,0,0),ticket(0)).isPresent());
    }
    @Test void guardianRequiresArenaPartyAndKey() {
        var p = new Point(480,480);
        assertTrue(world.challenge(p,1,false).isEmpty());
        assertTrue(world.challenge(ORIGIN,1,true).isEmpty());
        assertTrue(world.challenge(p,6,true).isEmpty());
        assertTrue(world.challenge(p,0,true).isEmpty());
        assertEquals(new Guardian(1,1,false,false),world.challenge(p,1,true).orElseThrow());
        assertEquals(new Guardian(3.6,1.6,true,true),world.challenge(p,5,true).orElseThrow());
    }
    @Test void antiFarmBoundaries() {
        assertArrayEquals(new double[]{1,1.1,1.1,1,1,.7,.7,.25,.25,.05},
                Arrays.stream(new int[]{-11,-10,-5,-4,0,1,5,6,10,11}).mapToDouble(world::multiplier).toArray());
    }
    @Test void canonicalDropsSeparateFromProgression() {
        for (var mob:world.registry().values()) {
            var rolled = world.rollMaterials(mob.id(),mob.minLevel(),mob.minLevel(),new Random(7) {
                @Override public double nextDouble(double bound) { return 0; }
            });
            assertEquals(Set.of("mat_floor_01","mat_floor_02","stone_t1"),rolled.keySet());
            assertTrue(rolled.values().stream().allMatch(i->i>0));
        }
        assertThrows(IllegalArgumentException.class,()->world.rollMaterials("unknown",1,1,new Random()));
        assertThrows(IllegalArgumentException.class,()->world.rollMaterials("valthera_fallen_guardian",1,1,new Random()));
    }
    @Test void questChain() {
        var q = world.quests();
        String npc = "npc_world_01_quest", forge = "npc_world_01_blacksmith", gate = "npc_world_01_gatekeeper";
        assertTrue(q.evaluate(new Facts(0,gate,Map.of(),Map.of(),0,false)).isEmpty());
        assertEquals(150,q.evaluate(new Facts(0,npc,Map.of(),Map.of(),0,false)).orElseThrow().gold());
        var wolf = Map.of("valthera_ashen_wolf",8);
        var mats = Map.of("mat_floor_01",4L,"mat_floor_02",2L);
        assertTrue(q.evaluate(new Facts(1,npc,wolf,Map.of(),0,false)).isEmpty());
        assertTrue(q.evaluate(new Facts(1,npc,Map.of("valthera_timber_bear",8),mats,0,false)).isEmpty());
        assertEquals(Map.of("stone_t1",2),q.evaluate(new Facts(1,npc,wolf,mats,0,false)).orElseThrow().stones());
        assertTrue(q.evaluate(new Facts(2,forge,wolf,mats,1,false)).isEmpty());
        assertEquals(300,q.evaluate(new Facts(2,forge,wolf,mats,2,false)).orElseThrow().gold());
        var hunt = Map.of("valthera_briar_stalker",2,"valthera_armored_warbear",1);
        assertTrue(q.evaluate(new Facts(3,gate,wolf,mats,2,false)).isEmpty());
        assertEquals(Set.of("challenge_key_world_01"),q.evaluate(new Facts(3,gate,hunt,mats,2,false)).orElseThrow().proofs());
        var kill = Map.of("valthera_fallen_guardian",1);
        assertTrue(q.evaluate(new Facts(4,gate,kill,mats,2,false)).isEmpty());
        assertTrue(q.evaluate(new Facts(4,gate,hunt,mats,2,true)).isEmpty());
        var proofs = q.evaluate(new Facts(4,gate,kill,mats,2,true)).orElseThrow().proofs();
        assertFalse(q.canUnlockFloorTwo(7,5,proofs));
        assertFalse(q.canUnlockFloorTwo(8,4,proofs));
        assertFalse(q.canUnlockFloorTwo(8,5,Set.of("floor_01_seal")));
        assertTrue(q.canUnlockFloorTwo(8,5,proofs));
        assertTrue(q.evaluate(new Facts(5,gate,kill,mats,2,true)).isEmpty());
    }
}
