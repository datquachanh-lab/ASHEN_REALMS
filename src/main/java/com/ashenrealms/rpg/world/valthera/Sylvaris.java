package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.*;
import java.io.IOException;
import java.util.*;
import java.util.random.RandomGenerator;
import static com.ashenrealms.rpg.world.valthera.Valthera.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;

public final class Sylvaris implements UpperHunts {
    public String reinforcement(){return "sylvaris_amber_beetle";}
    public String worldName(){return WORLD;}
    public TowerBestiary book(){return book;}
    public static final String GUARDIAN="sylvaris_ancient_forest_warden";
    public HuntingAtlas.Site arena(){return atlas.arena();}
    public boolean inArena(Point point){return atlas.inArena(point.x(),point.z());}
    public Mob guardian(){return book.require(WORLD,GUARDIAN).mob();}
    public static final String WORLD=TowerPortal.FLOORS.get(1);
    public final TowerBestiary book;
    private final HuntingAtlas.Floor atlas;
    public HuntingAtlas.Floor atlas(){return atlas;}
    private final ValtheraQuests quests;
    private final List<Giver> givers;
    public ValtheraQuests quests(){return quests;}
    public List<Giver> givers(){return givers;}
    private final Map<String,ValtheraBehaviour> profiles=new HashMap<>();
    private final Map<String,ValtheraBehaviour> minis=new HashMap<>();
    private final List<Lair> lairs;
    public Sylvaris()throws IOException{
        this(null);
    }
    public Sylvaris(java.nio.file.Path layouts)throws IOException{
        book=TowerBestiary.load();
        atlas=HuntingAtlas.upper(2,layouts);
        if(!GUARDIAN.equals(atlas.guardian()) || guardian().tier()!=Tier.WORLD_GUARDIAN
                || guardian().minLevel()!=16 || guardian().maxLevel()!=16)throw new IOException("Sylvaris Guardian");
        lairs=atlas.territories().stream().map(t->new Lair(t.mob(),t.center().x(),t.center().y(),t.center().z())).toList();
        for(var l:lairs){
            var mob=book.require(WORLD,l.mob()).mob();
            if(mob.tier()!=Tier.MINI_BOSS || mob.minLevel()!=16 || mob.maxLevel()!=16)
                throw new IOException("Invalid Sylvaris mini");
            minis.put(l.mob(),SylvarisMinis.profile(mob));
        }
        for(var z:atlas.zones()){
            for(var id:z.normal())profiles.computeIfAbsent(id,this::build);
            profiles.computeIfAbsent(z.elite(),this::build);
        }
        if(profiles.size()!=18)throw new IOException("Sylvaris hunting roster");
        var species=new HashMap<String,Mob>();
        for(String id:profiles.keySet())species.put(id,book.require(WORLD,id).mob());
        for(String id:atlas.lairs().keySet())species.put(id,book.require(WORLD,id).mob());
        species.put(atlas.guardian(),book.require(WORLD,atlas.guardian()).mob());
        try(var in=Sylvaris.class.getResourceAsStream("/config/sylvaris_quests.yml")){
            if(in==null)throw new IOException("Missing Sylvaris quests");
            var options=new org.yaml.snakeyaml.LoaderOptions();
            options.setAllowDuplicateKeys(false);
            Map<String,Object> root=new org.yaml.snakeyaml.Yaml(new org.yaml.snakeyaml.constructor.SafeConstructor(options)).load(in);
            quests=new ValtheraQuests(get(root,"progression"),species,2);
            List<Map<String,Object>> npcs=get(root,"npcs");
            var sites=new LinkedHashMap<String,Giver>();
            for(var npc:npcs){
                String id=get(npc,"id");
                List<Integer> pos=get(npc,"pos");
                if(!id.startsWith("npc_world_02_") || pos.size()!=3 ||
                    sites.put(id,new Giver(id,get(npc,"name"),pos.get(0),pos.get(1),pos.get(2)))!=null)
                    throw new IOException("Invalid Sylvaris giver");
            }
            for(int step=1;step<=5;step++)if(!sites.containsKey(quests.giver(step)))throw new IOException("Missing Sylvaris giver");
            givers=List.copyOf(sites.values());
        }
    }
    public HuntingAtlas.Zone zone(Point p){return atlas.zone(p.x(),p.z());}
    public boolean roaming(String id){return profiles.containsKey(id);}
    public boolean mini(String id){return minis.containsKey(id);}
    public List<Lair> lairs(){return lairs;}
    public HuntingAtlas.Territory territory(Point p){return atlas.territory(p.x(),p.z());}
    public ValtheraBehaviour style(String id){return Objects.requireNonNull(mini(id)?minis.get(id):profiles.get(id));}
    public int level(Mob mob,Point p,RandomGenerator rng){
        if(mini(mob.id())){
            var den=territory(p);
            if(den==null || !den.mob().equals(mob.id()))throw new IllegalArgumentException("Wrong lair");
            return 16;
        }
        var z=zone(p);
        if(z==null || !(z.normal().contains(mob.id()) || z.elite().equals(mob.id())))
            throw new IllegalArgumentException("Outside Sylvaris habitat");
        if(atlas.terrainV4())return atlas.level(z,mob,rng);
        int band=atlas.zones().indexOf(z)/2;
        return rng.nextInt(Math.max(mob.minLevel(),9+2*band),Math.min(mob.maxLevel(),11+3*band)+1);
    }
    Map<String,Integer> guardianMaterials(double factor,RandomGenerator rng){
        if(!Double.isFinite(factor) || factor<0)throw new IllegalArgumentException("Guardian loot factor");
        var rewards=new LinkedHashMap<String,Integer>();
        if(rng.nextDouble()<factor)rewards.put("mat_floor_03",rng.nextInt(20,31));
        if(rng.nextDouble()<factor)rewards.put("mat_floor_04",rng.nextInt(10,16));
        if(rng.nextDouble()<factor)rewards.put("stone_t2",rng.nextInt(8,13));
        return Map.copyOf(rewards);
    }
    public Map<String,Integer> miniMaterials(String id,int level,int playerLevel,double factor,RandomGenerator rng){
        if(!mini(id) || level!=16 || playerLevel<1 || !Double.isFinite(factor) || factor<0)
            throw new IllegalArgumentException("Invalid Sylvaris mini encounter");
        var rewards=new LinkedHashMap<String,Integer>();
        if(rng.nextDouble()<factor)rewards.put("mat_floor_03",rng.nextInt(10,16));
        if(rng.nextDouble()<factor)rewards.put("mat_floor_04",rng.nextInt(5,9));
        if(rng.nextDouble()<factor)rewards.put("stone_t2",rng.nextInt(3,6));
        return Map.copyOf(rewards);
    }
    public Map<String,Integer> materials(String id,int level,int playerLevel,double factor,RandomGenerator rng){
        var m=book.require(WORLD,id).mob();
        if(!roaming(id)||level<m.minLevel()||level>m.maxLevel()||playerLevel<1||!Double.isFinite(factor)||factor<0)
            throw new IllegalArgumentException("Invalid Sylvaris encounter");
        var rewards=new LinkedHashMap<String,Integer>();
        boolean elite=m.tier()==Tier.ELITE;
        if(rng.nextDouble(100)<factor*FieldSources.FOREST.primary(elite))rewards.put("mat_floor_03",elite?rng.nextInt(3,6):rng.nextInt(1,3));
        if(rng.nextDouble(100)<factor*FieldSources.FOREST.secondary(elite))rewards.put("mat_floor_04",elite?rng.nextInt(1,4):1);
        if(rng.nextDouble(100)<factor*FieldSources.stoneChance(elite))rewards.put("stone_t2",elite?rng.nextInt(1,3):1);
        return Map.copyOf(rewards);
    }
    private ValtheraBehaviour build(String id){
        var m=book.require(WORLD,id).mob();
        String species=id.substring("sylvaris_".length());
        var moves=new ArrayList<Move>();
        boolean ranged=switch(species){
            case "lantern_wisp","bloom_weaver","grove_moth","canopy_owl","silk_weaver","canopy_wyvern","spirit_fox"->true;
            default->false;
        };
        Move first=switch(species){
            case "amber_beetle" -> skill("Amber Slam",Shape.ARC,3,110,1,1.2,"Stagger (0.5s)");
            case "blossom_mantis" -> skill("Petal Cut",Shape.ARC,3,80,2,1.25,"Bleed (2.5s)");
            case "grove_moth" -> skill("Pollen",Shape.FAN,10,1,3,1.4,"Slow I (2s)");
            case "lantern_wisp" -> skill("Lantern Ray",Shape.BOLT,15,1,1,1.2,"");
            case "bloom_weaver" -> skill("Seed Bind",Shape.BOLT,12,1,1,1.05,"Root (1.2s)");
            case "canopy_owl" -> skill("Feather Volley",Shape.BOLT,14,1,2,1.4,"");
            case "moss_tortoise" -> skill("Shell Tremor",Shape.CIRCLE,3,0,1,1.3,"Slow I (2s)");
            case "silk_weaver" -> skill("Silken Thread",Shape.BOLT,14,1,1,1,"Root (1.2s)");
            case "snaptrap_flora" -> skill("Snap",Shape.ARC,3.5,110,1,1.45,"Wound (-15% Heal, 3s)");
            case "spore_crawler" -> skill("Spore Burst",Shape.CIRCLE,3.5,0,1,1,"Poison I (3s)");
            case "vine_serpent" -> skill("Vine Fang",Shape.ARC,3,75,1,1.1,"Poison I (3s)");
            case "wild_stag","antler_alpha" -> skill("Antler Dash",Shape.LINE,4.5,1.4,1,1.35,"Stagger (0.5s)");
            case "canopy_wyvern" -> skill("Gale",Shape.FAN,16,1,3,1.6,"");
            case "grove_sentinel" -> skill("Thorn Sweep",Shape.ARC,4,150,1,1.35,"Armor Break (-10% DEF, 4s)");
            case "mycelium_brute" -> skill("Fungal Slam",Shape.CIRCLE,4,0,1,1.3,"Poison I (3s)");
            case "elder_treant" -> skill("Wild Roots",Shape.CIRCLE,5,0,1,1.15,"Root (1.2s)");
            case "spirit_fox" -> skill("Spirit Embers",Shape.BOLT,16,1,2,1.4,"Slow I (2s)");
            default->throw new IllegalArgumentException(id);
        };
        moves.add(first);
        if(m.tier()==Tier.ELITE)moves.add(new Move("skill_2",m.name()+" · Wild Pulse",19,3,14,160,1.35,
                new Area(Shape.CIRCLE,ranged?4:3.5,0,1),ranged?"Slow I (2s)":"Stagger (0.5s)"));
        moves.add(new Move("attack",m.name(),ranged?9:5,2,ranged?15:10,ranged?32:20,1,
                ranged?new Area(Shape.BOLT,13,1,1):new Area(Shape.ARC,2.3,90,1),""));
        return new ValtheraBehaviour(m.speed(),m.speed()*1.3,18,40,m.poise(),ranged?"h_ranged_shot":"melee",moves);
    }
    private static Move skill(String name,Shape shape,double range,double width,int hits,double scale,String status){
        return new Move("skill_1",name,14,Math.max(4,hits*3),12,110,scale,new Area(shape,range,width,hits),status);
    }
}
