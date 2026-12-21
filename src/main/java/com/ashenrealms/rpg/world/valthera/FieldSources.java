package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.TowerPortal;
import java.util.*;
import java.util.function.Function;
import static com.ashenrealms.rpg.world.valthera.Valthera.*;

/** Read-only field hints. Quest materials and optional upgrade stones stay separate. */
public final class FieldSources {
    record Pair(String first,String second){
        int primary(boolean elite){return elite?80:40;}
        int secondary(boolean elite){return elite?50:15;}
        int chance(boolean elite,String key){
            return first.equals(key)?primary(elite):second.equals(key)?secondary(elite):0;
        }
    }
    static final Pair FOREST=new Pair("mat_floor_03","mat_floor_04");
    static final Pair MINES=new Pair("mat_floor_05","mat_floor_06");
    public record Source(int index,Mob mob,int low,int high,double base){}
    public record Pick(Source source,double min,double max){}
    private static int gap(Source s,int level){return Math.max(0,Math.max(s.low-level,level-s.high));}
    private final Map<String,List<Source>> fields=new HashMap<>();
    private final List<Source> stones;
    static int stoneChance(boolean elite){return elite?25:5;}
    private final Valthera rules;
    private final UpperHunts upper;
    private final HuntingAtlas.Floor atlas;

    public FieldSources(Valthera rules,UpperHunts upper,Function<String,Mob> lookup){
        this.rules=rules;
        this.upper=upper;
        atlas=upper==null?rules.atlas():upper.atlas();
        var quests=upper==null?rules.quests():upper.quests();
        if(!atlas.terrainV4()||!TowerPortal.FLOORS.get(quests.floor()-1).equals(upper==null?TowerPortal.FLOORS.getFirst():upper.worldName()))
            throw new IllegalArgumentException("Wrong quest atlas");
        String stone="stone_t"+(quests.forgeTier()-1);
        for(String material:quests.materials().keySet())fields.put(material,index(material,upper,lookup));
        stones=index(stone,upper,lookup);
    }
    private List<Source> index(String material,UpperHunts upper,Function<String,Mob> lookup){
        var sources=new ArrayList<Source>();
        for(int i=0;i<atlas.zones().size();i++){
            var zone=atlas.zones().get(i);
            var ids=new ArrayList<>(zone.normal());
            if(zone.elitePct()>0)ids.add(zone.elite());
            for(String id:ids){
                var mob=lookup.apply(id);
                boolean elite=mob.tier()==Tier.ELITE;
                double base=switch(upper){
                    case null -> rules.fieldChance(id,material);
                    case Sylvaris forest -> material.equals("stone_t2")?stoneChance(elite):FOREST.chance(elite,material);
                    case Khazrund mines -> material.equals("stone_t3")?stoneChance(elite):MINES.chance(elite,material);
                    case Frontier frontier -> frontier.fieldChance(mob.tier(),material);
                };
                int low=Math.max(atlas.low(i),mob.minLevel()),high=Math.min(atlas.high(i),mob.maxLevel());
                if(base>0&&low<=high)sources.add(new Source(i,mob,low,high,base));
            }
        }
        return List.copyOf(sources);
    }
    /** Per eligible solo kill, before events. Only quote a known, fixed-level lair. */
    public OptionalDouble miniStonePercent(String id,int playerLevel){
        if(id==null||playerLevel<1||playerLevel>com.ashenrealms.rpg.character.XpProgression.LEVEL_CAP
                ||!atlas.lairs().containsKey(id))return OptionalDouble.empty();
        var mob=upper==null?rules.registry().get(id):upper.book().require(upper.worldName(),id).mob();
        if(mob==null||mob.tier()!=Tier.MINI_BOSS||mob.minLevel()!=mob.maxLevel())return OptionalDouble.empty();
        double base=switch(upper){
            case null -> rules.fieldChance(id,"stone_t1");
            // Both mini tables compare nextDouble() directly to the level multiplier.
            case Sylvaris forest -> 100;
            case Khazrund mines -> 100;
            case Frontier frontier -> frontier.fieldChance(mob.tier(),"stone_t"+(frontier.quests().forgeTier()-1));
        };
        if(base<=0)return OptionalDouble.empty();
        return OptionalDouble.of(Math.min(100,base*rules.multiplier(playerLevel-mob.minLevel())));
    }
    public Pick upgradeStone(int level,double x,double z){
        var preferred=bestSource(stones,level,x,z,-1);
        if(preferred==null)return null;
        var ref=preferred.source();
        double best=stonePercent(ref.index(),level);
        for(int i=0;i<atlas.zones().size();i++){
            double pct=stonePercent(i,level);
            if(pct<=best+1e-9)continue;
            var alternate=bestSource(stones,level,x,z,i);
            if(alternate==null || gap(alternate.source(),level)!=gap(ref,level)
                    || alternate.source().mob().tier()!=ref.mob().tier()
                    || alternate.source().low()>Math.max(level,ref.low()))continue;
            best=pct;
            preferred=alternate;
        }
        return preferred;
    }
    /** Probability of at least one stone per random solo encounter, before any event bonus. */
    public double stonePercent(int field,int level){
        if(field<0 || field>=atlas.zones().size() || level<1
                || level>com.ashenrealms.rpg.character.XpProgression.LEVEL_CAP)return 0;
        var zone=atlas.zones().get(field);
        double percent=0;
        for(var source:stones){
            if(source.index()!=field)continue;
            double weight=source.mob().id().equals(zone.elite())?zone.elitePct()/100d:
                    (100-zone.elitePct())/(100d*zone.normal().size());
            double total=0;
            for(int mob=source.low();mob<=source.high();mob++){
                total+=Math.min(100,source.base()*rules.multiplier(level-mob));
            }
            percent+=weight*total/(source.high()-source.low()+1);
        }
        return percent;
    }
    // Prefer an on-level normal species. Never direct a player to a zero-yield encounter.
    public Pick pick(String material,int level,double x,double z){
        return pick(material,level,x,z,-1);
    }

    /** Share a single nearby field only if neither level suitability nor rarity gets worse. */
    public Map<String,Pick> together(Collection<String> needed,int level,double x,double z){
        var separate=new LinkedHashMap<String,Pick>();
        for(String key:needed){
            var pick=pick(key,level,x,z);
            if(pick!=null)separate.put(key,pick);
        }
        if(separate.size()<2)return separate;
        Map<String,Pick> chosen=separate;
        double nearest=Double.POSITIVE_INFINITY;
        var here=atlas.zone(x,z);
        for(int i=0;i<atlas.zones().size();i++){
            var gate=atlas.gate(i);
            double distance=atlas.zones().get(i)==here?0:Math.hypot(gate.x()+.5-x,gate.z()+.5-z);
            if(distance>=nearest)continue;
            var candidates=new LinkedHashMap<String,Pick>();
            for(var entry:separate.entrySet()){
                var local=pick(entry.getKey(),level,x,z,i);
                var ref=entry.getValue().source;
                if(local==null||gap(local.source,level)!=gap(ref,level)||local.source.mob.tier()!=ref.mob.tier())break;
                candidates.put(entry.getKey(),local);
            }
            if(candidates.size()==separate.size()){
                chosen=candidates;
                nearest=distance;
            }
        }
        return chosen;
    }
    private Pick pick(String material,int level,double x,double z,int field){
        return bestSource(fields.getOrDefault(material,List.of()),level,x,z,field);
    }
    private Pick bestSource(List<Source> choices,int level,double x,double z,int field){
        if(level<1||level>com.ashenrealms.rpg.character.XpProgression.LEVEL_CAP||!Double.isFinite(x)||!Double.isFinite(z))return null;
        var here=atlas.zone(x,z);
        Pick best=null;
        int gap=Integer.MAX_VALUE,rank=Integer.MAX_VALUE;
        double near=Double.POSITIVE_INFINITY;
        for(var s:choices){
            if(field>=0&&field!=s.index)continue;
            double min=100,max=0;
            for(int n=s.low;n<=s.high;n++){
                double pct=Math.min(100,s.base*rules.multiplier(level-n));
                min=Math.min(min,pct);
                max=Math.max(max,pct);
            }
            if(max<=0)continue;
            int delta=gap(s,level);
            int rarity=s.mob.tier()==Tier.NORMAL?0:1;
            var gate=atlas.gate(s.index);
            double distance=atlas.zones().get(s.index)==here?0:Math.hypot(gate.x()+.5-x,gate.z()+.5-z);
            if(best==null||delta<gap||delta==gap&&(rarity<rank||rarity==rank&&
                    (min>best.min||min==best.min&&(max>best.max||max==best.max&&distance<near)))){
                best=new Pick(s,min,max);
                gap=delta;rank=rarity;near=distance;
            }
        }
        return best;
    }
}
