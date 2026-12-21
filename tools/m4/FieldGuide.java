package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.*;
import com.google.gson.Gson;
import java.nio.file.*;
import java.util.*;
import java.util.random.RandomGenerator;

/** Offline query of drop boundaries on the packaged classes. No running server or inventory. */
public final class FieldGuide {
    record Draw(double quantile,boolean high) implements RandomGenerator {
        public long nextLong(){throw new AssertionError("Unexpected draw");}
        public double nextDouble(){return quantile;}
        public double nextDouble(double bound){return quantile*bound;}
        public int nextInt(int origin,int bound){
            if(bound<=origin)throw new AssertionError();
            return high?bound-1:origin;
        }
    }
    record Pick(int ticket,int slot) implements RandomGenerator{
        public long nextLong(){throw new AssertionError();}
        public int nextInt(int n){
            return switch(n){case 10000->ticket;case 4->slot;default->throw new AssertionError(n);};
        }
    }
    record Patch(int index,String name,int min,int max,int low,int high,int weight,HuntingAtlas.Site gate){}
    static Map<String,List<Patch>> patches(Path path)throws Exception{
        var result=new TreeMap<String,List<Patch>>();
        var rules=Valthera.load(path.resolve("valthera-layout.yml"));
        var forest=new Sylvaris(path);
        for(int f=1;f<=7;f++){
            UpperHunts region=switch(f){case 1->null;case 2->forest;case 3->new Khazrund(forest.book,path);default->new Frontier(forest.book,f,path);};
            var atlas=f==1?rules.atlas():region.atlas();
            if(!atlas.terrainV4())throw new AssertionError(f);
            for(int i=0;i<6;i++){
                var zone=atlas.zones().get(i);
                var site=atlas.waypoint(i).orElseThrow();
                var point=new Valthera.Point(site.x()+.5,site.z()+.5);
                if(atlas.zone(point.x(),point.z())!=zone)throw new AssertionError(zone.name());
                var weights=new TreeMap<String,Integer>();
                for(int ticket=0;ticket<10000;ticket++)for(int slot=0;slot<4;slot++)
                    weights.merge(zone.roll(new Pick(ticket,slot)),1,Integer::sum);
                if(weights.size()!=5)throw new AssertionError(zone.name());
                for(var e:weights.entrySet()){
                    var id=e.getKey();
                    var m=forest.book.require(TowerPortal.FLOORS.get(f-1),id).mob();
                    if(f==1&&!rules.registry().get(id).equals(m))throw new AssertionError(id);
                    var low=new Draw(0,false);var high=new Draw(0,true);
                    int min=f==1?rules.levelAt(m,point,low):region.level(m,point,low);
                    int max=f==1?rules.levelAt(m,point,high):region.level(m,point,high);
                    if(min!=Math.max(atlas.low(i),m.minLevel())||max!=Math.min(atlas.high(i),m.maxLevel())||min>max)
                        throw new AssertionError(id);
                    result.computeIfAbsent(id,k->new ArrayList<>()).add(new Patch(i+1,zone.name(),min,max,
                        atlas.low(i),atlas.high(i),e.getValue(),atlas.gate(i)));
                }
            }
        }
        return result;
    }
    public static void main(String[] args)throws Exception{
        var sites=args.length==2?patches(Path.of(args[1])):Map.<String,List<Patch>>of();
        var rules=Valthera.load();
        var forest=new Sylvaris();
        var mine=new Khazrund(forest.book);
        var result=new TreeMap<String,Object>();
        for(int floor=1;floor<=7;floor++){
            var upper=floor>3?new Frontier(forest.book,floor):null;
            String world=TowerPortal.FLOORS.get(floor-1);
            var atlas=HuntingAtlas.load().get(floor);
            if(args.length==2){
                var path=Path.of(args[1]);
                atlas=floor==1?Valthera.load(path.resolve("valthera-layout.yml")).atlas():HuntingAtlas.upper(floor,path);
            }
            var ids=new TreeSet<String>(atlas.lairs().keySet());
            ids.add(atlas.guardian());
            for(var z:atlas.zones()){ids.addAll(z.normal());ids.add(z.elite());}
            for(var id:ids){
                var entry=forest.book.require(world,id);
                var mob=entry.mob();
                boolean boss=mob.tier()==Valthera.Tier.WORLD_GUARDIAN;
                var rewards=new TreeMap<Integer,Object>();
                var factors=new TreeMap<Integer,List<Integer>>();
                var strength=new TreeMap<Integer,List<Integer>>();
                for(int l=mob.minLevel();l<=mob.maxLevel();l++){
                var stats=atlas.huntStats(mob,l);
                strength.put(l,List.of(stats.hp(),stats.damage()));
                final int level=l;
                factors.put(level,new ArrayList<>());
                for(int player=1;player<=50;player++){
                    var factor=rules.multiplier(player-level);
                    int pct=(int)Math.round(100*factor);
                    if(Math.abs(factor-pct/100.0)>1e-9)throw new AssertionError();
                    factors.get(level).add(pct);
                    if(rewards.containsKey(pct))continue;
                    int p=player,n=floor;
                    java.util.function.Function<Draw,Map<String,Integer>> roll=r->switch(n){
                        case 1->rules.rollMaterials(id,level,p,r);
                        case 2->boss?forest.guardianMaterials(factor,r):forest.mini(id)?
                            forest.miniMaterials(id,level,p,factor,r):forest.materials(id,level,p,factor,r);
                        case 3->boss?mine.guardianMaterials(factor,r):mine.materials(id,level,p,factor,r);
                        default->upper.materials(mob,level,p,factor,r);
                    };
                    var low=roll.apply(new Draw(0,false));
                    var high=roll.apply(new Draw(0,true));
                    var items=new TreeMap<String,Object>();
                    if(!low.keySet().equals(high.keySet()) || (factor>0 && low.isEmpty()))throw new AssertionError(id);
                    for(var key:low.keySet()){
                        double a=0,b=1;
                        for(int j=0;j<38;j++){
                            double mid=(a+b)/2;
                            if(roll.apply(new Draw(mid,false)).containsKey(key))a=mid;else b=mid;
                        }
                        double chance=Math.round(a*10000)/100.0;
                        if(Math.abs(a*100-chance)>1e-7 || low.get(key)<1 || high.get(key)<low.get(key))
                            throw new AssertionError(key);
                        items.put(key,List.of(chance,low.get(key),high.get(key)));
                    }
                    String stone="stone_t"+Math.min(6,floor);
                    if(!items.containsKey(stone))throw new AssertionError(id);
                    double a=0,b=1;
                    for(int j=0;j<45;j++){
                        double mid=(a+b)/2;
                        var retry=AshenSurge.roll(Map.of(),floor,mob.tier(),factor,new Draw(mid,false));
                        if(retry.isEmpty())b=mid;
                        else if(retry.equals(Map.of(stone,1)))a=mid;
                        else throw new AssertionError(id);
                    }
                    if(!AshenSurge.roll(high,floor,mob.tier(),factor,new Draw(0,false)).equals(high))throw new AssertionError(id);
                    rewards.put(pct,Map.of("items",items,"retry",Math.round(a*10000)/100.0,"xp",Math.round(mob.xp()*factor),
                        "gold",List.of(Math.round(mob.goldMin()*factor),Math.round(mob.goldMax()*factor))));
                }
                }
                UpperHunts region=floor==2?forest:floor==3?mine:upper;
                var timing=new TreeMap<String,ValtheraBehaviour.Move>();
                if(boss && floor>1){
                    var clock=new ForestWarden(region);
                    for(double hp:new double[]{1,.55,.18}){
                        clock.advance(hp,false);
                        for(int i=0;i<4;i++){
                            var move=Objects.requireNonNull(clock.start(1));
                            timing.put(move.clip(),move);
                            for(int t=1;t<=move.duration();t++)clock.advance(hp,false);
                        }
                    }
                    if(timing.size()!=8)throw new AssertionError(id);
                }else{
                    var profile=boss?FallenGuardian.profile():floor==1?rules.behaviour(id):region.style(id);
                    for(var move:profile.moves())if(timing.put(move.clip(),move)!=null)throw new AssertionError(id);
                }
                if(result.put(id,Map.of("mob",mob,"world",world,"floor",floor,"element",entry.element(),"timing",timing,
                    "patches",sites.getOrDefault(id,List.of()),"strength",strength,
                    "factors",factors,"rewards",rewards))!=null)throw new AssertionError(id);
            }
        }
        if(result.size()!=161)throw new AssertionError();
        Files.writeString(Path.of(args[0]),new Gson().toJson(result));
    }
}
