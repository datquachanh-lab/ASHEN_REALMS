package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.*;
import java.io.IOException;
import java.util.*;
import java.util.random.RandomGenerator;
import static com.ashenrealms.rpg.world.valthera.Valthera.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;

public final class Khazrund implements UpperHunts {
    private final List<Lair> lairs;
    private final Map<String,ValtheraBehaviour> minis;
    public static final String GUARDIAN="khazdrumm_iron_colossus";
    public HuntingAtlas.Site arena(){return atlas.arena();}
    public boolean inArena(Point p){return atlas.inArena(p.x(),p.z());}
    public Mob guardian(){return book.require(WORLD,GUARDIAN).mob();}
    public String reinforcement(){return "khazdrumm_clockwork_scarab";}
    Map<String,Integer> guardianMaterials(double factor,RandomGenerator rng){
        if(!Double.isFinite(factor) || factor<0)throw new IllegalArgumentException("Guardian loot factor");
        var loot=new LinkedHashMap<String,Integer>();
        if(rng.nextDouble()<factor)loot.put("mat_floor_05",rng.nextInt(20,31));
        if(rng.nextDouble()<factor)loot.put("mat_floor_06",rng.nextInt(10,16));
        if(rng.nextDouble()<factor)loot.put("stone_t3",rng.nextInt(8,13));
        return Map.copyOf(loot);
    }
    public String worldName(){return WORLD;}
    public TowerBestiary book(){return book;}
    public List<Lair> lairs(){return lairs;}
    public HuntingAtlas.Territory territory(Point p){return atlas.territory(p.x(),p.z());}
    public boolean mini(String id){return minis.containsKey(id);}
    public static final String WORLD=TowerPortal.FLOORS.get(2);
    private final HuntingAtlas.Floor atlas;
    public HuntingAtlas.Floor atlas(){return atlas;}
    private final Map<String,ValtheraBehaviour> profiles;
    private final TowerBestiary book;
    private final ValtheraQuests quests;
    private final List<Giver> givers;
    public ValtheraQuests quests(){return quests;}
    public List<Giver> givers(){return givers;}

    public Khazrund(TowerBestiary book)throws IOException{
        this(book,null);
    }
    public Khazrund(TowerBestiary book,java.nio.file.Path layouts)throws IOException{
        this.book=book;
        atlas=HuntingAtlas.upper(3,layouts);
        Map<String,ValtheraBehaviour> all=new HashMap<>();
        for(var zone:atlas.zones()){
            for(var id:zone.normal())all.computeIfAbsent(id,this::build);
            all.computeIfAbsent(zone.elite(),this::build);
        }
        if(all.size()!=18)throw new IOException("Khazrund roster");
        profiles=Map.copyOf(all);
        lairs=atlas.territories().stream().map(t->new Lair(t.mob(),t.center().x(),t.center().y(),t.center().z())).toList();
        Map<String,ValtheraBehaviour> bosses=new HashMap<>();
        for(var l:lairs){
            var m=book.require(WORLD,l.mob()).mob();
            if(m.tier()!=Tier.MINI_BOSS || m.minLevel()!=23 || m.maxLevel()!=23)throw new IOException("Mine mini boss");
            bosses.put(l.mob(),KhazrundMinis.profile(m));
        }
        if(bosses.size()!=4)throw new IOException("Missing mine lair");
        minis=Map.copyOf(bosses);
        if(!GUARDIAN.equals(atlas.guardian()) || guardian().tier()!=Tier.WORLD_GUARDIAN || guardian().minLevel()!=23
                || guardian().maxLevel()!=23 || !roaming(reinforcement()))throw new IOException("Khazrund Guardian");
        var species=new HashMap<String,Mob>();
        for(String id:profiles.keySet())species.put(id,book.require(WORLD,id).mob());
        for(String id:atlas.lairs().keySet())species.put(id,book.require(WORLD,id).mob());
        species.put(atlas.guardian(),book.require(WORLD,atlas.guardian()).mob());
        try(var in=Khazrund.class.getResourceAsStream("/config/khazrund_quests.yml")){
            if(in==null)throw new IOException("Missing Khazrund quests");
            var options=new org.yaml.snakeyaml.LoaderOptions();
            options.setAllowDuplicateKeys(false);
            Map<String,Object> root=new org.yaml.snakeyaml.Yaml(new org.yaml.snakeyaml.constructor.SafeConstructor(options)).load(in);
            quests=new ValtheraQuests(get(root,"progression"),species,3);
            List<Map<String,Object>> npcs=get(root,"npcs");
            var sites=new LinkedHashMap<String,Giver>();
            for(var npc:npcs){
                String id=get(npc,"id");
                List<Integer> pos=get(npc,"pos");
                if(!id.startsWith("npc_world_03_") || pos.size()!=3 ||
                    sites.put(id,new Giver(id,get(npc,"name"),pos.get(0),pos.get(1),pos.get(2)))!=null)
                    throw new IOException("Invalid Khazrund giver");
            }
            for(int step=1;step<=5;step++)if(!sites.containsKey(quests.giver(step)))throw new IOException("Missing Khazrund giver");
            givers=List.copyOf(sites.values());
        }
    }
    public HuntingAtlas.Zone zone(Point p){return atlas.zone(p.x(),p.z());}
    public boolean roaming(String id){return profiles.containsKey(id);}
    public ValtheraBehaviour style(String id){return Objects.requireNonNull(mini(id)?minis.get(id):profiles.get(id));}
    public Mob species(String id){
        if(!roaming(id) && !mini(id))throw new IllegalArgumentException("Not a Khazrund hunt");
        return book.require(WORLD,id).mob();
    }
    public int level(Mob mob,Point p,RandomGenerator rng){
        if(mini(mob.id())){
            var den=territory(p);
            if(den==null || !den.mob().equals(mob.id()) || !species(mob.id()).equals(mob))
                throw new IllegalArgumentException("Wrong Khazrund lair");
            return 23;
        }
        var z=zone(p);
        if(z==null || !species(mob.id()).equals(mob) || !(z.normal().contains(mob.id()) || z.elite().equals(mob.id())))
            throw new IllegalArgumentException("Wrong Khazrund habitat");
        if(atlas.terrainV4())return atlas.level(z,mob,rng);
        int band=atlas.zones().indexOf(z)/2;
        return rng.nextInt(Math.max(mob.minLevel(),17+2*band),Math.min(mob.maxLevel(),19+2*band)+1);
    }
    public Map<String,Integer> materials(String id,int level,int playerLevel,double factor,RandomGenerator rng){
        var mob=species(id);
        if(level<mob.minLevel() || level>mob.maxLevel() || playerLevel<1 || !Double.isFinite(factor) || factor<0)
            throw new IllegalArgumentException("Invalid Khazrund encounter");
        boolean elite=mob.tier()==Tier.ELITE;
        var loot=new LinkedHashMap<String,Integer>();
        if(mini(id)){
            if(rng.nextDouble()<factor)loot.put("mat_floor_05",rng.nextInt(10,16));
            if(rng.nextDouble()<factor)loot.put("mat_floor_06",rng.nextInt(5,9));
            if(rng.nextDouble()<factor)loot.put("stone_t3",rng.nextInt(3,6));
            return Map.copyOf(loot);
        }
        if(rng.nextDouble(100)<factor*FieldSources.MINES.primary(elite))loot.put("mat_floor_05",elite?rng.nextInt(3,6):rng.nextInt(1,3));
        if(rng.nextDouble(100)<factor*FieldSources.MINES.secondary(elite))loot.put("mat_floor_06",elite?rng.nextInt(1,4):1);
        if(rng.nextDouble(100)<factor*FieldSources.stoneChance(elite))loot.put("stone_t3",elite?rng.nextInt(1,3):1);
        return Map.copyOf(loot);
    }
    private ValtheraBehaviour build(String id){
        var m=book.require(WORLD,id).mob();
        Move signature=switch(id){
            case "khazdrumm_basalt_crab" -> skill("Basalt Claw",Shape.ARC,3,100,1,1.25,"Stagger (0.5s)");
            case "khazdrumm_clockwork_scarab" -> skill("Gear Saw",Shape.ARC,3,135,2,1.2,"Bleed (2.5s)");
            case "khazdrumm_crystal_bat" -> skill("Echo Pulse",Shape.FAN,9,1,3,1.25,"");
            case "khazdrumm_ember_salamander" -> skill("Ember Spit",Shape.BOLT,12,1,1,1.4,"");
            case "khazdrumm_forge_imp" -> skill("Cinder Shot",Shape.BOLT,11,1,1,1.15,"Weaken (-10% ATK, 4s)");
            case "khazdrumm_magma_worm" -> skill("Magma Vent",Shape.CIRCLE,3,0,1,1.35,"");
            case "khazdrumm_pickaxe_revenant" -> skill("Pick Strike",Shape.ARC,3,75,1,1.35,"Armor Break (-10% DEF, 4s)");
            case "khazdrumm_rune_sentry" -> skill("Rune Lock",Shape.BOLT,13,1,1,1,"Root (1.2s)");
            case "khazdrumm_runic_wisp" -> skill("Rune Beam",Shape.BOLT,15,1,2,1.4,"");
            case "khazdrumm_slag_slime" -> skill("Slag Spill",Shape.CIRCLE,3.5,0,1,1.1,"Slow I (2s)");
            case "khazdrumm_steam_hound" -> skill("Scalding Bite",Shape.ARC,2.8,85,1,1.3,"Wound (-15% Heal, 3s)");
            case "khazdrumm_tunnel_mole" -> skill("Cave In",Shape.CIRCLE,3,0,1,1.1,"Stagger (0.5s)");
            case "khazdrumm_clockwork_valkyrie" -> skill("Rotor Sweep",Shape.ARC,4,145,2,1.5,"Bleed (3s)");
            case "khazdrumm_crystal_drake" -> skill("Prism Breath",Shape.FAN,12,1.2,3,1.55,"Slow I (2s)");
            case "khazdrumm_magma_elemental" -> skill("Lava Ring",Shape.CIRCLE,4,0,1,1.6,"");
            case "khazdrumm_obsidian_gargoyle" -> skill("Obsidian Fang",Shape.ARC,3.6,100,1,1.4,"Armor Break (-10% DEF, 4s)");
            case "khazdrumm_runesmith_guard" -> skill("Seal Pulse",Shape.CIRCLE,4,0,1,1.35,"Weaken (-10% ATK, 4s)");
            case "khazdrumm_steam_juggernaut" -> skill("Piston Hammer",Shape.ARC,4,90,1,1.45,"Knockback + 0.6s Stagger");
            default -> throw new IllegalArgumentException(id);
        };
        boolean ranged=signature.area().ranged();
        Move basic=new Move("attack",m.name(),ranged?9:5,2,ranged?15:10,ranged?32:20,1,
                ranged?new Area(Shape.BOLT,13,1,1):new Area(Shape.ARC,2.3,90,1),"");
        return new ValtheraBehaviour(m.speed(),m.speed()*1.3,18,40,m.poise(),ranged?"h_ranged_shot":"melee",List.of(signature,basic));
    }
    private static Move skill(String name,Shape shape,double range,double width,int hits,double scale,String status){
        return new Move("skill_1",name,14,Math.max(4,hits*3),12,110,scale,new Area(shape,range,width,hits),status);
    }
}
