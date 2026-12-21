package com.ashenrealms.rpg.world;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Mob;
import org.yaml.snakeyaml.Yaml;
import org.yaml.snakeyaml.LoaderOptions;
import org.yaml.snakeyaml.constructor.SafeConstructor;

/** Region and roster policy only. Loading the atlas does not enable any world. */
public final class HuntingAtlas {
    public enum Area { EAST,WEST,NORTH,OUTSIDE }
    public enum Kind { NORMAL,ELITE,MINI_BOSS,WORLD_GUARDIAN }
    public record Site(int x,int y,int z) {
        static Site read(List<Integer> xyz){
            if(xyz.size()!=3)throw new IllegalArgumentException("Expected XYZ");
            return new Site(xyz.get(0),xyz.get(1),xyz.get(2));
        }
        double distance(double x,double z){return Math.hypot(this.x-x,this.z-z);}
    }
    private record Band(int low,int high) {
        static Band read(List<Integer> range){
            if(range.size()!=2 || range.getFirst()>=range.getLast())throw new IllegalArgumentException("Invalid extent");
            return new Band(range.getFirst(),range.getLast());
        }
        boolean contains(double n){return n>=low && n<=high;}
    }
    private record Box(Band x,Band z){
        static Box read(Map<String,List<Integer>> box){
            return box.isEmpty()?null:new Box(Band.read(box.get("x")),Band.read(box.get("z")));
        }
        boolean contains(double a,double b){return a>=x.low && a<x.high && b>=z.low && b<z.high;}
    }
    public record Zone(String name,List<String> normal,String elite,int elitePct){
        public Zone {
            normal=List.copyOf(normal);
            if(name.isBlank() || Set.copyOf(normal).size()!=4 || normal.size()!=4 || elitePct<1 || elitePct>10)
                throw new IllegalArgumentException("Invalid hunting subzone "+name);
        }
        public String roll(java.util.random.RandomGenerator rng){
            return rng.nextInt(10000)>=10000-elitePct*100?elite:normal.get(rng.nextInt(normal.size()));
        }
    }
    public record Territory(String mob,Site center,String shape,int radius){
        public boolean contains(double x,double z){return center.distance(x,z)<=radius;}
    }
    public static final class Floor {
        private final List<Zone> zones;
        private final TerrainV4 terrain;
        public boolean terrainV4(){return terrain!=null;}
        /** Apply once to the native roster row. Bosses and non-V4 maps retain authored stats. */
        public Mob huntStats(Mob m,int level){
            if(!terrainV4())return m;
            switch(m.tier()){
                case NORMAL, ELITE -> {}
                default -> {return m;}
            }
            if(level<m.minLevel() || level>m.maxLevel() || level<minLevel() || level>maxLevel())
                throw new IllegalArgumentException("Invalid hunt level");
            double position=(2.0*level-minLevel()-maxLevel())/Math.max(1,maxLevel()-minLevel());
            int hp=(int)Math.round(m.hp()*(1+.10*position));
            int damage=(int)Math.round(m.damage()*(1+.08*position));
            return new Mob(m.id(),m.tier(),m.minLevel(),m.maxLevel(),
                hp,m.xp(),m.goldMin(),m.goldMax(),m.name(),m.defense(),m.resistance(),m.poise(),damage,m.speed());
        }
        public int low(int i){return terrain.low(i);}
        public int high(int i){return terrain.high(i);}
        public Site gate(int i){return terrain.site(i,city.y,true);}
        public int level(Zone zone,com.ashenrealms.rpg.world.valthera.Valthera.Mob mob,java.util.random.RandomGenerator rng){
            int i=zones.indexOf(zone);
            if(i<0 || !(zone.normal.contains(mob.id()) || zone.elite.equals(mob.id())))
                throw new IllegalArgumentException("Foreign hunt");
            return rng.nextInt(Math.max(low(i),mob.minLevel()),Math.min(high(i),mob.maxLevel())+1);
        }
        private final List<Territory> territories;
        private final Site city,arena;
        private final int reset,radius;
        private final Band eastRing,westRing,northRing,levels;
        private final Box eastBox,westBox;
        private final List<Box> custom;
        private final List<String> east,west,elite,minis;
        private final Map<String,Site> lairs;
        private final String guardian;
        @SuppressWarnings("unchecked")
        private Floor(Map<String,Object> row,Set<String> global){
            city=Site.read((List<Integer>)row.get("center"));
            arena=Site.read((List<Integer>)row.get("arena"));
            reset=(int)row.get("reset");
            radius=(int)row.get("radius");
            levels=Band.read((List<Integer>)row.get("levels"));
            var rings=(List<List<Integer>>)row.get("rings");
            eastRing=Band.read(rings.get(0));westRing=Band.read(rings.get(1));northRing=Band.read(rings.get(2));
            var boxes=(List<Map<String,List<Integer>>>)row.get("bounds");
            eastBox=Box.read(boxes.get(0));westBox=Box.read(boxes.get(1));
            var rectangles=new ArrayList<Box>();
            if(row.containsKey("hunt_boxes")){
                for(var r:(List<List<Integer>>)row.get("hunt_boxes")){
                    var box=new Box(Band.read(List.of(r.get(0),r.get(2)+1)),Band.read(List.of(r.get(1),r.get(3)+1)));
                    if(box.x.high-box.x.low<96 || box.z.high-box.z.low<96 ||
                            rectangles.stream().anyMatch(b->b.x.low<box.x.high && box.x.low<b.x.high
                                    && b.z.low<box.z.high && box.z.low<b.z.high))
                        throw new IllegalArgumentException("Overlapping or narrow hunt rectangles");
                    rectangles.add(box);
                }
                if(rectangles.size()!=6)throw new IllegalArgumentException("Six hunting areas required");
            }
            custom=List.copyOf(rectangles);
            if(city.distance(arena.x,arena.z)<=reset+radius)
                throw new IllegalArgumentException("Guardian arena intersects city");
            east=List.copyOf((List<String>)row.get("east"));
            west=List.copyOf((List<String>)row.get("west"));
            elite=List.copyOf((List<String>)row.get("elite"));
            guardian=Objects.requireNonNull((String)row.get("guardian"));
            var sites=new LinkedHashMap<String,Site>();
            ((Map<String,List<Integer>>)row.get("lairs")).forEach((id,pos)->sites.put(id,Site.read(pos)));
            lairs=Map.copyOf(sites);
            minis=List.copyOf(sites.keySet());
            var habitats=new ArrayList<Zone>();
            var common=new HashSet<String>();
            var rare=new HashSet<String>();
            for(var z:(List<Map<String,Object>>)row.get("zones")){
                var zone=new Zone((String)z.get("name"),(List<String>)z.get("normal"),(String)z.get("elite"),(int)z.get("elite_pct"));
                common.addAll(zone.normal);
                rare.add(zone.elite);
                habitats.add(zone);
            }
            zones=List.copyOf(habitats);
            if(zones.size()!=6 || !rare.equals(Set.copyOf(elite)) || common.size()!=12
                    || !common.containsAll(east) || !common.containsAll(west))throw new IllegalArgumentException("Zone assignments");
            var clearings=new ArrayList<Territory>();
            var spaces=(Map<String,Map<String,Object>>)row.get("territories");
            for(String id:minis){
                var data=spaces.get(id);
                var t=new Territory(id,lairs.get(id),(String)data.get("shape"),(int)data.get("radius"));
                if(t.radius<44 || t.radius>80 || t.center.distance(city.x,city.z)<=reset+t.radius
                        || t.center.distance(arena.x,arena.z)<=radius+t.radius
                        || clearings.stream().anyMatch(c->c.center.distance(t.center.x,t.center.z)<=c.radius+t.radius))
                    throw new IllegalArgumentException("Invalid territory "+id);
                clearings.add(t);
            }
            territories=List.copyOf(clearings);
            terrain=row.containsKey("terrain_v4")?new TerrainV4((int)row.get("terrain_v4"),zones,levels.low,levels.high):null;
            if(terrain!=null){
                if(!custom.isEmpty())throw new IllegalArgumentException("Ambiguous layout");
                for(int i=0;i<6;i++){
                    var p=terrain.site(i,city.y,false);
                    if(zone(p.x+.5,p.z+.5)!=zones.get(i))throw new IllegalArgumentException("Invalid terrain center");
                }
            }
            for(var box:custom){
                boolean playable=false;
                for(int x=box.x.low+44;!playable && x<box.x.high-44;x+=8)
                    for(int z=box.z.low+44;z<box.z.high-44;z+=8){
                        int a=x,b=z;
                        if(city.distance(x,z)>reset+44 && arena.distance(x,z)>radius+44
                                && territories.stream().noneMatch(t->t.center.distance(a,b)<=t.radius+44)){
                            playable=true;
                            break;
                        }
                    }
                if(!playable)throw new IllegalArgumentException("No open spawn ring in "+box);
            }
            if(reset<=0 || radius<=0 || (eastBox==null)!=(westBox==null)
                    || east.size()!=6 || west.size()!=6 || elite.size()!=6 || minis.size()!=4)
                throw new IllegalArgumentException("Invalid floor roster");
            for(var list:List.of(east,west,elite,minis,List.of(guardian)))for(String id:list)
                if(id.isBlank() || !global.add(id))throw new IllegalArgumentException("Invalid or repeated species "+id);
        }
        public Area area(double x,double z){
            double d=city.distance(x,z);
            if(!Double.isFinite(d) || d<=reset || arena.distance(x,z)<=radius || territory(x,z)!=null)return Area.OUTSIDE;
            if(terrain!=null && d<165)return Area.OUTSIDE;
            if(terrain!=null || !custom.isEmpty())return switch(customIndex(x,z)){
                case 0,1 -> Area.EAST;
                case 2,3 -> Area.WEST;
                case 4,5 -> Area.NORTH;
                default -> Area.OUTSIDE;
            };
            if(z<city.z && northRing.contains(d))return Area.NORTH;
            if(eastBox!=null){
                if(eastBox.contains(x,z))return Area.EAST;
                if(westBox.contains(x,z))return Area.WEST;
            }else{
                if(x>=city.x && eastRing.contains(d))return Area.EAST;
                if(x<city.x && westRing.contains(d))return Area.WEST;
            }
            return Area.OUTSIDE;
        }
        public List<Zone> zones(){return zones;}
        /** Approximate hunting waypoints only. No claim about terrain, line of sight or safe landing. */
        public Optional<Site> waypoint(int i){
            if(terrain!=null)return Optional.of(terrain.site(i,city.y,false));
            var target=zones.get(i);
            var box=!custom.isEmpty()?custom.get(i):i<2?eastBox:i<4?westBox:null;
            var ring=i<2?eastRing:i<4?westRing:northRing;
            int x0=box==null?city.x-ring.high:box.x.low, x1=box==null?city.x+ring.high:box.x.high;
            int z0=box==null?city.z-ring.high:box.z.low, z1=box==null?city.z+ring.high:box.z.high;
            if(x1<=x0 || z1<=z0)return Optional.empty();
            Site best=null;
            double score=Double.POSITIVE_INFINITY;
            for(int u=0;u<40;u++)for(int v=0;v<40;v++){
                int x=(int)Math.floor(x0+((double)x1-x0)*(u+.5)/40);
                int z=(int)Math.floor(z0+((double)z1-z0)*(v+.5)/40);
                if(zone(x+.5,z+.5)!=target)continue;
                double cost=city.distance(x,z);
                for(int angle=0;angle<8;angle++){
                    double a=angle*Math.PI/4;
                    if(zone(x+.5+36*Math.cos(a),z+.5+36*Math.sin(a))!=target)cost+=10000;
                }
                if(cost<score){score=cost;best=new Site(x,city.y,z);}
            }
            return Optional.ofNullable(best);
        }
        public List<Territory> territories(){return territories;}
        public Site city(){return city;}
        public Site arena(){return arena;}
        public boolean inArena(double x,double z){return arena.distance(x,z)<=radius;}
        public Territory territory(double x,double z){
            for(var t:territories)if(t.contains(x,z))return t;
            return null;
        }
        private int customIndex(double x,double z){
            if(terrain!=null)return terrain.index(x,z);
            for(int i=0;i<custom.size();i++)if(custom.get(i).contains(x,z))return i;
            return -1;
        }
        public Zone zone(double x,double z){
            var area=area(x,z);
            if((terrain!=null || !custom.isEmpty()) && area!=Area.OUTSIDE)return zones.get(customIndex(x,z));
            return switch(area){
                case OUTSIDE -> null;
                case NORTH -> zones.get(x<city.x?4:5);
                case EAST -> zones.get(eastBox!=null? (x>=-100?0:1) : (z<city.z?0:1));
                case WEST -> zones.get(westBox!=null? (x>=-100?2:3) : (z<city.z?2:3));
            };
        }
        public List<String> sourcePool(Area area,Kind kind){
            return switch(area){
                case EAST -> kind==Kind.NORMAL?east:List.of();
                case WEST -> kind==Kind.NORMAL?west:List.of();
                case NORTH -> kind==Kind.ELITE?elite:kind==Kind.MINI_BOSS?minis:List.of();
                case OUTSIDE -> List.of();
            };
        }
        public Map<String,Site> lairs(){return lairs;}
        public String guardian(){return guardian;}
        public int minLevel(){return levels.low;}
        public int maxLevel(){return levels.high;}
    }
    public static Map<Integer,Floor> load() throws IOException {
        return load(m->{});
    }
    @FunctionalInterface public interface Coordinates {
        void apply(Map<String,Object> row) throws IOException;
    }
    public static Map<Integer,Floor> load(Coordinates coordinates) throws IOException {
        return load(1,coordinates);
    }
    /** World-bound preset or six rectangles. */
    public static Floor upper(int number,Path directory) throws IOException {
        if(number<2 || number>7)throw new IllegalArgumentException("Upper floor required");
        String world=TowerPortal.FLOORS.get(number-1);
        if(directory==null)return load().get(number);
        Path path=directory.resolve(world+"-hunts.yml");
        if(Files.notExists(path,LinkOption.NOFOLLOW_LINKS))return load().get(number);
        if(!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS) || Files.size(path)>16384)
            throw new IOException("Invalid hunting layout "+world);
        var options=new LoaderOptions();
        options.setAllowDuplicateKeys(false);
        options.setMaxAliasesForCollections(0);
        options.setNestingDepthLimit(6);
        options.setCodePointLimit(16384);
        Object raw;
        try(var stream=Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)){
            raw=new Yaml(new SafeConstructor(options)).load(stream);
        }
        if(Map.of("world",world,"terrain","v4").equals(raw))
            return load(number,row->row.put("terrain_v4",number)).get(number);
        if(!(raw instanceof Map<?,?> header) || !header.keySet().equals(Set.of("world","hunts"))
            || !world.equals(header.get("world")) || !(header.get("hunts") instanceof List<?> boxes)
            || boxes.size()!=6)throw new IOException("Wrong world or malformed hunting layout "+world);
        for(Object box:boxes){
            if(!(box instanceof List<?> rect) || rect.size()!=4
                || rect.stream().anyMatch(n->!(n instanceof Integer x) || x< -1000 || x>999))
                throw new IOException("Invalid hunting bounds "+world);
        }
        return load(number,row->row.put("hunt_boxes",boxes)).get(number);
    }
    private static Map<Integer,Floor> load(int target,Coordinates coordinates) throws IOException {
        var options=new LoaderOptions();
        options.setAllowDuplicateKeys(false);
        try(var stream=HuntingAtlas.class.getResourceAsStream("/config/hunting_atlas.yml")){
            if(stream==null)throw new IOException("Missing hunting atlas");
            Map<String,Map<String,Object>> input=new Yaml(new SafeConstructor(options)).load(stream);
            if(input.size()!=7)throw new IOException("Expected seven worlds");
            coordinates.apply(input.get("world_0"+target));
            Set<String> seen=new HashSet<>();
            var floors=new HashMap<Integer,Floor>();
            int low=1;
            for(int i=1;i<=7;i++){
                var floor=new Floor(input.get("world_0"+i),seen);
                String world=TowerPortal.FLOORS.get(i-1);
                var ids=new HashSet<>(floor.lairs().keySet());
                ids.add(floor.guardian());
                for(var zone:floor.zones()){ids.addAll(zone.normal());ids.add(zone.elite());}
                if(ids.size()!=23 || ids.stream().anyMatch(id->!MobModels.permits(world,id,id)))
                    throw new IOException("Mob belongs to a different world or is missing in "+world);
                if(floor.minLevel()!=low)throw new IOException("Level gap on floor "+i);
                floors.put(i,floor);
                low=floor.maxLevel()+1;
            }
            if(low!=51 || seen.size()!=161)throw new IOException("Incomplete roster");
            return Map.copyOf(floors);
        }
    }
}
