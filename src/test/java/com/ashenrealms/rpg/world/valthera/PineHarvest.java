package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.character.XpProgression;
import com.ashenrealms.rpg.crafting.CraftingRecipe;
import java.util.*;

/** Synthetic solo encounters in the first V4 hunting zone. Skip elite candidates. */
public final class PineHarvest {
    private final Valthera rules;
    private final SplittableRandom rng;
    private final long seed;
    private int serial;
    public PineHarvest(Valthera rules,long seed) {
        this.rules=rules;
        this.seed=seed;
        rng=new SplittableRandom(seed);
    }
    public ValtheraLoot.Kill next(UUID owner,int level) {
        var site=rules.firstHunt();
        var zone=rules.zone(site);
        Valthera.Mob mob;
        do { mob=rules.registry().get(zone.roll(rng)); } while(mob.tier()==Valthera.Tier.ELITE);
        if(mob.tier()!=Valthera.Tier.NORMAL)throw new IllegalStateException(mob.id());
        return new ValtheraLoot.Kill(new UUID(seed,++serial),owner,1,mob.id(),rules.levelAt(mob,site,rng),level);
    }
    public ValtheraLoot.Result settle(ValtheraLoot loot,ValtheraLoot.Kill kill) {
        return loot.settle(kill,rng).join();
    }

    /** Estimate only. No kill rate, travel time, event boosts, party or quest payments. */
    public int estimate(CraftingRecipe recipe) {
        return estimate(recipe,false);
    }
    public int estimate(CraftingRecipe recipe,boolean diagnose) {
        int level=1;
        long gold=0,xp=0,a=0,b=0;
        UUID owner=new UUID(0,1);
        for(int n=1;n<=500;n++){
            var k=next(owner,level);
            var mob=rules.registry().get(k.mob());
            var drops=rules.rollMaterials(k.mob(),k.level(),level,rng);
            double factor=rules.multiplier(level-k.level());
            gold+=Math.round(rng.nextLong(mob.goldMin(),mob.goldMax()+1L)*factor);
            a+=drops.getOrDefault(recipe.materialAId(),0);
            b+=drops.getOrDefault(recipe.materialBId(),0);
            if(n==27 && diagnose) {
                if(gold<recipe.goldCost())shortGold++;
                if(a<recipe.materialAAmount())shortA++;
                if(b<recipe.materialBAmount())shortB++;
            }
            if(gold>=recipe.goldCost() && a>=recipe.materialAAmount() && b>=recipe.materialBAmount())return n;
            xp+=Math.round(mob.xp()*factor);
            while(level<XpProgression.LEVEL_CAP && xp>=XpProgression.requiredXp(level))
                xp-=XpProgression.requiredXp(level++);
        }
        throw new IllegalStateException("No starter by 500 kills for seed "+seed);
    }
    private int shortGold,shortA,shortB;
    public boolean missingGold(){return shortGold>0;}
    public boolean missingA(){return shortA>0;}
    public boolean missingB(){return shortB>0;}
}
