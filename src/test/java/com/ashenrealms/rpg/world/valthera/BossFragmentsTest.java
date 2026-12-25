package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.HuntingAtlas;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class BossFragmentsTest {
    private static Random fixed(double number){
        return new Random(){
            @Override public int nextInt(int bound){return ((int)number)%bound;}
            @Override public double nextDouble(double bound){return number;}
        };
    }
    private Valthera.Mob mob(String id,Valthera.Tier tier){
        return new Valthera.Mob(id,tier,1,1,1,1,1,1,id,1,1,1,1,1);
    }
    @Test void allTwentyEightLairsProduceOnlyTheirOwnKey()throws Exception{
        var atlas=HuntingAtlas.load();
        var assets=new HashSet<String>();
        for(int floor=1;floor<=7;floor++){
            var sites=atlas.get(floor).territories();
            assertEquals(4,sites.size());
            assets.add(BossFragments.chest(floor));
            for(var site:sites){
                int slot=BossFragments.index(floor,site.mob());
                var mob=mob(site.mob(),Valthera.Tier.MINI_BOSS);
                var key=BossFragments.key(floor,slot);
                assertEquals(Map.of(key,1),BossFragments.roll(Map.of(),floor,mob,1,fixed(74)));
                assertEquals(Map.of(),BossFragments.roll(Map.of(),floor,mob,1,fixed(75)));
                assets.add(key);
                assets.add(BossFragments.shard(floor,slot));
            }
        }
        assertEquals(63,assets.size());
        assertTrue(assets.stream().allMatch(BossFragments::tradable));
        for(String id:List.of("key_8_1","key_1_5","chest_0","boss_bind_v1","summon_2_0","key_1_1/x"))
            assertFalse(BossFragments.tradable(id));
    }
    @Test void chestAndShardOddsRespectFarmPenaltyAndKeepExistingLoot(){
        for(boolean elite:List.of(false,true)){
            var m=mob("test",elite?Valthera.Tier.ELITE:Valthera.Tier.NORMAL);
            for(int sample=0;sample<100;sample++){
                var drops=BossFragments.roll(Map.of("stone_t1",2),2,m,1,fixed(sample));
                assertEquals(2,drops.get("stone_t1"));
                assertEquals(sample<(elite?BossFragments.ELITE_CHEST_PERCENT:BossFragments.NORMAL_CHEST_PERCENT),drops.containsKey("chest_2"));
                assertEquals(sample<(elite?BossFragments.ELITE_SHARD_PERCENT:BossFragments.NORMAL_SHARD_PERCENT),drops.containsKey("summon_2_"+(sample%4+1)));
            }
            double shardRate=elite?BossFragments.ELITE_SHARD_PERCENT:BossFragments.NORMAL_SHARD_PERCENT;
            double chestRate=elite?BossFragments.ELITE_CHEST_PERCENT:BossFragments.NORMAL_CHEST_PERCENT;
            String hitShard="summon_2_"+(((int)(shardRate-0.01))%4+1);
            String missShard="summon_2_"+(((int)shardRate)%4+1);
            assertTrue(BossFragments.roll(Map.of(),2,m,1,fixed(shardRate-0.01)).containsKey(hitShard));
            assertFalse(BossFragments.roll(Map.of(),2,m,1,fixed(shardRate)).containsKey(missShard));
            assertTrue(BossFragments.roll(Map.of(),2,m,1,fixed(chestRate-0.01)).containsKey("chest_2"));
            assertFalse(BossFragments.roll(Map.of(),2,m,1,fixed(chestRate)).containsKey("chest_2"));
            assertTrue(BossFragments.roll(Map.of(),1,m,.05,fixed(3)).isEmpty());
        }
        assertTrue(BossFragments.roll(Map.of(),1,mob("boss",Valthera.Tier.WORLD_GUARDIAN),1,fixed(0)).isEmpty());
    }
}
