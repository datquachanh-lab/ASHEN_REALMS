package com.ashenrealms.rpg.world.valthera;
import com.ashenrealms.rpg.gui.ForgeSources;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;
import com.ashenrealms.rpg.crafting.*;

public final class ReforgeMix{
    public static void main(String[] args)throws Exception{
        Path dir=Path.of(args[0]);
        for(int f=1;f<=7;f++){
            String w=TowerPortal.FLOORS.get(f-1);
            Files.writeString(dir.resolve(f==1?"valthera-layout.yml":w+"-hunts.yml"),"world: "+w+"\nterrain: v4\n");
        }
        var loader=ReforgeMix.class.getClassLoader();
        var items=ItemConfigLoader.loadFromStreams(loader.getResourceAsStream("config/items.yml"),loader.getResourceAsStream("config/runes.yml"));
        var rules=Valthera.load(dir.resolve("valthera-layout.yml"));
        var book=TowerBestiary.load();
        var cfg=Path.of("src/main/resources/config");
        var upgrades=CraftingConfigLoader.loadEnhancement(cfg.resolve("enhancement.yml"));
        var recipe=CraftingConfigLoader.loadRecipes(cfg.resolve("recipes.yml")).findByTemplateId("wpn_vanguard_greatsword").orElseThrow();
        UpperHunts[] worlds={null,null,new Sylvaris(dir),new Khazrund(book,dir),new Frontier(book,4,dir),new Frontier(book,5,dir),new Frontier(book,6,dir),new Frontier(book,7,dir)};
        var fusion=upgrades.getStoneFusion();
        for(int mode=0;mode<4;mode++)for(int trial=0;trial<400;trial++){
            long gold=0;
            var bag=new HashMap<String,Integer>();
            var roll=new Random(4100000L+trial);
            int total=0;
            for(int tier=1;tier<=6;tier++){
                int f=tier==6?7:tier;
                var u=worlds[f];
                var a=u==null?rules.atlas():u.atlas();
                var w=TowerPortal.FLOORS.get(f-1);
                var site=a.waypoint(5).orElseThrow();
                var point=new Valthera.Point(site.x()+.5,site.z()+.5);
                var zone=a.zones().get(5);
                int level=50,count=0,attempts=0,craft=tier==1?-1:0;
                var fieldRng=new Random(400000L+trial*10+tier);
                var rule=upgrades.findUpgradeRule(ForgeSources.dropTier(f)).orElseThrow();
                if(rule.stoneTier().getValue()!=tier)throw new AssertionError();
                String stone=items.findStone(rule.stoneTier()).orElseThrow().id();
                var camps=u==null?rules.lairs():u.lairs();
                var bossRng=new Random(777000L+trial*10+tier);
                String previous="stone_t"+(tier-1);
                long fused=0;
                int roaming=0,bosses=0,elite=0,eliteStones=0,bossStones=0;
                while(true){
                    long need=rule.stoneCost()-bag.getOrDefault(stone,0);
                    if((mode&1)!=0 && tier>1 && need>0 && bag.getOrDefault(previous,0)>=need*fusion.ratio()
                            && gold>=need*fusion.goldCost()+rule.goldCost()){
                        bag.merge(previous,-Math.toIntExact(need*fusion.ratio()),Integer::sum);
                        bag.merge(stone,Math.toIntExact(need),Integer::sum);
                        gold-=need*fusion.goldCost();
                        fused+=need;
                    }
                    if(craft<0 && gold>=recipe.goldCost() && bag.getOrDefault(recipe.materialAId(),0)>=recipe.materialAAmount()
                            && bag.getOrDefault(recipe.materialBId(),0)>=recipe.materialBAmount()){
                        gold-=recipe.goldCost();
                        bag.merge(recipe.materialAId(),-Math.toIntExact(recipe.materialAAmount()),Integer::sum);
                        bag.merge(recipe.materialBId(),-Math.toIntExact(recipe.materialBAmount()),Integer::sum);
                        craft=count;
                    }
                    if(craft>=0 && gold>=rule.goldCost() && bag.getOrDefault(stone,0)>=rule.stoneCost()){
                        gold-=rule.goldCost();
                        bag.merge(stone,-Math.toIntExact(rule.stoneCost()),Integer::sum);
                        attempts++;
                        if(attempts>rule.pityThreshold()||roll.nextDouble()<rule.successRate())break;
                        continue;
                    }
                    if(++count>200000)throw new AssertionError("stalled "+tier);
                    boolean mini=(mode&2)!=0 && roaming>0 && roaming/40>bosses;
                    var rng=mini?bossRng:fieldRng;
                    var siteBoss=mini?camps.get(rng.nextInt(camps.size())):null;
                    if(mini)bosses++;else roaming++;
                    String id=mini?siteBoss.mob():zone.roll(rng);
                    var origin=mini?siteBoss.center():point;
                        var m=f==1?rules.registry().get(id):book.require(w,id).mob();
                        int lvl=f==1?rules.levelAt(m,origin,rng):u.level(m,origin,rng);
                        if(!mini && (lvl<a.low(5)||lvl>a.high(5)))throw new AssertionError(id+" "+lvl);
                        double k=rules.multiplier(level-lvl);
                        var loot=switch(u){
                            case null->rules.rollMaterials(id,lvl,level,rng);
                            case Sylvaris forest->mini?forest.miniMaterials(id,lvl,level,k,rng):forest.materials(id,lvl,level,k,rng);
                            case Khazrund mines->mines.materials(id,lvl,level,k,rng);
                            case Frontier frontier->frontier.materials(m,lvl,level,k,rng);
                        };
                    if(mini)bossStones+=loot.getOrDefault(stone,0);
                    else if(m.tier()==Valthera.Tier.ELITE){elite++;eliteStones+=loot.getOrDefault(stone,0);}
                    loot.forEach((key,num)->bag.merge(key,num,Integer::sum));
                    gold+=Math.round(rng.nextLong(m.goldMin(),(long)m.goldMax()+1)*k);
                }
                total+=count;
                if(gold<0||Collections.min(bag.values())<0)throw new AssertionError();
                System.out.printf("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d%n",trial,tier,count,total,craft,attempts,rule.stoneCost()*attempts,bag.get(stone),gold,mode,bosses,bossStones,elite,eliteStones,fused);
            }
        }
    }
}
