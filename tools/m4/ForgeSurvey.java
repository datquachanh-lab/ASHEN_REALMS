package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.gui.ForgeSources;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.world.*;
import java.util.*;
import java.nio.file.Path;
import java.io.*;
import static com.ashenrealms.rpg.world.valthera.Valthera.Point;

/** Conditional hunt cost, with fixed player level and no other sources of income. */
public final class ForgeSurvey {
    static final int TRIALS=2000,SAMPLES=20000;
    static final long SEED=763144059L;
    static final class Zone {
        final int floor;
        final HuntingAtlas.Zone zone;
        final Point point;
        final Valthera rules;
        final UpperHunts upper;
        final TowerBestiary book;
        final int[] gold=new int[SAMPLES],stones=new int[SAMPLES];
        final int[] bonusGold=new int[SAMPLES],bonusStones=new int[SAMPLES];
        final String stone;
        Zone(int f,HuntingAtlas.Zone z,Valthera rules,UpperHunts upper,TowerBestiary book,String stone){
            this.floor=f;this.zone=z;this.rules=rules;this.upper=upper;this.book=book;this.stone=stone;
            point=find();
        }
        Point find(){
            for(int x=-1200;x<=1200;x+=8)for(int z=-1200;z<=1200;z+=8){
                Point p=new Point(x+.5,z+.5);
                if(zone.equals(upper==null?rules.zone(p):upper.zone(p)))return p;
            }
            throw new IllegalStateException(zone.name());
        }
        void sample(int player,Random rng){
            var species=new HashSet<String>();
            for(int i=0;i<SAMPLES;i++){
                var id=zone.roll(rng);
                species.add(id);
                var m=floor==1?rules.registry().get(id):book.require(upper.worldName(),id).mob();
                int lvl=floor==1?rules.levelAt(m,point,rng):upper.level(m,point,rng);
                double k=rules.multiplier(player-lvl);
                var loot=switch(floor){
                    case 1->rules.rollMaterials(id,lvl,player,rng);
                    case 2->((Sylvaris)upper).materials(id,lvl,player,k,rng);
                    case 3->((Khazrund)upper).materials(id,lvl,player,k,rng);
                    default->((Frontier)upper).materials(m,lvl,player,k,rng);
                };
                stones[i]=loot.getOrDefault(stone,0);
                gold[i]=Math.toIntExact(Math.round(rng.nextLong(m.goldMin(),(long)m.goldMax()+1)*k));
            }
            if(species.size()!=5||Arrays.stream(stones).sum()==0||Arrays.stream(gold).sum()==0)
                throw new IllegalStateException("No route "+zone.name());
        }
        void camps(int player,Random rng){
            var lairs=upper==null?rules.lairs():upper.lairs();
            if(lairs.size()!=4)throw new AssertionError();
            for(int i=0;i<SAMPLES;i++){
                var camp=lairs.get(i%4);
                String id=camp.mob();
                var m=floor==1?rules.registry().get(id):book.require(upper.worldName(),id).mob();
                int lvl=floor==1?rules.levelAt(m,camp.center(),rng):upper.level(m,camp.center(),rng);
                double k=rules.multiplier(player-lvl);
                var loot=switch(floor){
                    case 1->rules.rollMaterials(id,lvl,player,rng);
                    case 2->((Sylvaris)upper).miniMaterials(id,lvl,player,k,rng);
                    case 3->((Khazrund)upper).materials(id,lvl,player,k,rng);
                    default->((Frontier)upper).materials(m,lvl,player,k,rng);
                };
                bonusStones[i]=loot.getOrDefault(stone,0);
                bonusGold[i]=Math.toIntExact(Math.round(rng.nextLong(m.goldMin(),(long)m.goldMax()+1)*k));
            }
        }
        void report(PrintWriter out,int player,int n,EnhancementConfig.TierUpgradeRule rule,
                int grant,int cash,long seed,int interval){
            Random rolls=new Random(seed+11), draws=new Random(seed+13);
            int[] kills=new int[TRIALS];
            int goldLast=0,stoneLast=0,both=0,free=0;
            for(int i=0;i<TRIALS;i++){
                int misses=0;
                while(misses<rule.pityThreshold() && rolls.nextDouble()>=rule.successRate())misses++;
                long remaining=rule.stoneCost()*(misses+1)-grant;
                long needed=rule.goldCost()*(misses+1)-cash;
                if(remaining<=0 && needed<=0){free++;continue;}
                while(remaining>0 || needed>0){
                    int j=draws.nextInt(SAMPLES);
                    if(++kills[i]>1000000)throw new IllegalStateException("non convergence");
                    boolean boss=interval>0 && kills[i]%interval==0;
                    int qty=boss?bonusStones[j]:stones[j],money=boss?bonusGold[j]:gold[j];
                    if(remaining<=qty && needed<=money){
                        if(remaining>0 && needed>0)both++;
                        else if(remaining>0)stoneLast++;
                        else goldLast++;
                    }
                    remaining-=qty;
                    needed-=money;
                }
            }
            if(goldLast+stoneLast+both+free!=TRIALS)throw new AssertionError();
            Arrays.sort(kills);
            out.printf(Locale.ROOT,"%d\t%d\t%s\t%d\t%s\t%d\t%d\t%d\t%d\t%d\t%.4f\t%.4f\t%d\t%d\t%.2f\t%d\t%d\t%d\t%d\t%.6f\t%d\t%d\t%.4f%n",
                floor,n,zone.name(),player,stone,rule.stoneCost(),rule.goldCost(),rule.pityThreshold(),grant,cash,
                Arrays.stream(stones).average().orElseThrow()*100,Arrays.stream(gold).average().orElseThrow()*100,
                kills[TRIALS/2-1],kills[TRIALS*9/10-1],Arrays.stream(kills).average().orElseThrow(),
                goldLast,stoneLast,both,free,rule.successRate(),zone.elitePct(),interval,Arrays.stream(bonusStones).average().orElseThrow());
        }
    }
    public static void main(String[] args)throws Exception{
        var cfg=Path.of("src/main/resources/config");
        var upgrades=CraftingConfigLoader.loadEnhancement(cfg.resolve("enhancement.yml"));
        var items=ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
        var starter=CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml")).findByTemplateId("wpn_vanguard_greatsword").orElseThrow();
        var atlas=HuntingAtlas.load();
        var rules=Valthera.load();
        var book=TowerBestiary.load();
        try(var out=new PrintWriter(args[0],java.nio.charset.StandardCharsets.UTF_8)){
            out.println("floor\tzone\tname\tlevel\tstone\tstoneCost\tgoldCost\tpity\tgrant\tcash\tstone100\tgold100\tp50\tp90\tmean\tgoldLast\tstoneLast\tboth\tfree\tchance\telite\tinterval\tstoneMini");
            for(int f=1;f<=7;f++){
                UpperHunts upper=switch(f){case 1->null;case 2->new Sylvaris();case 3->new Khazrund(book);default->new Frontier(book,f);};
                var chain=switch(f){case 1->rules.quests();case 2->((Sylvaris)upper).quests();case 3->((Khazrund)upper).quests();default->((Frontier)upper).quests();};
                var floor=atlas.get(f);
                var rule=upgrades.findUpgradeRule(ForgeSources.dropTier(f)).orElseThrow();
                String stone=items.findStone(rule.stoneTier()).orElseThrow().id();
                for(int tier=1;tier<=7;tier++){
                    boolean qualifies=chain.evaluate(new ValtheraQuests.Facts(2,chain.giver(3),Map.of(),Map.of(),tier,false)).isPresent();
                    if(qualifies!=(tier>=Math.min(7,f+1)))throw new IllegalStateException("milestone mismatch: "+f);
                }
                int grant=0,cash=0;
                if(f<7){
                    for(int step=1;step<=2;step++){
                        grant+=chain.reward(step).stones().getOrDefault(stone,0);
                        cash+=chain.reward(step).gold();
                    }
                    if(f==1)cash-=Math.toIntExact(starter.goldCost());
                }
                int n=0;
                for(var z:floor.zones()){
                    var district=new Zone(f,z,rules,upper,book,stone);
                    n++;
                    for(int player:new int[]{floor.minLevel(),floor.maxLevel()}){
                        long seed=SEED+100000L*f+1000L*n+player;
                        district.sample(player,new Random(seed));
                        district.camps(player,new Random(seed+8));
                        for(int interval:new int[]{0,26})district.report(out,player,n,rule,grant,cash,seed,interval);
                    }
                }
                out.flush();
            }
            if(out.checkError())throw new IOException("survey write");
        }
    }
}
