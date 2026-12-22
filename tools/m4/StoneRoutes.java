package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.character.XpProgression;
import java.util.*;
import com.google.gson.Gson;

/** Synthetic solo kills conditional on a successful spawn. Does not start a server. */
public final class StoneRoutes {
    static final int SAMPLES=10000;
    static final String STONE="stone_t1";
    record Stats(int level,String policy,int field,int median,int p90,int p99,int seenMedian,
                 int seenP90,int over100,int minElite,int maxElite,double mean){}
    record Area(int field,String name,int low,int high,int elitePercent,List<Double> stonePct){}
    static int quantile(int[] sorted,int percent){return sorted[(sorted.length*percent-1)/100];}
    public static void main(String[] args)throws Exception{
        var rules=Valthera.load(java.nio.file.Path.of(args[0]));
        var atlas=rules.atlas();
        var mobs=rules.registry();
        var sources=new FieldSources(rules,null,mobs::get);
        var areas=new ArrayList<Area>();
        int[] recommendation=new int[XpProgression.LEVEL_CAP+1];
        for(int n=1;n<recommendation.length;n++)
            recommendation[n]=sources.upgradeStone(n,95.5,175.5).source().index();
        for(int i=0;i<6;i++){
            var zone=atlas.zones().get(i);
            var pct=new ArrayList<Double>();
            for(int n=1;n<=8;n++)pct.add(Math.round(sources.stonePercent(i,n)*10000)/10000d);
            areas.add(new Area(i+1,zone.name(),atlas.low(i),atlas.high(i),zone.elitePct(),pct));
        }
        var results=new ArrayList<Stats>();
        for(int initial:new int[]{2,4,6,8})for(int policy=0;policy<9;policy++){
            int[] count=new int[SAMPLES],seen=new int[SAMPLES];
            int minElite=Integer.MAX_VALUE,maxElite=0;
            var rng=new SplittableRandom(71000L+initial*100+policy);
            for(int trial=0;trial<SAMPLES;trial++){
                int lv=initial,stones=0,eliteKills=0;
                long xp=0;
                while(stones<2){
                    if(++seen[trial]>100000)throw new AssertionError("unbounded");
                    int i=policy<6?policy:recommendation[lv];
                    var zone=atlas.zones().get(i);
                    var id=zone.roll(rng);
                    boolean elite=zone.elite().equals(id);
                    if((policy==7&&!elite)||(policy==8&&elite))continue;
                    if(elite)eliteKills++;
                    var mob=mobs.get(id);
                    int level=atlas.level(zone,mob,rng);
                    count[trial]++;
                    stones+=rules.rollMaterials(id,level,lv,rng).getOrDefault(STONE,0);
                    xp+=Math.round(mob.xp()*rules.multiplier(lv-level));
                    while(lv<XpProgression.LEVEL_CAP && xp>=XpProgression.requiredXp(lv))
                        xp-=XpProgression.requiredXp(lv++);
                }
                minElite=Math.min(minElite,eliteKills);
                maxElite=Math.max(maxElite,eliteKills);
            }
            Arrays.sort(count);Arrays.sort(seen);
            results.add(new Stats(initial,switch(policy){
                case 6->"guide";case 7->"guideEliteOnly";case 8->"guideNormalOnly";default->"fixed";
            },1+(policy<6?policy:recommendation[initial]),quantile(count,50),quantile(count,90),
                quantile(count,99),quantile(seen,50),quantile(seen,90),
                (int)Arrays.stream(count).filter(n->n>100).count(),minElite,maxElite,
                Arrays.stream(count).average().orElseThrow()));
        }
        record Report(int trialsPerCase,List<Area> areas,List<Stats> results){}
        System.out.write(new Gson().toJson(new Report(SAMPLES,areas,results)).getBytes(java.nio.charset.StandardCharsets.UTF_8));
        System.out.flush();
    }
}
