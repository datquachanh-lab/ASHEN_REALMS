package com.ashenrealms.rpg.world.valthera;

import java.io.IOException;
import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.HuntingAtlas.Area;
import com.ashenrealms.rpg.world.HuntingAtlas.Kind;
import java.util.*;
import java.util.random.RandomGenerator;
import org.yaml.snakeyaml.Yaml;
import org.yaml.snakeyaml.LoaderOptions;
import org.yaml.snakeyaml.constructor.SafeConstructor;

/** Pure World 01 policy. The caller owns terrain checks, custody and durable award transactions. */
public final class Valthera {
    public enum Tier { NORMAL, ELITE, MINI_BOSS, WORLD_GUARDIAN }
    public record Mob(String id, Tier tier, int minLevel, int maxLevel, int hp, int xp, int goldMin, int goldMax,
                      String name, int defense, int resistance, int poise, int damage, double speed) {}
    public record Point(double x, double z) {
        public Point {
            if (!Double.isFinite(x) || !Double.isFinite(z)) throw new IllegalArgumentException("position");
        }
        public double distance(Point p) { return Math.hypot(x-p.x, z-p.z); }
    }
    public record SpawnSite(Point player, Point ground, int nearby, int worldCount, long secondsSinceMini) {}
    public record Drop(String id, double chance, int min, int max) {}
    public record Guardian(double hpMultiplier, double damageMultiplier, boolean aoe, boolean adds) {}
    private final Map<String,Mob> mobs = new LinkedHashMap<>();
    private final Map<String,ValtheraBehaviour> behaviours=new LinkedHashMap<>();
    public ValtheraBehaviour behaviour(String id) {
        return Objects.requireNonNull(behaviours.get(id),id);
    }
    public record Lair(String mob,int x,int y,int z) {
        public Point center(){return new Point(x+.5,z+.5);}
    }
    private final List<Lair> lairs=new ArrayList<>();
    public List<Lair> lairs(){return List.copyOf(lairs);}
    public long miniCooldownTicks(){return cooldown*20L;}
    public boolean hasCapacity(int nearby,int total){
        return nearby>=0 && nearby<localCap && total>=nearby && total<worldCap;
    }
    public int sector(Point point) {
        for(int i=0;i<lairs.size();i++)if(lairs.get(i).center().distance(point)<=far+6)return -1-i;
        for (int i=0;i<regions.size();i++) if (regions.get(i).contains(point)) return i;
        return regions.size();
    }
    private final Map<String,List<Drop>> drops = new HashMap<>();
    /** Square envelope containing the visual model at every yaw and the host at rest. */
    public record Clearance(int radius,int height) {
        static Clearance of(double width,double depth,double height){
            if(!(width>0 && depth>0 && height>0 && width<=6 && depth<=6 && height<=8))
                throw new IllegalArgumentException("Invalid mob bounds");
            return new Clearance((int)Math.ceil((Math.hypot(width,depth)-1)/2),Math.max(2,(int)Math.ceil(height)));
        }
    }
    private final Map<String,Clearance> clearances=new HashMap<>();
    public Clearance clearance(String id){return Objects.requireNonNull(clearances.get(id),id);}
    private final List<Integer> density;
    private record Region(List<Integer> x, List<Integer> z, List<String> species, int low, int high) {
        boolean contains(Point p) {
            return p.x>=x.getFirst() && p.x<x.getLast() && p.z>=z.getFirst() && p.z<z.getLast();
        }
    }
    private final List<Region> regions = new ArrayList<>();
    private final HuntingAtlas.Floor atlas;
    public HuntingAtlas.Floor atlas(){return atlas;}
    public enum Hunt { COAST, GRAVEYARD, HIGHLANDS, OUTSIDE }
    public HuntingAtlas.Zone zone(Point p){return atlas.zone(p.x,p.z);}
    /** V4 roaming combat stays in the original field even after knockback. */
    public boolean sameRoamingField(Point home,Point at){
        if(!atlas.terrainV4())return true;
        var origin=zone(home);
        return origin!=null && origin==zone(at);
    }
    public HuntingAtlas.Territory territory(Point p){return atlas.territory(p.x,p.z);}
    public Hunt hunt(Point p) {
        return switch(atlas.area(p.x,p.z)){
            case EAST -> Hunt.COAST;
            case WEST -> Hunt.GRAVEYARD;
            case NORTH -> Hunt.HIGHLANDS;
            case OUTSIDE -> Hunt.OUTSIDE;
        };
    }

    /** One shared opportunity per occupied hunting cell. Nearby parties across cell boundaries share it too. */
    public List<Point> anchors(List<Point> admitted, RandomGenerator rng) {
        return anchors(admitted,rng,this::zone);
    }
    public List<Point> anchors(List<Point> admitted, RandomGenerator rng,java.util.function.Function<Point,HuntingAtlas.Zone> habitat) {
        record Cell(HuntingAtlas.Zone zone,int x,int z){}
        var used=new HashSet<Cell>();
        var anchors=new ArrayList<Point>();
        var players=new ArrayList<>(admitted);
        while(!players.isEmpty()){
            int i=rng.nextInt(players.size());
            Point p=players.get(i);
            players.set(i,players.getLast());
            players.removeLast();
            var area=habitat.apply(p);
            if(area==null || anchors.stream().anyMatch(a->a.distance(p)<2*near))continue;
            if(used.add(new Cell(area,(int)Math.floor(p.x/96),(int)Math.floor(p.z/96))))anchors.add(p);
        }
        return anchors;
    }
    private final Map<Tier,List<String>> pools = new EnumMap<>(Tier.class);
    private final Map<Tier,Integer> weights = new EnumMap<>(Tier.class);
    private final Point city, arena;
    public record Waystone(int x,int y,int z) {}
    private final Waystone waystone;
    public Waystone waystone(){return waystone;}
    private final int safeRadius, resetRadius, arenaRadius, near, far, localCap, worldCap, cooldown;
    private final List<Guardian> scaling = new ArrayList<>();
    private final List<Map<String,Object>> antiFarm;
    private final ValtheraQuests quests;
    public record Giver(String id,String name,int x,int y,int z) {}
    private final List<Giver> givers=new ArrayList<>();
    public List<Giver> givers() { return List.copyOf(givers); }
    private final List<Giver> residents=new ArrayList<>();
    public List<Giver> residents(){return List.copyOf(residents);}
    private final int interval, idleTicks;
    public int interval() { return interval; }
    public int idleTicks() { return idleTicks; }
    public int minDistance() { return near; }
    public int maxDistance() { return far; }
    public boolean inArena(Point point) { return point.distance(arena)<=arenaRadius; }
    public Point arenaCenter(){return arena;}
    public int arenaHeight(){return arenaY;}
    private final int arenaY;
    public boolean inCity(Point point) { return point.distance(city)<=safeRadius; }
    public boolean resetAggro(Point point) { return point.distance(city)<=resetRadius; }
    public boolean protectedArea(Point point) {
        return inCity(point) || inArena(point);
    }

    public static Valthera load() throws IOException {
        return load(null);
    }
    public static Valthera load(java.nio.file.Path layout) throws IOException {
        var options = new LoaderOptions();
        options.setAllowDuplicateKeys(false);
        try (var data = Valthera.class.getResourceAsStream("/config/valthera.yml");
             var balance = Valthera.class.getResourceAsStream("/config/valthera_balance.yml");
             var ai = Valthera.class.getResourceAsStream("/config/valthera_behaviour.yml")) {
            if (data == null || balance == null || ai == null) throw new IOException("Missing Valthera configuration");
            var yaml = new Yaml(new SafeConstructor(options));
            Map<String,Object> root=yaml.load(data);
            var floor=HuntingAtlas.load(row->{if(layout!=null)ValtheraLayout.apply(layout,root,row);}).get(1);
            return new Valthera(root,yaml.load(balance),yaml.load(ai),floor);
        }
    }

    @SuppressWarnings("unchecked")
    static <T> T get(Map<String,Object> map, String key) {
        return (T) Objects.requireNonNull(map.get(key), key);
    }
    private static Point center(Map<String,Object> zone) {
        List<Integer> coords = get(zone,"center");
        return new Point(coords.getFirst(),coords.getLast());
    }

    private Valthera(Map<String,Object> root, Map<String,Object> balance, Map<String,Object> ai,HuntingAtlas.Floor atlas) {
        this.atlas=atlas;
        Map<String,Map<String,Object>> designs=get(ai,"profiles");
        Map<String,Object> world = get(root,"world"), spawn = get(root,"spawn"), rules = get(root,"rules");
        Map<String,Object> safe = get(world,"safe_city"), boss = get(world,"guardian_sanctum");
        city = center(safe);
        safeRadius = get(safe,"radius_blocks");
        resetRadius = get(safe,"aggro_reset_radius");
        if(safeRadius<=0 || resetRadius<safeRadius || !Boolean.TRUE.equals(safe.get("no_spawn"))
                || !Boolean.FALSE.equals(safe.get("pvp_enabled")))
            throw new IllegalArgumentException("Invalid Dawnwatch sanctuary");
        arena = center(boss);
        List<Integer> pedestal=get(boss,"center");
        arenaY=pedestal.get(1);
        arenaRadius = get(boss,"radius_blocks");
        Map<String,Object> dynamic = get(spawn,"dynamic_spawn");
        interval = get(dynamic,"check_interval_ticks");
        idleTicks = Math.multiplyExact((int)dynamic.get("despawn_idle_no_player_seconds"),20);
        near = get(dynamic,"min_distance_from_player");
        far = get(dynamic,"max_distance_from_player");
        localCap = get(dynamic,"max_mobs_per_player");
        density = List.copyOf(get(balance,"density_pct"));
        if (density.size()!=localCap+1 || density.getLast()!=0 || density.stream().anyMatch(v->v<0 || v>100))
            throw new IllegalArgumentException("Invalid density");
        Map<String,Map<String,Object>> profiles = get(balance,"species");
        worldCap = get(dynamic,"world_entity_cap");
        cooldown = get(dynamic,"mini_boss_zone_cooldown_seconds");
        Map<String,List<String>> groups = get(dynamic,"pools");
        Map<String,Number> chances = get(dynamic,"tier_weights_pct");
        Map<String,Map<String,Object>> registry = get(root,"mobs"), tables = get(root,"loot");
        Set<String> seen = new HashSet<>();
        for (Tier tier : Tier.values()) {
            String table = "world_01_" + tier.name().toLowerCase(Locale.ROOT);
            List<Map<String,Object>> rolls = get(tables.get(table),"rolls");
            List<Drop> rewards = new ArrayList<>();
            for (var row : rolls) {
                String id = get(row,"item");
                // Quest proofs are never wallet balances.
                if (id.equals("solar_heart") || id.equals("floor_01_seal")) continue;
                if (!Set.of("mat_floor_01","mat_floor_02","stone_t1").contains(id))
                    throw new IllegalArgumentException(id);
                rewards.add(new Drop(id,get(row,"chance_pct"),get(row,"min_qty"),get(row,"max_qty")));
            }
            List<String> ids;
            if (tier == Tier.WORLD_GUARDIAN) {
                ids = List.of(get(boss,"boss_mob_id").toString());
            } else {
                ids = List.copyOf(groups.get(tier.name()));
                pools.put(tier,ids);
                weights.put(tier,(int)Math.round(chances.get(tier.name()).doubleValue()*100));
            }
            for (String id : ids) {
                var row = registry.get(id);
                if (!seen.add(id) || !tier.name().equals(row.get("tier")) || !table.equals(row.get("loot_table_id"))
                        || !"world_01".equals(row.get("world_id"))) throw new IllegalArgumentException(id);
                Map<String,Object> stats = get(row,"stats");
                Map<String,Number> bounds=get(row,"visual_bounds_blocks");
                clearances.put(id,Clearance.of(bounds.get("width").doubleValue(),bounds.get("depth").doubleValue(),
                        bounds.get("height").doubleValue()));
                Map<String,Object> profile = Objects.requireNonNull(profiles.get(id),id);
                int poise=get(profile,"poise");
                double speed=get(profile,"speed");
                if (tier==Tier.NORMAL || tier==Tier.ELITE) {
                    var design=ValtheraBehaviour.parse(Objects.requireNonNull(designs.get(id),id),tier==Tier.NORMAL?1:2);
                    behaviours.put(id,design);
                    poise=design.poise();
                    speed=design.walk();
                }
                Mob mob = new Mob(id,tier,get(row,"level_min"),get(row,"level_max"),get(profile,"hp"),
                        get(stats,"xp_reward"),get(stats,"gold_min"),get(stats,"gold_max"),get(row,"display_name"),
                        get(profile,"def"),get(profile,"res"),poise,
                        get(profile,"damage"),speed);
                if (mob.hp<=0 || mob.damage<=0 || mob.defense<0 || mob.resistance<0 || mob.poise<=0
                        || mob.xp<0 || mob.goldMin<0 || mob.goldMax<mob.goldMin
                        || !(mob.speed>0 && mob.speed<=1)) throw new IllegalArgumentException(id);
                mobs.put(id,mob);
                drops.put(id,rewards.stream().map(d->{
                    int pct=get(profile,d.id);
                    if (pct<0 || pct>100) throw new IllegalArgumentException(id);
                    return new Drop(d.id,pct,d.min,d.max);
                }).toList());
            }
        }
        if (!behaviours.keySet().equals(designs.keySet()) || !seen.equals(profiles.keySet()) || !seen.equals(registry.keySet()) || weights.values().stream().mapToInt(i->i).sum()!=10000)
            throw new IllegalArgumentException("Incomplete World 01 pools");
        bindMini(Warbear.ID,Warbear.profile());
        bindMini(Executioner.ID,Executioner.profile());
        bindMini(Colossus.ID,Colossus.profile());
        bindMini(Warhound.ID,Warhound.profile());
        List<Map<String,Object>> wild=get(world,"wild_regions");
        for (var zone:wild) {
            if(zone.containsKey("mini_boss_lairs")){
                List<Integer> ring=get(zone,"ring_blocks");
                if(!"NORTH".equals(zone.get("sector")) || ring.size()!=2 || ring.getFirst()<=0
                        || ring.getLast()<=ring.getFirst())throw new IllegalArgumentException("Highland ring");
                List<Map<String,Object>> entries=get(zone,"mini_boss_lairs");
                for(var entry:entries){
                    List<Integer> pos=get(entry,"pos");
                    String type=get(entry,"mob_id");
                    if(pos.size()!=3 || !pools.get(Tier.MINI_BOSS).contains(type))
                        throw new IllegalArgumentException("Invalid lair "+type);
                    var lair=new Lair(type,pos.get(0),pos.get(1),pos.get(2));
                    if(protectedArea(lair.center()) || lairs.stream().anyMatch(other->other.mob.equals(type)
                            || other.center().distance(lair.center())<=2*(far+6)))
                        throw new IllegalArgumentException("Overlapping lair "+type);
                    lairs.add(lair);
                }
            }
            if (!zone.containsKey("normal_pool")) continue;
            Map<String,List<Integer>> bounds=get(zone,"bounds_hint");
            List<String> species=get(zone,"normal_pool");
            if (species.isEmpty() || !pools.get(Tier.NORMAL).containsAll(species))
                throw new IllegalArgumentException("Invalid regional pool");
            boolean east="EAST".equals(zone.get("sector"));
            if(!Objects.equals(zone.get("sector"),regions.isEmpty()?"EAST":"WEST"))
                throw new IllegalArgumentException("Unexpected hunting zone");
            regions.add(new Region(bounds.get("x"),bounds.get("z"),species,east?1:3,east?3:6));
        }
        if(regions.size()!=2 || lairs.size()!=pools.get(Tier.MINI_BOSS).size() || cooldown<=0
                || !regions.get(0).species.equals(atlas.sourcePool(Area.EAST,Kind.NORMAL))
                || !regions.get(1).species.equals(atlas.sourcePool(Area.WEST,Kind.NORMAL))
                || !pools.get(Tier.ELITE).equals(atlas.sourcePool(Area.NORTH,Kind.ELITE))
                || !pools.get(Tier.MINI_BOSS).equals(atlas.sourcePool(Area.NORTH,Kind.MINI_BOSS))
                || !atlas.guardian().equals(boss.get("boss_mob_id"))
                || lairs.stream().anyMatch(l->!new HuntingAtlas.Site(l.x(),l.y(),l.z()).equals(atlas.lairs().get(l.mob()))))
            throw new IllegalArgumentException("Incomplete lair configuration");
        antiFarm = get(rules,"anti_farm_level_diff_multipliers");
        Map<String,Map<String,Object>> levels = get(rules,"dynamic_boss_scaling");
        Map<String,Object> guardian = get(spawn,"world_guardian_arena");
        if (!guardian.get("mob_id").equals(boss.get("boss_mob_id")) || !GuardianTrial.ID.equals(boss.get("boss_mob_id"))
                || !Boolean.TRUE.equals(guardian.get("requires_challenge_key")) ||
                levels.size() != (int)guardian.get("max_party_size"))
            throw new IllegalArgumentException("Inconsistent guardian rules");
        for (int size=1;size<=levels.size();size++) {
            var scale = levels.get(size+(size==1?"_player":"_players"));
            scaling.add(new Guardian(get(scale,"hp_mult"),get(scale,"dmg_mult"),get(scale,"extra_aoe"),get(scale,"summon_adds")));
        }
        quests = new ValtheraQuests(get(root,"progression"),mobs);
        if (!quests.key().equals(boss.get("challenge_key_id"))) throw new IllegalArgumentException("Guardian key mismatch");
        List<Integer> start=root.containsKey("first_hunt")?get(root,"first_hunt"):List.of(-10,10);
        if(atlas.terrainV4()){
            var first=atlas.waypoint(0).orElseThrow();
            firstHunt=new Point(first.x(),first.z());
        }else firstHunt=new Point(start.get(0),start.get(1));
        if(zone(firstHunt)!=atlas.zones().getFirst())throw new IllegalArgumentException("First hunt must be in Pine Forest");
        Set<String> expected=new HashSet<>();
        for (int step=1;step<=5;step++) expected.add(quests.giver(step));
        var desks=new HashMap<>(Map.of("npc_world_01_merchant","MERCHANT","npc_world_01_vault","GUILD_VAULT"));
        List<Map<String,Object>> npcs=get(root,"npcs");
        Set<Point> occupied=new HashSet<>();
        Waystone arrival=null;
        for (var npc:npcs) {
            String id=get(npc,"id");
            List<Integer> pos=get(npc,"pos");
            var point=new Point(pos.get(0),pos.get(2));
            if(!inCity(point) || !occupied.add(point))throw new IllegalArgumentException("Invalid city NPC site "+id);
            if("npc_world_01_waystone".equals(id)){
                if(arrival!=null || !inCity(new Point(point.x()+.5,point.z()+.5)))
                    throw new IllegalArgumentException("Unsafe waystone");
                if(com.ashenrealms.rpg.world.TowerPortal.RETURN.inside("floor_01_valthera",pos.get(0),pos.get(1),pos.get(2)))
                    throw new IllegalArgumentException("Waystone overlaps return portal");
                arrival=new Waystone(pos.get(0),pos.get(1),pos.get(2));
            }
            if ("npc_world_01_waystone".equals(id))continue;
            var resident=new Giver(id,get(npc,"name"),pos.get(0),pos.get(1),pos.get(2));
            String role=desks.remove(id);
            if(role!=null){
                if(!role.equals(npc.get("role")) || expected.contains(id))throw new IllegalArgumentException("Invalid service "+id);
            }else if(expected.remove(id))givers.add(resident);
            else throw new IllegalArgumentException("Unexpected resident "+id);
            residents.add(resident);
        }
        if(!desks.isEmpty())throw new IllegalArgumentException("Missing Dawnwatch service");
        if (!expected.isEmpty()) throw new IllegalArgumentException("Missing quest giver");
        waystone=Objects.requireNonNull(arrival,"Missing Dawnwatch waystone");
    }

    private final Point firstHunt;
    public Point firstHunt(){return firstHunt;}
    public ValtheraQuests quests() { return quests; }
    private void bindMini(String id,ValtheraBehaviour style) {
        var m=Objects.requireNonNull(mobs.get(id));
        if(m.tier()!=Tier.MINI_BOSS || behaviours.putIfAbsent(id,style)!=null) throw new IllegalArgumentException(id);
        mobs.put(id,new Mob(id,m.tier,m.minLevel,m.maxLevel,m.hp,m.xp,m.goldMin,m.goldMax,m.name,m.defense,
                m.resistance,style.poise(),m.damage,style.walk()));
    }
    public boolean playable(String id) { return behaviours.containsKey(id); }
    public Map<String,Mob> registry() { return Collections.unmodifiableMap(mobs); }
    public int densityPercent(int nearby) {
        return nearby<0 || nearby>=localCap ? 0 : density.get(nearby);
    }
    public int levelAt(Mob mob, Point ground, RandomGenerator rng) {
        if(atlas.terrainV4() && (mob.tier==Tier.NORMAL || mob.tier==Tier.ELITE))
            return atlas.level(zone(ground),mob,rng);
        var area=hunt(ground);
        int lower=area==Hunt.GRAVEYARD?3:area==Hunt.HIGHLANDS?5:1;
        int upper=area==Hunt.COAST?3:area==Hunt.GRAVEYARD?6:8;
        if(mob.minLevel<=upper && mob.maxLevel>=lower)
            return rng.nextInt(Math.max(lower,mob.minLevel),Math.min(upper,mob.maxLevel)+1);
        return rng.nextInt(mob.minLevel,mob.maxLevel+1);
    }

    public Optional<Mob> spawn(SpawnSite site, RandomGenerator rng) {
        var zone=zone(site.player);
        if(zone==null || zone!=zone(site.ground))return Optional.empty();
        double distance = site.player.distance(site.ground);
        if (!hasCapacity(site.nearby,site.worldCount)
                || distance < near || distance > far || site.player.distance(city) <= safeRadius
                || site.ground.distance(city) <= safeRadius || site.ground.distance(arena) <= arenaRadius
                || site.player.distance(arena) <= arenaRadius) return Optional.empty();
        return Optional.of(Objects.requireNonNull(mobs.get(zone.roll(rng))));
    }

    public Optional<Guardian> challenge(Point position, int party, boolean verifiedKey) {
        return partyScale(party,verifiedKey && inArena(position));
    }
    Optional<Guardian> partyScale(int party,boolean verifiedKey){
        if (!verifiedKey || party < 1 || party > scaling.size())
            return Optional.empty();
        return Optional.of(scaling.get(party-1));
    }

    double multiplier(int delta) {
        for (var rule : antiFarm) {
            String prefix = rule.containsKey("player_above_mob_min") ? "player_above_mob_" : "mob_above_player_";
            int diff = prefix.startsWith("player") ? delta : -delta;
            if (diff >= (int)rule.get(prefix+"min") && diff <= (int)rule.getOrDefault(prefix+"max",Integer.MAX_VALUE))
                return get(rule,"loot_multiplier");
        }
        return 1.0;
    }

    double fieldChance(String species,String material){
        return drops.get(species).stream().filter(d->d.id.equals(material)).mapToDouble(Drop::chance).findFirst().orElse(0);
    }

    /** Call separately for each eligible recipient. No item grants here. */
    public Map<String,Integer> rollMaterials(String id, int level, int playerLevel, RandomGenerator rng) {
        Mob mob = mobs.get(id);
        if (mob == null || level < mob.minLevel || level > mob.maxLevel || playerLevel < 1)
            throw new IllegalArgumentException("Unknown encounter or invalid level");
        double factor = multiplier(playerLevel-level);
        var rewards = new LinkedHashMap<String,Integer>();
        for (Drop drop : drops.get(id))
            if (rng.nextDouble(100) < Math.min(100,drop.chance*factor))
                rewards.put(drop.id,rng.nextInt(drop.min,drop.max+1));
        return Map.copyOf(rewards);
    }
}
