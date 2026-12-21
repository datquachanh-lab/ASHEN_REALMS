package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.gui.ForgeSources;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.character.XpProgression;
import java.nio.file.*;
import java.io.*;
import java.util.*;

/** Offline comparison only. No player state, DB, command or XP grant. */
public final class FarmJourney {
    static final int N=500;
    static int p(int[] data,int percent){
        return Arrays.stream(data).sorted().skip((long)percent*N/100-1).findFirst().orElseThrow();
    }
    public static void main(String[] args)throws Exception{
        var cfg=Path.of("src/main/resources/config");
        var upgrades=CraftingConfigLoader.loadEnhancement(cfg.resolve("enhancement.yml"));
        var items=ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
        var starter=CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml")).findByTemplateId("wpn_vanguard_greatsword").orElseThrow();
        var path=Path.of(args[1]);
        var rules=Valthera.load(path.resolve("valthera-layout.yml"));
        var forest=new Sylvaris(path);
        var book=forest.book;
        try(var out=new PrintWriter(args[0],java.nio.charset.StandardCharsets.UTF_8)){
            out.println("floor\tstart\tgoal\tbudget\tpaths\txp50\txp90\tupgrade50\tupgrade90\tcombined50\tcombined90\tshortGold\tshortStone\tshortEither");
            for(int f=1;f<=7;f++){
                UpperHunts u=switch(f){case 1->null;case 2->forest;case 3->new Khazrund(book,path);default->new Frontier(book,f,path);};
                var atlas=f==1?rules.atlas():u.atlas();
                var q=switch(f){case 1->rules.quests();case 2->forest.quests();case 3->((Khazrund)u).quests();default->((Frontier)u).quests();};
                int start=Math.max(1,atlas.minLevel()-1),goal=q.requiredLevel();
                if(!atlas.terrainV4()||goal!=atlas.maxLevel())throw new AssertionError();
                var rule=upgrades.findUpgradeRule(ForgeSources.dropTier(f)).orElseThrow();
                String stone=items.findStone(rule.stoneTier()).orElseThrow().id();
                long cash=0,grant=0;
                if(f<7)for(int step=1;step<=2;step++){
                    cash+=q.reward(step).gold();grant+=q.reward(step).stones().getOrDefault(stone,0);
                }
                if(f==1)cash-=starter.goldCost();
                for(int budget:new int[]{0,40,80,120}){
                    int[] reach=new int[N],forge=new int[N],both=new int[N];
                    int shortGold=0,shortStone=0,shortEither=0;
                    for(int n=0;n<N;n++){
                        long seed=568931L+f*100000L+n;
                        Random rng=new Random(seed),roll=new Random(seed+7000000);
                        int misses=0;
                        while(misses<rule.pityThreshold()&&roll.nextDouble()>=rule.successRate())misses++;
                        long money=f==7?0:rule.goldCost()*(misses+1)-cash;
                        long stones=f==7?0:rule.stoneCost()*(misses+1)-grant;
                        int level=start,count=0;
                        long xp=0;
                        while(level<goal||money>0||stones>0){
                            if(++count>100000)throw new AssertionError("unreachable "+f);
                            int j=0;
                            while(j<4&&level>atlas.high(j))j+=2;
                            j+=rng.nextInt(2);
                            var site=atlas.waypoint(j).orElseThrow();
                            var pos=new Valthera.Point(site.x()+.5,site.z()+.5);
                            var id=atlas.zones().get(j).roll(rng);
                            var m=f==1?rules.registry().get(id):book.require(u.worldName(),id).mob();
                            int lvl=f==1?rules.levelAt(m,pos,rng):u.level(m,pos,rng);
                            double k=rules.multiplier(level-lvl);
                            var loot=switch(f){
                                case 1->rules.rollMaterials(id,lvl,level,rng);
                                case 2->forest.materials(id,lvl,level,k,rng);
                                case 3->((Khazrund)u).materials(id,lvl,level,k,rng);
                                default->((Frontier)u).materials(m,lvl,level,k,rng);
                            };
                            if(money>0||stones>0){
                                money-=Math.round(rng.nextLong(m.goldMin(),(long)m.goldMax()+1)*k);
                                stones-=loot.getOrDefault(stone,0);
                                if(money<=0&&stones<=0)forge[n]=count;
                            }else rng.nextLong(m.goldMin(),(long)m.goldMax()+1);
                            if(level<XpProgression.LEVEL_CAP){
                                long cost=XpProgression.requiredXp(level);
                                long base=Math.round(m.xp()*k);
                                xp+=budget==0||level>=goal?base:Math.max(base,Math.ceilDiv(cost,budget));
                                while(level<XpProgression.LEVEL_CAP&&xp>=XpProgression.requiredXp(level)){
                                    xp-=XpProgression.requiredXp(level++);
                                }
                                if(level>=goal&&reach[n]==0){
                                    reach[n]=count;
                                    if(money>0)shortGold++;
                                    if(stones>0)shortStone++;
                                    if(money>0||stones>0)shortEither++;
                                }
                            }
                        }
                        both[n]=count;
                        if(count!=Math.max(reach[n],forge[n]))throw new AssertionError();
                    }
                    out.printf("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d%n",f,start,goal,budget,N,
                        p(reach,50),p(reach,90),p(forge,50),p(forge,90),p(both,50),p(both,90),shortGold,shortStone,shortEither);
                }
            }
            if(out.checkError())throw new IOException("journey");
        }
    }
}
