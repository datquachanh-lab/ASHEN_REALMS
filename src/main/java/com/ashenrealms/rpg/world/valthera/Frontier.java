package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.world.*;
import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.random.RandomGenerator;
import static com.ashenrealms.rpg.world.valthera.Valthera.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;

/** One independent roster per upper world. Reading a roster never activates a gate. */
public final class Frontier implements UpperHunts {
    private record Clip(String clip,int ticks,String pattern){}
    private final TowerBestiary book;
    private final HuntingAtlas.Floor atlas;
    public HuntingAtlas.Floor atlas(){return atlas;}
    private final String world;
    private final List<Lair> lairs;
    private final Map<String,ValtheraBehaviour> styles;
    private final ValtheraQuests quests;
    private final List<Giver> givers;
    private final Map<Tier,List<Drop>> drops=new EnumMap<>(Tier.class);
    private record Drop(String item,double chance,int low,int high){}
    public ValtheraQuests quests(){return quests;}
    public List<Giver> givers(){return givers;}
    public int floor(){return quests.floor();}
    /** North of the boss footprint, including room for five players to stand together. */
    public HuntingAtlas.Site rally(){
        int radius=book.require(world,guardian().id()).clearance().radius();
        return new HuntingAtlas.Site(arena().x(),arena().y(),arena().z()-radius-7);
    }
    public boolean atRally(Point p){
        var site=rally();
        return inArena(p) && p.distance(new Point(site.x()+.5,site.z()+.5))<=4;
    }
    public String guide(ValtheraJournal.Visit visit){
        int step=Math.min(5,visit.completed()+1);
        var giver=givers.stream().filter(g->g.id().equals(quests.giver(step))).findFirst().orElseThrow();
        String destination=giver.name()+" ("+giver.x()+", "+giver.y()+", "+giver.z()+").";
        var c=visit.counts();
        var goals=quests.objectives();
        var hunt=goals.get(0);
        var elite=goals.get(1);
        var mini=goals.get(2);
        return switch(visit.completed()){
            case 0 -> "Nhận nhiệm vụ tại "+destination;
            case 1 -> "Săn "+names(hunt)+" ("+c.getOrDefault("hunt",0)+"/"+hunt.required()+"). Thu 4 nguyên liệu chính và 2 phụ. Gặp "+destination;
            case 2 -> visit.forgeHint(quests.forgeTier(),destination);
            case 3 -> "Săn "+names(elite)+" ("+c.getOrDefault("elite",0)+"/"+elite.required()+") và mini boss ("
                    +c.getOrDefault("mini",0)+"/"+mini.required()+"). Gặp "+destination;
            case 4 -> visit.guardianDefeated()?"Đã hạ "+guardian().name()+". Nhận ấn tại "+destination:
                    "Đăng ký đánh "+guardian().name()+" tại ("+rally().x()+", "+rally().y()+", "+rally().z()
                    +"). Đứng trên nền thường, gõ /ashen hunt join hoặc chọn ô 8 hoặc 9 trống, giữ Shift và nhấp phải mặt trên. Đợi ở đây 10 giây.";
            default -> visit.level()<visit.requiredLevel()?"Đạt cấp "+visit.requiredLevel()+" rồi gặp "+destination:
                    !visit.passageOpen()?"Đã đủ cấp. Xác nhận quyền qua cổng tại "+destination:
                    floor()==7?"Đã nhận ấn thứ bảy và Celestial Sigil. Về Nexus, đến cổng phía bắc (0, 100, -50).":
                    "Đã nhận ấn tầng "+floor()+". Về Nexus, tới cổng tầng "+(floor()+1)+" tại ("+((floor()-3)*12)+", 100, 50).";
        };
    }
    private String names(ValtheraQuests.Objective goal){
        return String.join(", ",goal.species().stream().map(k->book.require(world,k).mob().name()).toList());
    }

    public Frontier(TowerBestiary book,int floor) throws IOException {
        this(book,floor,null);
    }
    public Frontier(TowerBestiary book,int floor,java.nio.file.Path layouts) throws IOException {
        if(floor<4 || floor>7)throw new IllegalArgumentException("Frontier floor");
        this.book=book;
        world=TowerPortal.FLOORS.get(floor-1);
        atlas=HuntingAtlas.upper(floor,layouts);
        lairs=atlas.territories().stream().map(t->new Lair(t.mob(),t.center().x(),t.center().y(),t.center().z())).toList();
        Map<String,List<Clip>> clips;
        try(var stream=Frontier.class.getResourceAsStream("/config/frontier_moves.json")){
            if(stream==null)throw new IOException("Missing frontier moves");
            clips=new Gson().fromJson(new InputStreamReader(stream,StandardCharsets.UTF_8),new TypeToken<Map<String,List<Clip>>>(){});
        }
        if(clips==null || clips.size()!=92)throw new IOException("Incomplete frontier");
        Set<String> nativeIds=new HashSet<>(atlas.lairs().keySet());
        nativeIds.add(atlas.guardian());
        for(var zone:atlas.zones()){
            nativeIds.addAll(zone.normal());
            nativeIds.add(zone.elite());
        }
        if(nativeIds.size()!=23 || lairs.size()!=4)throw new IOException("Invalid roster "+world);
        Map<String,ValtheraBehaviour> own=new HashMap<>();
        for(String id:nativeIds)own.put(id,profile(book.require(world,id).mob(),clips.get(id)));
        styles=Map.copyOf(own);
        try(var input=Frontier.class.getResourceAsStream("/config/world_0"+floor+"_hunts.json")){
            if(input==null)throw new IOException("Missing hunts "+world);
            var opts=new org.yaml.snakeyaml.LoaderOptions();
            opts.setAllowDuplicateKeys(false);
            Map<String,Object> data=new org.yaml.snakeyaml.Yaml(new org.yaml.snakeyaml.constructor.SafeConstructor(opts)).load(input);
            Map<String,Mob> species=new HashMap<>();
            for(var id:nativeIds)species.put(id,book.require(world,id).mob());
            quests=new ValtheraQuests(get(data,"progression"),species,floor);
            if(!quests.guardian().equals(atlas.guardian()))throw new IOException("Guardian mismatch");
            var sites=new LinkedHashMap<String,Giver>();
            List<Map<String,Object>> npcs=get(data,"npcs");
            for(var npc:npcs){
                String id=get(npc,"id");
                List<Integer> pos=get(npc,"pos");
                if(!id.startsWith("npc_world_0"+floor+"_") || pos.size()!=3
                        || sites.put(id,new Giver(id,get(npc,"name"),pos.get(0),pos.get(1),pos.get(2)))!=null)
                    throw new IOException("Invalid giver "+id);
            }
            if(sites.size()!=3)throw new IOException("Unexpected quest NPC");
            for(int i=1;i<=5;i++)if(!sites.containsKey(quests.giver(i)))throw new IOException("Missing quest NPC");
            givers=List.copyOf(sites.values());
            Map<String,List<Map<String,Object>>> tables=get(data,"drops");
            var keys=Set.of(String.format(Locale.ROOT,"mat_floor_%02d",2*floor-1),
                    "mat_floor_"+String.format(Locale.ROOT,"%02d",2*floor),"stone_t"+Math.min(6,floor));
            for(var rank:Tier.values()){
                var rolls=new ArrayList<Drop>();
                var expected=new HashSet<>(keys);
                for(var entry:tables.get(rank.name())){
                    var drop=new Drop(get(entry,"item"),get(entry,"chance"),get(entry,"low"),get(entry,"high"));
                    if(!expected.remove(drop.item) || !(drop.chance>0 && drop.chance<=100) || drop.low<1 || drop.high<drop.low)
                        throw new IOException("Invalid drop "+world);
                    rolls.add(drop);
                }
                if(!expected.isEmpty())throw new IOException("Missing drop "+world);
                drops.put(rank,List.copyOf(rolls));
            }
        }
    }

    double fieldChance(Tier tier,String material){
        return drops.get(tier).stream().filter(d->d.item.equals(material)).mapToDouble(Drop::chance).findFirst().orElse(0);
    }
    Map<String,Integer> materials(Mob mob,int level,int playerLevel,double factor,RandomGenerator rng){
        if(!book.require(world,mob.id()).mob().equals(mob) || level<mob.minLevel() || level>mob.maxLevel()
                || playerLevel<1 || !Double.isFinite(factor) || factor<0)throw new IllegalArgumentException("Invalid encounter");
        var rewards=new LinkedHashMap<String,Integer>();
        for(var d:drops.get(mob.tier()))
            if(rng.nextDouble(100)<factor*d.chance)rewards.put(d.item,rng.nextInt(d.low,d.high+1));
        return Map.copyOf(rewards);
    }

    public String worldName(){return world;}
    public TowerBestiary book(){return book;}
    public HuntingAtlas.Site arena(){return atlas.arena();}
    public boolean inArena(Point p){return atlas.inArena(p.x(),p.z());}
    public Mob guardian(){return book.require(world,atlas.guardian()).mob();}
    public String reinforcement(){return atlas.zones().getFirst().normal().getFirst();}
    public List<Lair> lairs(){return lairs;}
    public HuntingAtlas.Territory territory(Point p){return atlas.territory(p.x(),p.z());}
    public HuntingAtlas.Zone zone(Point p){return atlas.zone(p.x(),p.z());}
    public boolean mini(String id){return atlas.lairs().containsKey(id);}
    public boolean roaming(String id){return styles.containsKey(id) && !mini(id) && !atlas.guardian().equals(id);}
    public ValtheraBehaviour style(String id){
        var profile=styles.get(id);
        if(profile==null)throw new IllegalArgumentException("Non-native profile "+id);
        return profile;
    }
    public int level(Mob mob,Point p,RandomGenerator rng){
        if(!book.require(world,mob.id()).mob().equals(mob))throw new IllegalArgumentException("Species mismatch");
        if(mini(mob.id())){
            var den=territory(p);
            if(den==null || !den.mob().equals(mob.id()))throw new IllegalArgumentException("Wrong lair");
            return mob.maxLevel();
        }
        var z=zone(p);
        if(z==null || !(z.normal().contains(mob.id()) || z.elite().equals(mob.id())))
            throw new IllegalArgumentException("Wrong district");
        if(atlas.terrainV4())return atlas.level(z,mob,rng);
        int band=atlas.zones().indexOf(z)/2;
        int span=atlas.maxLevel()-atlas.minLevel();
        int lo=atlas.minLevel()+span*band/3;
        int hi=atlas.minLevel()+(span*(band+1)+2)/3;
        return rng.nextInt(Math.max(lo,mob.minLevel()),Math.min(hi,mob.maxLevel())+1);
    }

    private static ValtheraBehaviour profile(Mob m,List<Clip> clips)throws IOException{
        int count=switch(m.tier()){case NORMAL->2;case ELITE->3;case MINI_BOSS->5;case WORLD_GUARDIAN->9;};
        if(clips==null || clips.size()!=count || !"attack".equals(clips.getFirst().clip)
                || !"basic".equals(clips.getFirst().pattern))throw new IOException(m.id());
        Set<String> names=new HashSet<>(Set.of("attack"));
        var moves=new ArrayList<Move>();
        for(int i=1;i<count;i++){
            var c=clips.get(i);
            if(c.clip.isBlank() || !names.add(c.clip) || count<=3 && !c.clip.equals("skill_"+i))
                throw new IOException(m.id());
            moves.add(signature(c, count>=5));
        }
        boolean ranged=moves.getFirst().area().ranged();
        moves.add(timed(clips.getFirst(),ranged?Shape.BOLT:Shape.ARC,ranged?13:2.4,ranged?1:90,1,1,"",ranged?32:20));
        return new ValtheraBehaviour(m.speed(),m.speed()*1.3,18,40,m.poise(),ranged?"h_ranged_shot":"melee",moves);
    }

    private static Move signature(Clip c,boolean boss){
        double size=boss?1.45:1;
        return switch(c.pattern){
            case "rush" -> timed(c,Shape.LINE,6*size,1.8,1,1.35,"Knockback",105);
            case "dive" -> timed(c,Shape.LINE,7*size,1.5,1,1.30,"Bleed (2.5s)",115);
            case "bite" -> timed(c,Shape.ARC,3*size,85,1,1.35,"Wound (-15% Heal, 3s)",96);
            case "flurry" -> timed(c,Shape.ARC,3*size,110,3,1.5,"",115);
            case "crush" -> timed(c,Shape.ARC,3.5*size,75,1,1.5,"Armor Break (-10% DEF, 4s)",125);
            case "sweep" -> timed(c,Shape.ARC,4*size,150,1,1.3,"Bleed (3s)",105);
            case "bash" -> timed(c,Shape.ARC,3*size,100,1,1.2,"Knockback + 0.6s Stagger",125);
            case "venom" -> timed(c,Shape.BOLT,11,1,1,1.1,"Poison I (3s)",115);
            case "ray" -> timed(c,Shape.BOLT,14,1,1,1.4,"",100);
            case "curse" -> timed(c,Shape.BOLT,11,1,1,1.1,"Weaken (-10% ATK, 4s)",130);
            case "lance" -> timed(c,Shape.STRIP,5*size,1.4,1,1.35,"",90);
            case "quake" -> timed(c,Shape.CIRCLE,4*size,0,1,1.3,"Stagger (0.5s)",125);
            case "snare" -> timed(c,Shape.BOLT,12,1,1,1,"Root (1.2s)",145);
            case "flare" -> timed(c,Shape.CIRCLE,4*size,0,1,1.45,"",115);
            case "erupt" -> timed(c,Shape.STRIP,9,3,2,1.5,"",140);
            case "ward" -> timed(c,Shape.CIRCLE,4*size,0,1,1,"Knockback",145);
            case "roar" -> timed(c,Shape.CIRCLE,5*size,0,1,1,"Weaken (-10% ATK, 4s)",145);
            case "spin" -> timed(c,Shape.CIRCLE,3.5*size,0,2,1.4,"",115);
            case "hook" -> timed(c,Shape.STRIP,7,1.5,1,1,"Piston Pull",140);
            case "pulse" -> timed(c,Shape.CIRCLE,4*size,0,1,1.2,"Slow I (2s)",120);
            case "fan" -> timed(c,Shape.FAN,12,1,3,1.45,"",120);
            case "chill" -> timed(c,Shape.BOLT,12,1,1,1.15,"Slow I (2.5s)",110);
            default -> throw new IllegalArgumentException(c.pattern);
        };
    }
    private static Move timed(Clip c,Shape shape,double range,double width,int hits,double scale,String status,int cooldown){
        int lead=c.ticks/2,active=Math.max(hits,c.ticks/5);
        return new Move(c.clip,c.clip.equals("attack")?"Attack":c.clip.replace('_',' '),lead,active,
                c.ticks-lead-active,Math.max(c.ticks,cooldown),scale,new Area(shape,range,width,hits),status);
    }
}
