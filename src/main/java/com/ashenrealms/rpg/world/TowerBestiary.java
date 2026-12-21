package com.ashenrealms.rpg.world;

import com.ashenrealms.rpg.world.valthera.Valthera;
import com.ashenrealms.rpg.world.valthera.Valthera.Mob;
import com.ashenrealms.rpg.world.valthera.Valthera.Tier;
import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Display hosts and map planning. No progression, spawn activation or loot grants. */
public final class TowerBestiary {
    private record Source(int floor,Tier tier,String name,int minLevel,int maxLevel,int hp,int defense,
                          int resistance,int poise,int damage,double speed,int xp,int goldMin,int goldMax,
                          int width,int height,String element){}
    public record Species(String world,Mob mob,Valthera.Clearance clearance,String element){}
    private final Map<String,Species> catalog;
    private TowerBestiary(Map<String,Species> data){catalog=Map.copyOf(data);}
    public Species require(String world,String id){
        if(!MobModels.permits(world,id,id))throw new IllegalArgumentException("Model outside native world: "+id);
        return Objects.requireNonNull(catalog.get(id));
    }
    public static TowerBestiary load()throws IOException{
        var atlas=HuntingAtlas.load();
        var first=Valthera.load();
        Map<String,Source> rows;
        try(var in=TowerBestiary.class.getResourceAsStream("/config/tower_mobs.json")){
            if(in==null)throw new IOException("Missing tower_mobs.json");
            rows=new Gson().fromJson(new InputStreamReader(in,StandardCharsets.UTF_8),new TypeToken<Map<String,Source>>(){});
        }
        if(rows==null || rows.size()!=161)throw new IOException("Missing tower roster");
        Map<String,Species> data=new HashMap<>();
        for(var pair:rows.entrySet()){
            var r=pair.getValue();
            var id=pair.getKey();
            var f=atlas.get(r.floor);
            if(f==null || r.width<1 || r.width%2==0 || r.height<1 || r.hp<=0 || r.speed<=0 ||
                    r.minLevel>r.maxLevel || r.minLevel<f.minLevel() || r.maxLevel>f.maxLevel()
                    || r.goldMin<0 || r.goldMin>r.goldMax || r.name.isBlank() || r.element.isBlank())
                throw new IOException("Bad mob stats "+id);
            String world=TowerPortal.FLOORS.get(r.floor-1);
            boolean member=switch(r.tier){
                case WORLD_GUARDIAN -> f.guardian().equals(id);
                case MINI_BOSS -> f.lairs().containsKey(id);
                case ELITE -> f.zones().stream().anyMatch(z->z.elite().equals(id));
                case NORMAL -> f.zones().stream().anyMatch(z->z.normal().contains(id));
            };
            if(!member || !MobModels.permits(world,id,id))throw new IOException("Roster mismatch "+id);
            Mob mob=r.floor==1?first.registry().get(id):new Mob(id,r.tier,r.minLevel,r.maxLevel,r.hp,r.xp,
                    r.goldMin,r.goldMax,r.name,r.defense,r.resistance,r.poise,r.damage,r.speed);
            if(mob==null || mob.tier()!=r.tier)throw new IOException("Tier mismatch "+id);
            data.put(id,new Species(world,mob,new Valthera.Clearance(r.width/2,Math.max(2,r.height)),r.element));
        }
        return new TowerBestiary(data);
    }
}
