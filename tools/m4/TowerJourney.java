package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.gui.ForgeSources;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.character.XpProgression;
import java.nio.file.*;
import java.io.*;
import java.util.*;

/** Solo economy simulation. No accounts, Paper, SQL, game writes or transaction claims. */
public final class TowerJourney {
    final Valthera rules;
    final Sylvaris forest;
    final EnhancementConfig upgrades;
    final CraftingRecipe starter;
    final String[] stones=new String[7];
    final Floor[] floors=new Floor[8];
    record Floor(UpperHunts u,HuntingAtlas.Floor atlas,ValtheraQuests q,List<Valthera.Lair> camps){}
    TowerJourney(Path path)throws Exception{
        this(path,"wpn_vanguard_greatsword");
    }
    TowerJourney(Path path,String weapon)throws Exception{
        var cfg=Path.of("src/main/resources/config");
        upgrades=CraftingConfigLoader.loadEnhancement(cfg.resolve("enhancement.yml"));
        var items=ItemConfigLoader.loadFromPaths(cfg.resolve("items.yml"),cfg.resolve("runes.yml"));
        starter=CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml")).findByTemplateId(weapon).orElseThrow();
        rules=Valthera.load(path.resolve("valthera-layout.yml"));
        forest=new Sylvaris(path);
        for(int f=1;f<=7;f++){
            UpperHunts u=switch(f){case 1->null;case 2->forest;case 3->new Khazrund(forest.book,path);default->new Frontier(forest.book,f,path);};
            var q=switch(f){case 1->rules.quests();case 2->forest.quests();case 3->((Khazrund)u).quests();default->((Frontier)u).quests();};
            floors[f]=new Floor(u,f==1?rules.atlas():u.atlas(),q,f==1?rules.lairs():u.lairs());
            if(!floors[f].atlas.terrainV4()||q.floor()!=f)throw new AssertionError();
            if(f<7)stones[f]=items.findStone(ForgeSources.dropTier(f)).orElseThrow().id();
        }
    }

    class Run {
        final Map<String,Long> bag=new HashMap<>();
        final Map<String,Integer> kills=new HashMap<>();
        final int sample,budget,mode;
        int level=1,tier,goal,done,count,extra,fusions,attempts;
        long gold,xp;
        Random rng,roll;
        Floor floor;
        Run(int sample,int budget,int mode){this.sample=sample;this.budget=budget;this.mode=mode;}
        long have(String key){return bag.getOrDefault(key,0L);}
        void gain(Map<String,Integer> loot){loot.forEach((id,n)->bag.merge(id,n.longValue(),Long::sum));}
        void spend(String key,long n){
            if(n>have(key))throw new AssertionError(key);
            bag.put(key,have(key)-n);
        }
        void forge(int f){
            if(tier==0){
                if(gold<starter.goldCost()||have(starter.materialAId())<starter.materialAAmount()||
                        have(starter.materialBId())<starter.materialBAmount())return;
                gold-=starter.goldCost();
                spend(starter.materialAId(),starter.materialAAmount());
                spend(starter.materialBId(),starter.materialBAmount());
                tier=1;
            }
            if(f==7||tier>f)return;
            var rule=upgrades.findUpgradeRule(ForgeSources.dropTier(f)).orElseThrow();
            var fusion=upgrades.getStoneFusion();
            if(rule.stoneTier().getValue()!=f||tier!=f)throw new AssertionError();
            while(gold>=rule.goldCost()){
                if(mode>=1 && f>1 && have(stones[f])<rule.stoneCost()){
                    long n=rule.stoneCost()-have(stones[f]);
                    if(have(stones[f-1])>=n*fusion.ratio() && gold>=rule.goldCost()+n*fusion.goldCost()){
                        spend(stones[f-1],n*fusion.ratio());
                        gold-=n*fusion.goldCost();
                        bag.merge(stones[f],n,Long::sum);
                        fusions+=Math.toIntExact(n);
                    }
                }
                if(have(stones[f])<rule.stoneCost())return;
                gold-=rule.goldCost();
                spend(stones[f],rule.stoneCost());
                attempts++;
                if(attempts>rule.pityThreshold()||roll.nextDouble()<rule.successRate()){tier++;return;}
            }
        }
        void observeHunt(Valthera.Mob mob,int lvl){}
        void encounter(String id,Valthera.Point point,boolean mini,boolean guardian){
            if(++count>100000)throw new AssertionError("stalled "+floor.q.floor()+" step "+(done+1)+" "+bag);
            var u=floor.u;
            int f=floor.q.floor();
            var m=f==1?rules.registry().get(id):forest.book.require(u.worldName(),id).mob();
            int lvl=guardian?goal:f==1?rules.levelAt(m,point,rng):u.level(m,point,rng);
            if(!guardian&&!mini)observeHunt(m,lvl);
            double k=rules.multiplier(level-lvl);
            gain(switch(f){
                case 1->rules.rollMaterials(id,lvl,level,rng);
                case 2->guardian?forest.guardianMaterials(k,rng):mini?forest.miniMaterials(id,lvl,level,k,rng):forest.materials(id,lvl,level,k,rng);
                case 3->guardian?((Khazrund)u).guardianMaterials(k,rng):((Khazrund)u).materials(id,lvl,level,k,rng);
                default->((Frontier)u).materials(m,lvl,level,k,rng);
            });
            gold+=Math.round(rng.nextLong(m.goldMin(),(long)m.goldMax()+1)*k);
            kills.merge(id,1,Integer::sum);
            if(level<XpProgression.LEVEL_CAP){
                long base=Math.round(m.xp()*k);
                xp+=budget==0||level>=goal||guardian||mini?base:Math.max(base,Math.ceilDiv(XpProgression.requiredXp(level),budget));
                while(level<XpProgression.LEVEL_CAP&&xp>=XpProgression.requiredXp(level))xp-=XpProgression.requiredXp(level++);
                if(level==XpProgression.LEVEL_CAP)xp=0;
            }
        }
        void camp(boolean required){
            var sites=floor.camps.stream().filter(c->!required||floor.q.objectives().get(2).species().contains(c.mob())).toList();
            var site=sites.get(rng.nextInt(sites.size()));
            encounter(site.mob(),site.center(),true,false);
            if(!required)extra++;
        }
        boolean missing(int i){
            var obj=floor.q.objectives().get(i);
            return obj.species().stream().mapToInt(id->kills.getOrDefault(id,0)).sum()<obj.required();
        }
        void roam(){
            var atlas=floor.atlas;
            int which=done==1&&missing(0)?0:done==3&&missing(1)?1:-1;
            int best=Integer.MAX_VALUE,size=0,chosen=-1;
            for(int j=0;j<6;j++){
                var z=atlas.zones().get(j);
                if(which>=0){
                    var ids=floor.q.objectives().get(which).species();
                    if(which==0?Collections.disjoint(ids,z.normal()):!ids.contains(z.elite()))continue;
                }
                int distance=Math.max(0,Math.max(level-atlas.high(j),atlas.low(j)-level));
                if(distance<best){best=distance;size=0;}
                if(distance==best&&rng.nextInt(++size)==0)chosen=j;
            }
            if(chosen<0)throw new AssertionError("target missing "+floor.q.floor()+" "+which);
            var site=atlas.waypoint(chosen).orElseThrow();
            encounter(atlas.zones().get(chosen).roll(rng),new Valthera.Point(site.x()+.5,site.z()+.5),false,false);
        }
        void prepareGuardian(int f){}
        void travel(PrintWriter out,int f){
            floor=floors[f];
            var q=floor.q;
            int start=level,atLevel=level>=q.requiredLevel()?0:-1,atForge=-1,atKey=-1,wait=0;
            long opening=gold;
            goal=q.requiredLevel();
            count=extra=fusions=attempts=done=0;
            long seed=903718L+100000L*f+sample;
            rng=new Random(seed);roll=new Random(seed+7000000);
            boolean key=false;
            int supplement=0;
            while(done<5){
                if(atLevel<0&&level>=goal)atLevel=count;
                if(done==2)forge(f);
                var result=q.evaluate(new ValtheraQuests.Facts(done,q.giver(done+1),kills,bag,tier,key&&done==4));
                if(result.isPresent()){
                    var reward=result.get();
                    gold+=reward.gold();gain(reward.stones());
                    done++;kills.clear();
                    if(done==3)atForge=count;
                    if(done==4){key=reward.proofs().contains(q.key());atKey=count;}
                    if(done==5&&!q.unlocksNext(level,done,reward.proofs()))throw new AssertionError();
                }else if(done==4&&level>=goal&&key){
                    int before=count;
                    prepareGuardian(f);
                    supplement=count-before;
                    encounter(q.guardian(),null,false,true);
                }
                else if(done==3&&!missing(1)&&missing(2))camp(true);
                else if(done==2&&(mode==2||mode==3&&level>=floor.atlas.low(4))&&++wait%41==0)camp(false);
                else roam();
            }
            if(tier!=Math.min(7,f+1)||gold<0||atLevel<0||atForge<0||atKey<atForge||count!=Math.max(atKey,atLevel)+1+supplement)
                throw new AssertionError();
            out.println(String.join("\t",List.of(sample,budget,mode,f,start,level,goal,opening,gold,atLevel,atForge,atKey,count,attempts,fusions,extra,tier)
                .stream().map(Object::toString).toList()));
        }
    }
    public static void main(String[] args)throws Exception{
        var tower=new TowerJourney(Path.of(args[1]));
        try(var out=new PrintWriter(args[0],java.nio.charset.StandardCharsets.UTF_8)){
            out.println("sample\tbudget\tmode\tfloor\tstart\tend\tgoal\topening\tgold\tlevelAt\tforgeAt\tkeyAt\tkills\tattempts\tfused\textraMini\ttier");
            for(int budget:new int[]{0,80})for(int mode=0;mode<4;mode++)for(int i=0;i<200;i++){
                var run=tower.new Run(i,budget,mode);
                for(int f=1;f<=7;f++)run.travel(out,f);
            }
            if(out.checkError())throw new IOException("journey");
        }
    }
}
