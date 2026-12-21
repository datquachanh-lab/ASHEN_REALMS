package com.ashenrealms.rpg.world.valthera;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import org.yaml.snakeyaml.LoaderOptions;
import org.yaml.snakeyaml.Yaml;
import org.yaml.snakeyaml.constructor.SafeConstructor;
import static com.ashenrealms.rpg.world.valthera.Valthera.get;

/** Optional builder-supplied coordinates. Only in-memory map positions may change. */
final class ValtheraLayout {
    private static final Set<String> KEYS=Set.of("city","guardian","npcs","lairs","hunts","first_hunt");
    private static List<Integer> coordinates(Object raw,int length){
        if(!(raw instanceof List<?> list) || list.size()!=length)
            throw new IllegalArgumentException("Expected "+length+" coordinates");
        List<Integer> nums=new ArrayList<>();
        for(Object o:list){
            if(!(o instanceof Integer n) || n< -1000 || n>999)throw new IllegalArgumentException("Coordinate outside map");
            nums.add(n);
        }
        if(length==3 && (nums.get(1)<-63 || nums.get(1)>310))throw new IllegalArgumentException("Unsupported height");
        return List.copyOf(nums);
    }
    private static void relocate(Map<String,Object> data,String key,List<Map<String,Object>> rows,String id){
        if(!data.containsKey(key))return;
        Map<String,Object> edits=get(data,key);
        var unbound=new HashSet<>(edits.keySet());
        for(var item:rows){
            String name=get(item,id);
            if(unbound.remove(name))item.put("pos",coordinates(edits.get(name),3));
        }
        if(!unbound.isEmpty())throw new IllegalArgumentException("Unknown "+key+": "+unbound);
    }
    static void apply(Path file,Map<String,Object> root,Map<String,Object> atlas) throws IOException {
        if(Files.notExists(file))return;
        if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS) || Files.size(file)>16384)
            throw new IOException("Invalid Valthera coordinate file");
        var options=new LoaderOptions();
        options.setAllowDuplicateKeys(false);
        options.setMaxAliasesForCollections(0);
        options.setNestingDepthLimit(6);
        options.setCodePointLimit(16384);
        Map<String,Object> data;
        try(var in=Files.newInputStream(file)){
            data=new Yaml(new SafeConstructor(options)).load(in);
        }
        if(Map.of("world","floor_01_valthera","terrain","v4").equals(data)){
            atlas.put("terrain_v4",1);
            return;
        }
        if(data==null || data.isEmpty() || !KEYS.containsAll(data.keySet()))
            throw new IllegalArgumentException("Unsupported Valthera layout");
        Map<String,Object> world=get(root,"world"),city=get(world,"safe_city"),arena=get(world,"guardian_sanctum");
        if(data.containsKey("city"))city.put("center",coordinates(data.get("city"),3));
        if(data.containsKey("guardian"))arena.put("center",coordinates(data.get("guardian"),3));
        atlas.put("center",city.get("center"));
        atlas.put("arena",arena.get("center"));
        relocate(data,"npcs",get(root,"npcs"),"id");
        List<Map<String,Object>> regions=get(world,"wild_regions");
        Map<String,Object> sites=get(atlas,"lairs");
        for(var region:regions)if(region.containsKey("mini_boss_lairs")){
            List<Map<String,Object>> lairs=get(region,"mini_boss_lairs");
            relocate(data,"lairs",lairs,"mob_id");
            for(var l:lairs)sites.put(get(l,"mob_id"),l.get("pos"));
        }
        if(data.containsKey("hunts")){
            List<?> areas=get(data,"hunts");
            if(areas.size()!=6)throw new IllegalArgumentException("Expected six hunt rectangles");
            atlas.put("hunt_boxes",areas.stream().map(v->coordinates(v,4)).toList());
        }
        if(data.containsKey("first_hunt"))root.put("first_hunt",coordinates(data.get("first_hunt"),2));
    }
}
