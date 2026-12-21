package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.character.XpProgression;
import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.valthera.Valthera.Mob;
import java.util.*;
import java.util.function.Function;

/** Expected solo XP per species roll. Never calls a loot RNG or touches a player. */
public final class HuntForecast {
    public record Estimate(int minPercent,int maxPercent,double xp) {
        public long kills(int level,long current){
            if(level<1 || level>=XpProgression.LEVEL_CAP || current<0 || xp<=0)return 0;
            long missing=XpProgression.requiredXp(level)-current;
            return missing<=0?0:(long)Math.ceil(missing/xp);
        }
    }
    private final Estimate[][] estimates;
    public HuntForecast(HuntingAtlas.Floor atlas,Function<String,Mob> lookup,Valthera rules){
        if(!atlas.terrainV4())throw new IllegalArgumentException("V4 only");
        estimates=new Estimate[atlas.zones().size()][XpProgression.LEVEL_CAP+1];
        for(int i=0;i<estimates.length;i++){
            var zone=atlas.zones().get(i);
            var ids=new ArrayList<>(zone.normal());
            ids.add(zone.elite());
            List<Mob> mobs=ids.stream().map(lookup).toList();
            for(int player=1;player<=XpProgression.LEVEL_CAP;player++){
                int min=Integer.MAX_VALUE,max=0;
                double total=0;
                for(var mob:mobs){
                    int low=Math.max(atlas.low(i),mob.minLevel());
                    int high=Math.min(atlas.high(i),mob.maxLevel());
                    if(low>high)throw new IllegalArgumentException(mob.id());
                    int weight=mob.id().equals(zone.elite())?zone.elitePct()*4:100-zone.elitePct();
                    for(int level=low;level<=high;level++){
                        double factor=rules.multiplier(player-level);
                        int percent=(int)Math.round(factor*100);
                        min=Math.min(min,percent);
                        max=Math.max(max,percent);
                        total+=(double)weight*Math.round(mob.xp()*factor)/(high-low+1);
                    }
                }
                estimates[i][player]=new Estimate(min,max,player==XpProgression.LEVEL_CAP?0:total/400);
            }
        }
    }
    public Estimate at(int index,int level){
        if(index<0||index>=estimates.length||level<1||level>XpProgression.LEVEL_CAP)return null;
        return estimates[index][level];
    }
}
