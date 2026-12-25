package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.character.XpProgression;
import com.ashenrealms.rpg.utils.ItemBuilder;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Mob;
import com.ashenrealms.rpg.world.valthera.Valthera;
import com.ashenrealms.rpg.world.valthera.HuntForecast;
import com.ashenrealms.rpg.world.valthera.ValtheraQuests;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal;
import net.kyori.adventure.text.Component;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.inventory.Inventory;
import java.util.*;
import java.util.function.Function;
import static net.kyori.adventure.text.format.NamedTextColor.*;

/** Immutable habitat index. Camp observations belong only to the current request. */
public final class HuntDirectory {
    private static final int[] FIELD_SLOTS={10,11,12,14,15,16};
    private static final int[] LAIR_SLOTS={28,29,33,34};
    public record Target(String label,HuntingAtlas.Site site,List<String> detail,Material icon,Object region){}
    private final Map<Integer,Target> targets;
    private final HuntingAtlas.Floor atlas;
    private final String world;
    private final int floor;
    private final HuntForecast forecast;
    private final com.ashenrealms.rpg.world.valthera.FieldSources sources;
    private final GuardianRoad guardianRoad;
    private final List<FarmRoad> farmRoads;
    private final Map<String,FarmRoad> arenaRoads;
    private final List<ValtheraQuests.Objective> objectives;
    private final Map<String,Mob> questMobs;
    private final Valthera.Giver gatekeeper;
    private final FarmRoad home;
    private final TownWalk nexus;
    private final Map<Integer,TownWalk> services;
    private final ValtheraQuests chain;
    private final Map<Integer,Valthera.Giver> town;

    public HuntDirectory(String world,HuntingAtlas.Floor atlas,Function<String,Mob> lookup){
        this(world,atlas,lookup,null);
    }
    public HuntDirectory(String world,HuntingAtlas.Floor atlas,Function<String,Mob> lookup,ValtheraQuests quests){
        this(world,atlas,lookup,quests,null);
    }
    public HuntDirectory(String world,HuntingAtlas.Floor atlas,Function<String,Mob> lookup,ValtheraQuests quests,Valthera rules){
        this(world,atlas,lookup,quests,rules,null);
    }
    public HuntDirectory(String world,HuntingAtlas.Floor atlas,Function<String,Mob> lookup,ValtheraQuests quests,Valthera rules,
                         com.ashenrealms.rpg.world.valthera.UpperHunts upper){
        this.world=world;
        this.atlas=atlas;
        floor=TowerPortal.FLOORS.indexOf(world)+1;
        guardianRoad=GuardianRoad.match(floor,atlas);
        var network=FarmRoad.network(floor,atlas);
        farmRoads=network.fields();
        arenaRoads=network.arenas();
        Function<String,Mob> local=id->{
            if(!MobModels.permits(world,id,id))throw new IllegalArgumentException("Foreign species "+id+" in "+world);
            var m=lookup.apply(id);
            if(!id.equals(m.id()))throw new IllegalArgumentException("Species mismatch "+id);
            return m;
        };
        var index=new LinkedHashMap<Integer,Target>();
        Map<String,String> hints=new HashMap<>();
        objectives=atlas.terrainV4() && quests!=null?quests.objectives():List.of();
        List<Valthera.Giver> givers=floor==1 && rules!=null ? rules.givers()
                : upper!=null && world.equals(upper.worldName()) ? upper.givers() : List.of();
        gatekeeper=objectives.isEmpty() ? null : givers.stream()
                .filter(g->g.id().equals(quests.giver(4)) && g.id().equals(quests.giver(5)))
                .findFirst().orElse(null);
        home=network.home();
        nexus=home!=null && guardianRoad!=null && atlas.terrainV4()?TownWalk.toNexus(floor,atlas.city()):null;
        services=home!=null && guardianRoad!=null && atlas.terrainV4()
                ?TownWalk.forCity(floor,atlas.city(),floor==1 && rules!=null?rules.residents():givers):Map.of();
        chain=quests;
        var contacts=new HashMap<Integer,Valthera.Giver>();
        if(!objectives.isEmpty())for(int step=1;step<=3;step++){
            String id=quests.giver(step);
            for(var npc:givers)if(id.equals(npc.id()))contacts.put(step,npc);
        }
        town=Map.copyOf(contacts);
        var roster=new HashMap<String,Mob>();
        for(var objective:objectives){
            String hint=" [NV"+objective.step()+"]";
            for(String id:objective.species()){
                roster.put(id,local.apply(id));
                hints.put(id,hint);
            }
        }
        questMobs=Map.copyOf(roster);
        int[] fields=FIELD_SLOTS, lairs=LAIR_SLOTS;
        for(int i=0;i<fields.length;i++){
            var z=atlas.zones().get(i);
            List<String> info=new ArrayList<>();
            if(atlas.terrainV4()){
                var gate=atlas.gate(i);
                info.add("Lối vào · X "+gate.x()+"  Z "+gate.z());
            }
            for(String id:z.normal())info.add("• "+describe(local.apply(id),i)+hints.getOrDefault(id,""));
            info.add("Tinh anh · "+describe(local.apply(z.elite()),i)+hints.getOrDefault(z.elite(),""));
            if(atlas.terrainV4()){
                String chance=java.math.BigDecimal.valueOf((100-z.elitePct())*25L,2)
                        .stripTrailingZeros().toPlainString().replace('.',',');
                info.add("Mỗi loài thường "+chance+"% · Tinh anh "+z.elitePct()+"%");
            }else info.add(z.elitePct()+"% mỗi lượt chọn loài tại bãi");
            index.put(fields[i],new Target(z.name(),atlas.waypoint(i).orElse(null),List.copyOf(info),Material.MAP,z));
        }
        for(int i=0;i<lairs.length;i++){
            var area=atlas.territories().get(i);
            var mob=local.apply(area.mob());
            var detail=new ArrayList<String>();
            detail.add("Mini boss · "+describe(mob)+hints.getOrDefault(area.mob(),""));
            int piece=com.ashenrealms.rpg.world.valthera.BossFragments.index(floor,area.mob());
            detail.add("B"+piece+" · Sân mở, không cần mảnh");
            detail.add("75% rơi key_"+floor+"_"+piece+" · Có thể bán trên chợ");
            detail.add("Sân riêng · Bán kính "+area.radius()+" khối");
            var road=ArenaRoad.match(floor,atlas,area);
            if(road!=null){
                detail.add(waitingLabel(road));
            }
            index.put(lairs[i],new Target(mob.name(),area.center(),List.copyOf(detail),Material.GOLDEN_AXE,area));
        }
        var boss=local.apply(atlas.guardian());
        index.put(31,new Target(boss.name(),atlas.arena(),List.of("Guardian · "+describe(boss),
                "HP cơ bản · "+boss.hp(),"Hoàn thành bước 4 để nhận chìa nhiệm vụ","/ashen quest · Kiểm tra tiến độ"),Material.NETHER_STAR,atlas));
        targets=Map.copyOf(index);
        forecast=atlas.terrainV4()&&rules!=null?new HuntForecast(atlas,local,rules):null;
        sources=forecast!=null && quests!=null && (upper==null
                ? floor==1 && atlas==rules.atlas() && quests==rules.quests()
                : world.equals(upper.worldName()) && atlas==upper.atlas() && quests==upper.quests())
                ?new com.ashenrealms.rpg.world.valthera.FieldSources(rules,upper,local):null;
        hasQuestHints=!hints.isEmpty();
    }
    private final boolean hasQuestHints;
    public Map<Integer,Target> targets(){return targets;}
    /** Directions only. No hunt admission, camp claim or quest progress. */
    public String practiceDirection(double x,double z){
        if(floor!=1 || !atlas.terrainV4() || !Double.isFinite(x) || !Double.isFinite(z))return null;
        var zone=atlas.zones().getFirst();
        if(atlas.zone(x,z)==zone)return "Đã vào "+zone.name()+". Tìm quái thường, tránh tinh anh.";
        var gate=atlas.gate(0);
        if(distance(gate,x,z)<=8)return zone.name()+" · Đi tới tâm bãi "+bearing(atlas.waypoint(0).orElseThrow(),x,z);
        if(!farmRoads.isEmpty()){
            var mark=farmRoads.getFirst().next(x,z);
            if(mark!=null)return zone.name()+" · Mốc tiếp theo "+bearing(mark.site(),x,z);
        }
        return zone.name()+" · Hướng tới lối vào "+bearing(gate,x,z);
    }
    public String guardianHint(double x,double z){
        if(guardianRoad==null)return null;
        var mark=guardianRoad.approach(home,x,z);
        if(mark==null)return guardianRoad.offRoad();
        if(guardianRoad.next(x,z)==null)return "Qua thành tới Guardian · "+mark.text(x,z);
        return mark.text(x,z)+(mark.showY()?" · Thường ở hai bên, Vô Tận ở giữa khi mở.":"");
    }
    private String describe(Mob m,int i){
        if(!atlas.terrainV4())return describe(m);
        int lo=Math.max(m.minLevel(),atlas.low(i)),hi=Math.min(m.maxLevel(),atlas.high(i));
        return m.name()+" · Cấp "+lo+(hi==lo?"":"–"+hi);
    }
    private static String describe(Mob m){
        return m.name()+" · Cấp "+m.minLevel()+(m.minLevel()==m.maxLevel()?"":"–"+m.maxLevel());
    }
    static String bearing(HuntingAtlas.Site site,double x,double z){
        double dx=site.x()+.5-x,dz=site.z()+.5-z;
        return "X "+site.x()+"  Z "+site.z()+" · "+Bearing.describe(dx,dz);
    }
    public Inventory create(double x,double z,ItemRegistry items){
        return create(x,z,items,0);
    }
    public Inventory create(double x,double z,ItemRegistry items,int level){
        return create(x,z,items,level,-1);
    }
    public boolean pointsTo(int slot){
        return services.containsKey(slot) || targets.containsKey(slot) || (slot==22 && atlas.terrainV4())
                || (slot==23 && sources!=null) || (slot==40 && home!=null && guardianRoad!=null);
    }
    /** Read-only welcome at a verified upper-floor landing. Recompute the route on click. */
    public Component arrival(String currentWorld,long generation,int level,double x,double y,double z){
        if(floor<2 || generation<=0 || !world.equals(currentWorld) || !Double.isFinite(x) || !Double.isFinite(y) || !Double.isFinite(z))
            return null;
        var pad=TowerPortal.upperTown(world);
        if(pad==null || Math.abs(y-pad.y())>3 || Math.hypot(x-pad.x()-.5,z-pad.z()-.5)>12)return null;
        var suggestion=tip(x,z,level);
        if(suggestion==null)return null;
        int index=suggestion.index();
        int low=atlas.low(index),high=atlas.high(index);
        var text=Component.empty().append(Component.text("✦ "+ForgeSources.location(floor),GOLD,net.kyori.adventure.text.format.TextDecoration.BOLD))
                .append(Component.text("   ·   Cấp "+level,AQUA))
                .append(Component.newline())
                .append(Component.text("Bãi "+(index+1)+" · "+atlas.zones().get(index).name()
                    +" · Cấp "+low+(low==high?"":"–"+high),WHITE));
        if(level<low)text=text.append(Component.newline()).append(Component.text("Quái cao cấp hơn bạn. Ưu tiên nhiệm vụ trong thành.",YELLOW));
        text=text.append(Component.newline()).append(arrivalButton("Nhiệm vụ","/ashen quest guide"));
        if(level>=low && route(generation,22,level,x,z)!=null)
            text=text.append(Component.space()).append(arrivalButton("Dẫn tới bãi","/ashen hunt guide"));
        return text.append(Component.space()).append(arrivalButton("Bảng săn","/ashen hunt"));
    }
    private static Component arrivalButton(String label,String command){
        return Component.text("["+label+"]",GREEN)
            .hoverEvent(Component.text(command,AQUA))
            .clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand(command));
    }

    record Tip(int index,String label,HuntingAtlas.Site site){}
    Tip tip(double x,double z,int level){
        if(!atlas.terrainV4() || level<1 || level>XpProgression.LEVEL_CAP)return null;
        int first=0;
        while(first<4 && level>atlas.high(first))first+=2;
        var here=atlas.zone(x,z);
        int selected=first;
        double nearest=Double.POSITIVE_INFINITY;
        for(int i=first;i<first+2;i++){
            if(atlas.zones().get(i)==here){selected=i;break;}
            double distance=distance(atlas.gate(i),x,z);
            if(distance<nearest){nearest=distance;selected=i;}
        }
        return zoneTip(selected,x,z);
    }
    private Tip zoneTip(int selected,double x,double z){
        var here=atlas.zone(x,z);
        var gate=atlas.gate(selected);
        boolean inside=atlas.zones().get(selected)==here || distance(gate,x,z)<=8;
        return new Tip(selected,(inside?"Tâm bãi":"Lối vào")+" · "+atlas.zones().get(selected).name(),
                inside?atlas.waypoint(selected).orElseThrow():gate);
    }
    private static double distance(HuntingAtlas.Site p,double x,double z){
        return Math.hypot(p.x()+.5-x,p.z()+.5-z);
    }
    public enum Access { OPEN, LOCKED, CHECKING }
    public record Camp(boolean active,long ticks,int y,int standOff,Access access){
        public Camp(boolean active,long ticks,int y,int standOff){this(active,ticks,y,standOff,Access.OPEN);}
        public Camp { java.util.Objects.requireNonNull(access); }
        boolean open(){return access==Access.OPEN;}
    }
    private String entryHint(String mob,Camp camp){
        if(camp.access()==Access.CHECKING)return "Đang xác minh quyền săn · Kiểm tra lại /ashen hunt keys";
        int slot=com.ashenrealms.rpg.world.valthera.BossFragments.index(floor,mob);
        return "Sân B"+slot+" đang khóa · Ghép 3 summon_"+floor+"_"+slot+" tại /ashen hunt keys";
    }
    private static String waitingLabel(ArenaRoad road){
        var pos=road.waiting();
        return "Điểm chờ · X "+pos.x()+" Y "+pos.y()+" Z "+pos.z();
    }
    private static final String UNKNOWN_CAMP="Chưa xác minh được sân mini boss. Hãy tra lại sau.";
    private static String cooldown(Camp c){
        return "Sớm nhất còn khoảng "+(1+(c.ticks()-1)/20)+" giây ở 20 TPS.";
    }
    private ArenaRoad approach(HuntingAtlas.Territory t,Camp c){
        if(c==null || c.active() || c.ticks()<0 || c.standOff()!=31 || c.y()!=t.center().y())return null;
        return ArenaRoad.match(floor,atlas,t);
    }
    ArenaRoad.Marker marker(HuntingAtlas.Territory t,Camp camp,double x,double z){
        if(camp==null || camp.ticks()<0)return null;
        var road=approach(t,camp);
        return road==null?new ArenaRoad.Marker("Tâm sân",t.center(),false):road.next(x,z);
    }
    /** Only use the current journal read. Never retain player progress in the shared floor menu. */
    /** Only point to a hand-in after the journal confirms the full local objective. */
    public List<String> townRoute(ValtheraJournal.Visit visit,double x,double z){
        int step=visit.completed()+1;
        var npc=town.get(step);
        if(npc==null || home==null || !Double.isFinite(x) || !Double.isFinite(z)
                || visit.passageOpen() || (step==2 && !chain.readyToReturn(visit))
                || (step==3 && visit.forgeCheck()!=ValtheraJournal.ForgeCheck.READY))return List.of();
        String action=step==1?"Nhận nhiệm vụ":"Trả nhiệm vụ";
        String target="§a"+action+" · Nhấp phải "+npc.name()+" · "+bearing(new HuntingAtlas.Site(npc.x(),npc.y(),npc.z()),x,z);
        if(distance(atlas.city(),x,z)<=12 || Math.hypot(npc.x()+.5-x,npc.z()+.5-z)<=10)return List.of(target);
        var mark=home.next(x,z);
        if(mark==null)return List.of(target);
        return List.of("§bĐường về thành · "+bearing(mark.site(),x,z)
                +(guardianRoad==null?"":" · /ashen hunt → Về thành để theo bản đồ."),target);
    }
    public List<String> questRoute(ValtheraJournal.Visit visit,double x,double z){
        return questRoute(visit,x,z,null);
    }
    public List<String> questRoute(ValtheraJournal.Visit visit,double x,double z,Map<String,Camp> camps){
        return questRoute(visit,x,z,camps,null);
    }
    public List<String> questRoute(ValtheraJournal.Visit visit,double x,double z,Map<String,Camp> camps,ItemRegistry registry){
        return fieldHint(visit,x,z,camps,registry).lines();
    }
    public record QuestHint(int slot,List<String> lines){
        private static QuestHint text(String... lines){return new QuestHint(-1,List.of(lines));}
        private static QuestHint to(int slot,String... lines){return new QuestHint(slot,List.of(lines));}
    }
    /** Resolve text and light trail from one read of the same character's journal. */
    public QuestHint objective(ValtheraJournal.Visit visit,double x,double z,Map<String,Camp> camps,ItemRegistry registry){
        if(!Double.isFinite(x)||!Double.isFinite(z)||visit.passageOpen())return QuestHint.text();
        var townLines=townRoute(visit,x,z);
        if(!townLines.isEmpty()){
            var npc=town.get(visit.completed()+1);
            int slot=services.entrySet().stream().filter(e->{
                var end=e.getValue().end;
                return end.x()==npc.x() && end.y()==npc.y() && end.z()==npc.z();
            }).mapToInt(Map.Entry::getKey).findFirst().orElse(-1);
            return new QuestHint(slot,townLines);
        }
        var seal=sealRoute(visit,x,z);
        if(!seal.isEmpty())return new QuestHint(TownWalk.Desk.GATE.slot,seal);
        if(visit.completed()==4 && !visit.guardianDefeated())return QuestHint.to(31);
        return fieldHint(visit,x,z,camps,registry);
    }
    private QuestHint fieldHint(ValtheraJournal.Visit visit,double x,double z,Map<String,Camp> camps,ItemRegistry registry){
        int step=visit.completed()+1;
        if(step==3 && sources!=null && !visit.passageOpen() && visit.forgeCheck()==ValtheraJournal.ForgeCheck.NOT_PROVEN){
            var budget=visit.forgeBudget();
            if(budget!=null && budget.first()==ValtheraJournal.FirstForge.REVIEW)return QuestHint.text();
            if(budget!=null && (budget.missingStones()==0 || budget.rule().toTier().getValue()!=chain.forgeTier()
                    || budget.rule().stoneTier()!=ForgeSources.dropTier(floor)
                    || !budget.stoneId().equals("stone_t"+(chain.forgeTier()-1))))return QuestHint.text();
            var pick=sources.upgradeStone(visit.level(),x,z);
            if(pick==null || chain.forgeTier()-1!=Math.min(floor,6))return QuestHint.text();
            var from=pick.source();
            var tip=zoneTip(from.index(),x,z);
            return QuestHint.to(budget==null?-1:23,"§bNếu cần đá "+ForgeSources.dropTier(floor)+" để nâng lên T"+chain.forgeTier()
                            +" · Bãi "+(from.index()+1)+" · "+tip.label()+" · "+bearing(tip.site(),x,z),
                    "§f"+from.mob().name()+" §7· "+range(pick)+" mỗi lần hạ, chưa tính sự kiện. /ashen hunt → Tìm đá"
                            +(visit.level()<from.low()?" §cTừ cấp "+from.low():""));
        }
        if(objectives.isEmpty() || (step!=2 && step!=4))return QuestHint.text();
        for(var objective:objectives){
            if(objective.step()!=step)continue;
            Integer count=visit.counts().get(objective.name());
            if(count==null || count<0 || count>objective.required())return QuestHint.text();
            int left=objective.required()-count;
            if(left==0)continue;
            if(objective.name().equals("mini")){
                var target=atlas.territories().stream().filter(t->objective.species().contains(t.mob()))
                    .filter(t->camps==null || camps.containsKey(t.mob()) && camps.get(t.mob()).ticks()>=0)
                    .min(Comparator.comparingInt((HuntingAtlas.Territory t)->camps==null || camps.get(t.mob()).open()?0:1)
                        .thenComparingLong(t->camps==null?0:camps.get(t.mob()).ticks())
                        .thenComparingDouble(t->distance(t.center(),x,z))).orElse(null);
                if(target==null)return QuestHint.text("§e"+UNKNOWN_CAMP);
                int slot=LAIR_SLOTS[atlas.territories().indexOf(target)];
                String title="§6Còn "+left+" mini boss · "+describe(questMobs.get(target.mob()));
                String where="§bTâm sân · "+bearing(target.center(),x,z);
                if(camps==null)return QuestHint.text(title,where);
                var camp=camps.get(target.mob());
                if(!camp.open())return QuestHint.text(title,"§e"+entryHint(target.mob(),camp),
                        "§7Săn quái thường, tinh anh hoặc mua mảnh tại Nexus · /ah find t"+floor);
                if(camp.active())return QuestHint.to(slot,title,"§aMini boss đang hiện diện trong sân.",where);
                var road=approach(target,camp);
                if(road!=null){
                    String next="§b"+road.next(x,z).text(x,z);
                    String wait="§7Cách tâm khoảng 31 khối ở Y "+camp.y()+". Tra /ashen quest khi đến mốc.";
                    if(camp.ticks()>0)return QuestHint.to(slot,title,"§e"+cooldown(camp),wait,next);
                    return QuestHint.to(slot,title,wait,next);
                }
                String hint="§7Đứng trong sân, cách tâm khoảng "+camp.standOff()+" khối ở Y "+camp.y()+".";
                if(camp.ticks()>0)return QuestHint.to(slot,title,"§e"+cooldown(camp),hint,where);
                return QuestHint.to(slot,title,hint,where);
            }
            boolean elite=objective.name().equals("elite");
            int best=-1,gap=Integer.MAX_VALUE;
            double near=Double.POSITIVE_INFINITY;
            var here=atlas.zone(x,z);
            for(int i=0;i<atlas.zones().size();i++){
                var zone=atlas.zones().get(i);
                if(elite?!objective.species().contains(zone.elite()):Collections.disjoint(zone.normal(),objective.species()))continue;
                int delta=Math.max(0,Math.max(atlas.low(i)-visit.level(),visit.level()-atlas.high(i)));
                double dist=zone==here?0:distance(atlas.gate(i),x,z);
                if(delta<gap || (delta==gap && dist<near)){best=i;gap=delta;near=dist;}
            }
            if(best<0)return QuestHint.text();
            var zone=atlas.zones().get(best);
            var point=zoneTip(best,x,z);
            var ids=elite?List.of(zone.elite()):zone.normal().stream().filter(objective.species()::contains).toList();
            var names=String.join(" / ",ids.stream().map(id->questMobs.get(id).name()).toList());
            int low=ids.stream().mapToInt(id->questMobs.get(id).minLevel()).min().orElseThrow();
            int min=Math.max(low,atlas.low(best));
            return QuestHint.to(FIELD_SLOTS[best],"§6Còn "+left+(elite?" tinh anh":" quái")+" · "+names+
                    (min>visit.level()?" §c· Từ cấp "+min:""),
                "§bBãi "+(best+1)+" · "+point.label()+" · "+bearing(point.site(),x,z));
        }
        if(step==2){
            if(visit.supplies().isEmpty())return QuestHint.text();
            if(visit.supplies().stream().anyMatch(s->s.available()<s.required()))
                return gather(visit,x,z,registry);
        }
        return QuestHint.text("§aĐủ mục tiêu bước "+step+" · Quay lại gặp NPC giao nhiệm vụ.");
    }
    String miniStoneHint(String id,int level){
        if(sources==null)return "";
        var chance=sources.miniStonePercent(id,level);
        return chance.isEmpty()?"":"Đá "+ForgeSources.dropTier(floor)+" · "+pct(chance.getAsDouble())
                +"% khi hạ solo · chưa tính sự kiện";
    }
    private static String pct(double chance){
        return java.math.BigDecimal.valueOf(chance).setScale(3,java.math.RoundingMode.HALF_UP)
                .stripTrailingZeros().toPlainString().replace('.',',');
    }
    private static String range(com.ashenrealms.rpg.world.valthera.FieldSources.Pick pick){
        return pct(pick.min())+(pick.min()==pick.max()?"":"–"+pct(pick.max()))+"%";
    }
    public record MaterialHint(int slot,String mob,String chance,String where){}
    public record StoneHint(int slot,String chance,String where,String estimate){}
    // Independent solo encounters at a fixed level, excluding events and bosses.
    static double twentyKills(double percent){
        if(!(percent>=0 && percent<=100))throw new IllegalArgumentException("stone chance");
        return -100*Math.expm1(20*Math.log1p(-percent/100));
    }
    static String stoneEstimate(double percent){
        double chance=twentyKills(percent);
        String label=percent<100 && chance>=99.95?">99,9":
                percent>0 && chance<0.05?"<0,1":pct(Math.round(chance*10)/10d);
        return "Giữ cấp, hạ 20 quái · ước tính ≥1 đá · "+label+"%";
    }
    public Optional<StoneHint> stoneHint(String id,int level,double x,double z){
        if(sources==null || !("stone_t"+ForgeSources.dropTier(floor).getValue()).equals(id))return Optional.empty();
        var pick=sources.upgradeStone(level,x,z);
        if(pick==null)return Optional.empty();
        int i=pick.source().index();
        var tip=zoneTip(i,x,z);
        double percent=sources.stonePercent(i,level);
        return Optional.of(new StoneHint(23,pct(percent)+"%",
                "Bãi "+(i+1)+" · "+tip.label()+" · "+bearing(tip.site(),x,z),stoneEstimate(percent)));
    }
    public Optional<MaterialHint> materialHint(String id,int level,double x,double z){
        if(sources==null||id==null||!id.matches("mat_floor_(0[1-9]|1[0-4])"))return Optional.empty();
        var pick=sources.pick(id,level,x,z);
        if(pick==null)return Optional.empty();
        var from=pick.source();
        int i=from.index();
        var tip=zoneTip(i,x,z);
        return Optional.of(new MaterialHint(FIELD_SLOTS[i],describe(from.mob(),i),range(pick),
                "Bãi "+(i+1)+" · "+tip.label()+" · "+bearing(tip.site(),x,z)));
    }

    private QuestHint gather(ValtheraJournal.Visit visit,double x,double z,ItemRegistry registry){
        var lines=new ArrayList<String>();
        lines.add("§eĐã đủ lượt hạ. Thu thập nốt nguyên liệu còn thiếu.");
        if(sources==null)return new QuestHint(-1,List.copyOf(lines));
        var byZone=new LinkedHashMap<Integer,List<String>>();
        var needed=visit.supplies().stream().filter(s->s.available()>=0 && s.available()<s.required())
                .map(ValtheraJournal.Supply::id).toList();
        for(var entry:sources.together(needed,visit.level(),x,z).entrySet()){
            var pick=entry.getValue();
            var from=pick.source();
            String label=registry==null?entry.getKey():registry.findMaterial(entry.getKey())
                    .map(com.ashenrealms.rpg.items.MaterialDefinition::displayName).orElse(entry.getKey());
            String chance=range(pick);
            byZone.computeIfAbsent(from.index(),k->new ArrayList<>()).add("§f"+label+" §7· "+from.mob().name()+
                    " · "+chance+" mỗi lần hạ"+(visit.level()<from.low()?" §c· Từ cấp "+from.low():""));
        }
        byZone.forEach((i,items)->{
            var point=zoneTip(i,x,z);
            lines.add("§bBãi "+(i+1)+" · "+point.label()+" · "+bearing(point.site(),x,z));
            lines.addAll(items);
        });
        return new QuestHint(byZone.isEmpty()?-1:FIELD_SLOTS[byZone.firstEntry().getKey()],List.copyOf(lines));
    }
    /** The direct line from the landing pad to the quest desk crosses the return portal. */
    public List<String> sealRoute(ValtheraJournal.Visit visit,double x,double z){
        if(gatekeeper==null || !Double.isFinite(x) || !Double.isFinite(z) || visit.passageOpen())return List.of();
        if(visit.completed()==3){
            int matched=0;
            for(var goal:objectives)if(goal.step()==4){
                if(visit.counts().getOrDefault(goal.name(),-1)!=goal.required())return List.of();
                matched++;
            }
            if(matched!=2)return List.of();
        }else if(visit.completed()==4 || visit.completed()==5){
            if(!visit.guardianDefeated() || visit.firstGuardian()==null || visit.firstGuardian().receipt()==null)
                return List.of();
            if(visit.completed()==5 && (visit.requiredLevel()<1 || visit.level()<visit.requiredLevel()))return List.of();
        }else return List.of();
        var back=Arrays.stream(TowerPortal.Route.values()).filter(r->r.origin.world().equals(world)
                && r.destinationFloor()==0).findFirst().orElseThrow().origin;
        var npc=gatekeeper;
        if(npc.x()!=back.x() || npc.z()!=back.z()+8 || npc.y()!=back.y())return List.of();
        String action=switch(visit.completed()){
            case 3 -> "Nhận chìa khóa Guardian · Không cần ghép mảnh";
            case 4 -> "Nhận ấn";
            default -> "Xác nhận lối đi";
        };
        String target="§a"+action+" · Nhấp phải "+npc.name()+" tại X "+npc.x()+" Y "+npc.y()+" Z "+npc.z()+".";
        if(z>=back.z()+2)return List.of(target);
        int east=back.x()+8;
        int approach=back.z()-(floor==1?16:24);
        String bypass="§eTránh nền vàng về Nexus. Từ điểm đáp, đi theo X/Z ("+east+", "+approach+
                ") → ("+east+", "+npc.z()+") rồi rẽ về phía Tây.";
        return List.of(bypass,target);
    }

    /** Read-only guidance after the journal has confirmed all five steps and the first kill. */
    public List<String> passageHints(ValtheraJournal.Visit visit,double x,double z,long xp,
                                      java.util.function.Predicate<TowerPortal.Route> enabled){
        return passage(visit,x,z,xp,enabled).lines();
    }

    public enum Next { NONE, TRAIN, RETURN }
    public record Passage(Next next,List<String> lines){
        private static final Passage EMPTY=new Passage(Next.NONE,List.of());
        public Component button(){
            return switch(next){
                case TRAIN -> arrivalButton("Dẫn tới bãi luyện cấp","/ashen hunt guide");
                case RETURN -> arrivalButton("Dẫn về cổng Nexus","/ashen tower");
                case NONE -> null;
            };
        }
    }

    /** Compute the wording and the route from the same journal read. No travel or unlock here. */
    public Passage passage(ValtheraJournal.Visit visit,double x,double z,long xp,
                           java.util.function.Predicate<TowerPortal.Route> enabled){
        if(visit.completed()!=5 || !visit.guardianDefeated() || visit.firstGuardian()==null || visit.firstGuardian().receipt()==null
                || floor<1 || floor>TowerPortal.FLOORS.size() || !Double.isFinite(x) || !Double.isFinite(z))return Passage.EMPTY;
        int level=visit.level(),goal=visit.requiredLevel();
        if(level<1 || level>XpProgression.LEVEL_CAP || goal!=atlas.maxLevel())return Passage.EMPTY;
        if(level<goal){
            if(visit.passageOpen() || xp<0 || xp>=XpProgression.requiredXp(level))return Passage.EMPTY;
            long gap=-xp;
            for(int i=level;i<goal;i++)gap+=XpProgression.requiredXp(i);
            var lines=new ArrayList<String>();
            lines.add("§6Còn "+gap+" XP để đạt cấp "+goal+".");
            var tip=tip(x,z,level);
            if(tip!=null){
                lines.add("§bBãi "+(tip.index()+1)+" · "+tip.label()+" · "+bearing(tip.site(),x,z));
                var estimate=forecast==null?null:forecast.at(tip.index(),level);
                if(estimate!=null && estimate.kills(level,xp)>0)
                    lines.add("§7Solo tại bãi này · Khoảng "+estimate.kills(level,xp)+" lượt hạ lên cấp "+(level+1)+".");
            }
            boolean safe=tip!=null && level>=atlas.low(tip.index()) && pointsTo(22);
            if(tip!=null && !safe)lines.add("§eQuái từ cấp "+atlas.low(tip.index())+". Hãy luyện ở tầng trước nếu chưa đủ sức.");
            return new Passage(safe?Next.TRAIN:Next.NONE,List.copyOf(lines));
        }
        if(!visit.passageOpen())return Passage.EMPTY;
        var back=TowerPortal.returnFor(world);
        if(!enabled.test(back))return new Passage(Next.NONE,List.of("§eCổng về Nexus chưa hoạt động."));
        var spot=back.origin;
        String home="§bVề Nexus · "+bearing(new HuntingAtlas.Site(spot.x(),spot.y(),spot.z()),x,z)+" · Y "+spot.y()
                +(nexus==null?"":" · /ashen tower");
        boolean last=floor==TowerPortal.FLOORS.size();
        var route=last?TowerPortal.Route.ETERNAL:TowerPortal.entryFor(TowerPortal.FLOORS.get(floor));
        String label=last?"Eternal Nexus":"tầng "+(floor+1);
        Next next=nexus==null?Next.NONE:Next.RETURN;
        if(!enabled.test(route))return new Passage(next,List.of(home,"§eCổng tới "+label+" chưa hoạt động. Tra /ashen tower tại Nexus."));
        var arch=route.origin;
        return new Passage(next,List.of(home,"§6Tại Nexus · Cổng tới "+label+" · X "+arch.x()+" Y "+arch.y()+" Z "+arch.z()));
    }
    static String progress(int level,long xp){
        if(level==XpProgression.LEVEL_CAP)return "Đã đạt cấp tối đa";
        if(level<1 || level>XpProgression.LEVEL_CAP || xp<0)return "";
        long required=XpProgression.requiredXp(level);
        if(xp>=required)return "";
        return "Còn "+(required-xp)+" XP lên cấp "+(level+1);
    }
    public Inventory create(double x,double z,ItemRegistry items,int level,long xp){
        return create(x,z,items,level,xp,null);
    }
    public Inventory create(double x,double z,ItemRegistry items,int level,long xp,Map<String,Camp> camps){
        return create(x,z,items,level,xp,camps,List.of());
    }
    public Inventory create(double x,double z,ItemRegistry items,int level,long xp,Map<String,Camp> camps,List<String> guardianNotice){
        return create(x,z,items,level,xp,camps,guardianNotice,null);
    }
    public record Activity(String world,Valthera.Point position,int count,boolean room,int near,int far,int interval){
        public static Activity snapshot(String world,Valthera.Point position,int count,int total,Valthera rules){
            if(count<0 || count>total)return null;
            return new Activity(world,position,count,rules.hasCapacity(count,total),
                    rules.minDistance(),rules.maxDistance(),rules.interval());
        }
    }
    List<String> activityLines(Activity activity,int index,double x,double z){
        if(activity==null || !atlas.terrainV4() || !world.equals(activity.world())
                || activity.position()==null || activity.position().x()!=x || activity.position().z()!=z
                || index<0 || index>=atlas.zones().size()
                || atlas.zone(x,z)!=atlas.zones().get(index))return List.of();
        var interval=activity.interval()%20==0?activity.interval()/20+" giây ở 20 TPS":activity.interval()+" tick";
        return List.of("Khi mở bảng · "+activity.count()+" quái trong "+activity.far()+" khối",
                activity.room()?"Vành sinh "+activity.near()+"–"+activity.far()+" khối · Xét mỗi "+interval
                        :"Đã chạm giới hạn quái gần bạn hoặc trong tầng");
    }
    public Inventory create(double x,double z,ItemRegistry items,int level,long xp,Map<String,Camp> camps,List<String> guardianNotice,Activity activity){
        return create(x,z,items,level,xp,camps,guardianNotice,activity,false);
    }
    public Inventory create(double x,double z,ItemRegistry items,int level,long xp,Map<String,Camp> camps,List<String> guardianNotice,Activity activity,boolean pack){
        var stone=sources==null?null:sources.upgradeStone(level,x,z);
        boolean styled=pack && atlas.terrainV4() && stone!=null && pointsTo(40)
                && services.keySet().equals(floor==1?Set.of(38,39,41,42,43):Set.of(38,39,41));
        var empty=styled?OriginSteps.EMPTY:null;
        var holder=new AshenGuiHolder(AshenGuiHolder.GuiType.HUNT,styled);
        holder.hunt(this);
        var inv=Bukkit.createInventory(holder,54,styled?RoyalUi.hunt(floor):Component.text("Bãi săn · "+ForgeSources.location(floor),DARK_RED));
        holder.setInventory(inv);
        List<Component> key=new ArrayList<>();
        var tip=tip(x,z,level);
        if(tip!=null){
            int start=tip.index()/2*2;
            String progress=progress(level,xp);
            if(!progress.isEmpty())key.add(Component.text(progress,AQUA));
            if(level<atlas.minLevel())key.add(Component.text("Quái từ cấp "+atlas.minLevel()+" · Tránh tinh anh",YELLOW));
            if(level>atlas.maxLevel())key.add(Component.text("Đã vượt cấp bãi · Kiểm tra cổng ở Nexus",YELLOW));
            key.add(Component.text("Bãi "+(start+1)+" hoặc "+(start+2)+" · Chọn một trong hai",GREEN));
            key.add(Component.text("Nhấp la bàn · "+tip.label(),GOLD));
            if(!farmRoads.isEmpty())key.add(Component.text("Nhấp để xem tuyến trên bản đồ",AQUA));
            key.add(Component.text(bearing(tip.site(),x,z),WHITE));
            key.add(Component.text(start<4?"Cấp "+atlas.low(start+2)+" → bãi "+(start+3)+" và "+(start+4)
                    :"Kiểm tra nhiệm vụ và điều kiện Guardian",GRAY));
        }
        key.add(Component.text("Bản đồ · Quái thường và tinh anh",AQUA));
        key.add(Component.text(styled?"Đầu lâu · Mini boss    Sao · Guardian":"Rìu · Mini boss    Sao · Guardian",GOLD));
        if(hasQuestHints){
            key.add(Component.text("[NV2] Hạ quái và nộp nhiệm vụ trước khi rèn",AQUA));
            key.add(Component.text("[NV4] Chỉ tính sau khi trả nhiệm vụ rèn",GOLD));
            if(floor==6)key.add(Component.text("Tầng 7 vẫn rơi đá T6 để nâng giáp",GREEN));
        }
        key.add(Component.text("Chọn để xem hướng theo X/Z.",YELLOW));
        key.add(Component.text(camps!=null && atlas.terrainV4()?"Mini boss · Kiểm lại sân khi nhấp.":"Địa bàn, không báo quái đang sống.",GRAY));
        for(String item:ForgeSources.supplies(items,floor))key.add(Component.text("• "+item,WHITE));
        inv.setItem(22,ItemBuilder.of(Material.COMPASS).icon(empty).name(Component.text("Chỉ dẫn và vật liệu",GOLD)).lore(key).build());
        if(stone!=null){
            int i=stone.source().index();
            var info=new ArrayList<Component>();
            info.add(Component.text("Bãi "+(i+1)+" · "+atlas.zones().get(i).name(),AQUA));
            info.add(Component.text(stone.source().mob().name()+" · "+range(stone),WHITE));
            double percent=sources.stonePercent(i,level);
            info.add(Component.text("Cả bãi · "+pct(percent)+"% mỗi lượt hạ",GREEN));
            info.add(Component.text(stoneEstimate(percent),WHITE));
            info.add(Component.text("Ước tính solo theo tỉ lệ sinh, chưa tính sự kiện",GRAY));
            if(camps!=null && atlas.territories().stream().anyMatch(area->!miniStoneHint(area.mob(),level).isEmpty()))
                info.add(Component.text("Rê vào mini boss để so tỉ lệ rơi đá.",AQUA));
            if(level<stone.source().low())info.add(Component.text("Cẩn thận · Quái từ cấp "+stone.source().low(),RED));
            info.add(Component.text("Nhấp để tìm đường tới bãi.",YELLOW));
            inv.setItem(23,ItemBuilder.of(Material.AMETHYST_SHARD).icon(empty).name(Component.text(
                    "Tìm đá nâng cấp "+ForgeSources.dropTier(floor),GOLD)).lore(info).hideFlags().build());
        }
        services.forEach((slot,s)->inv.setItem(slot,ItemBuilder.of(s.desk.icon).icon(empty)
                .name(Component.text(s.desk.title+" · "+s.name,GOLD))
                .lore(List.of(Component.text(bearing(s.end,x,z)+" · Y "+s.end.y(),AQUA),
                        Component.text(s.desk.hint,GREEN),
                        Component.text("Nhấp để bật hoặc tắt đường tới NPC.",YELLOW))).hideFlags().build()));
        if(pointsTo(40))inv.setItem(40,ItemBuilder.of(Material.LANTERN).icon(empty).name(Component.text("Về thành",GOLD))
                .lore(List.of(Component.text(bearing(atlas.city(),x,z),AQUA),
                        Component.text("Từ bãi săn, mini boss hoặc sân Guardian",YELLOW),
                        Component.text("Đi bộ theo bản đồ, không dịch chuyển",GRAY))).build());
        Object here=atlas.inArena(x,z)?atlas:atlas.territory(x,z);
        if(here==null)here=atlas.zone(x,z);
        for(var entry:targets.entrySet()){
            var t=entry.getValue();
            List<Component> lines=new ArrayList<>();
            if(t.region()==here)lines.add(Component.text("Bạn đang ở khu này",GREEN));
            if(entry.getKey()==31)for(String line:guardianNotice)lines.add(Component.text(line,AQUA));
            if(entry.getKey()==31 && guardianRoad!=null){
                for(String s:t.detail())lines.add(Component.text(s,WHITE));
                lines.add(Component.text(guardianHint(x,z),YELLOW));
                lines.add(Component.text("Nhấp sao để bật hoặc tắt dẫn đường.",GRAY));
            }else if(camps!=null && atlas.terrainV4() && t.region() instanceof HuntingAtlas.Territory area){
                var camp=camps.get(area.mob());
                var mark=marker(area,camp,x,z);
                var layout=ArenaRoad.match(floor,atlas,area);
                for(String s:t.detail())if(layout==null || !s.equals(waitingLabel(layout)))lines.add(Component.text(s,WHITE));
                String drop=miniStoneHint(area.mob(),level);
                if(!drop.isEmpty())lines.add(Component.text(drop,AQUA));
                if(camp!=null && !camp.open())lines.add(Component.text(entryHint(area.mob(),camp),YELLOW));
                else if(mark==null)lines.add(Component.text(UNKNOWN_CAMP,YELLOW));
                else{
                    if(camp.active())lines.add(Component.text("Mini boss đang hiện diện trong sân.",GREEN));
                    else if(camp.ticks()>0)lines.add(Component.text(cooldown(camp),YELLOW));
                    var road=approach(area,camp);
                    if(road!=null && !mark.showY())lines.add(Component.text(waitingLabel(road),GRAY));
                    if(arenaRoute(area,camp,x,z)!=null)
                        lines.add(Component.text("Nhấp để dẫn tới mốc tiếp cận · Cẩn thận trong sân",YELLOW));
                    lines.add(Component.text(mark.text(x,z),AQUA));
                }
            }else{
                for(String s:t.detail())lines.add(Component.text(s,s.startsWith("Tinh anh")?GOLD:WHITE));
                lines.add(Component.text(t.site()==null?"Chưa có mốc":bearing(t.site(),x,z),YELLOW));
            }
            String label=t.label();
            int i=t.region() instanceof HuntingAtlas.Zone zone?atlas.zones().indexOf(zone):-1;
            boolean suggested=false;
            if(i>=0 && atlas.terrainV4()){
                int lo=atlas.low(i),hi=atlas.high(i);
                label=(i+1)+". "+label+" · Cấp "+lo+(hi==lo?"":"–"+hi);
                suggested=level>=lo && level<=hi;
                if(!farmRoads.isEmpty())lines.add(Component.text("Nhấp để dẫn tới lối vào",AQUA));
                var estimate=forecast==null?null:forecast.at(i,level);
                if(estimate!=null){
                    int min=estimate.minPercent(),max=estimate.maxPercent();
                    lines.add(Component.text("Hệ số theo cấp · "+min+(min==max?"":"–"+max)+"%",min<100?YELLOW:AQUA));
                    long kills=estimate.kills(level,xp);
                    if(kills>0)lines.add(Component.text("Solo · Khoảng "+kills+" lượt hạ lên cấp "+(level+1),GRAY));
                }
                if(suggested)lines.addFirst(Component.text("Phù hợp cấp hiện tại",GREEN));
                if(tip!=null && tip.index()==i)lines.addFirst(Component.text("✦ Đích la bàn",GOLD));
                if(level>0 && level<lo)lines.addFirst(Component.text("Nên đạt cấp "+lo+" trước khi đến",YELLOW));
                var activityText=activityLines(activity,i,x,z);
                for(String text:activityText.reversed())lines.addFirst(Component.text(text,AQUA));
            }
            inv.setItem(entry.getKey(),ItemBuilder.of(t.icon()).icon(empty).name(Component.text(label,suggested?GREEN:AQUA)).lore(lines).build());
        }
        HuntPanel.install(inv,styled);
        return inv;
    }
    public boolean hasGuardianRoad(){return guardianRoad!=null;}
    public Trail toNexus(long generation,double x,double z){
        if(nexus==null || generation<=0 || !Double.isFinite(x) || !Double.isFinite(z))return null;
        return nexus.next(x,z)!=null || home.next(x,z)!=null?new Trail(generation,home,nexus):null;
    }
    public Trail route(long generation,int slot,int level,double x,double z){
        return route(generation,slot,level,x,z,Map.of());
    }
    private FarmRoad arenaRoute(HuntingAtlas.Territory area,Camp camp,double x,double z){
        var road=arenaRoads.get(area.mob());
        if(guardianRoad==null || road==null || camp==null || !camp.open() || camp.ticks()<0 || camp.standOff()!=31
                || camp.y()!=area.center().y() || distance(road.gate,x,z)<=1.5
                || (camp.active() && atlas.territory(x,z)==area))return null;
        return road;
    }
    public Trail route(long generation,int slot,int level,double x,double z,Map<String,Camp> camps){
        if(slot==31 && guardianRoad!=null)return new Trail(generation);
        if(guardianRoad==null || farmRoads.isEmpty())return null;
        var service=services.get(slot);
        if(service!=null)return service.next(x,z)!=null || home.next(x,z)!=null
                ?new Trail(generation,home,service):null;
        if(slot==40)return home==null || distance(atlas.city(),x,z)<=1.5 || home.next(x,z)==null
                ?null:new Trail(generation,home);
        var target=targets.get(slot);
        if(target!=null && target.region() instanceof HuntingAtlas.Territory area){
            var road=arenaRoute(area,camps.get(area.mob()),x,z);
            return road==null?null:new Trail(generation,road);
        }
        int index=-1;
        if(slot==23 && sources!=null){
            var stone=sources.upgradeStone(level,x,z);
            if(stone!=null)index=stone.source().index();
        }else if(slot==22){
            Tip t=tip(x,z,level);
            if(t!=null)index=t.index();
        }else if(targets.containsKey(slot) && targets.get(slot).region() instanceof HuntingAtlas.Zone zone){
            index=atlas.zones().indexOf(zone);
        }
        if(index<0 || atlas.zone(x,z)==atlas.zones().get(index) || distance(atlas.gate(index),x,z)<=8)return null;
        var road=farmRoads.get(index);
        return new Trail(generation,road);
    }
    public Trail endlessRoute(long generation){
        if(guardianRoad==null)return null;
        return new Trail(generation,null,null,true);
    }
    public final class Trail {
        private final boolean endlessRoute;
        public boolean forEndless(){return endlessRoute;}
        private final GuardianRoad.Follow walk;
        private final FarmRoad farm;
        private final TownWalk service;
        private final long generation;
        private boolean announced;
        public Trail(long generation){this(generation,null);}
        private Trail(long generation,FarmRoad farm){
            this(generation,farm,null);
        }
        private Trail(long generation,FarmRoad farm,TownWalk service){
            this(generation,farm,service,false);
        }
        private Trail(long generation,FarmRoad farm,TownWalk service,boolean endlessRoute){
            this.endlessRoute=endlessRoute;
            this.service=service;
            this.generation=generation;
            this.farm=farm;
            walk=farm==null && service==null?guardianRoad.fromFields(home):guardianRoad.new Follow(farm,service);
        }
        public boolean sameDestination(Trail other){
            return other!=null && other.matches(HuntDirectory.this,generation) && farm==other.farm && service==other.service
                    && endlessRoute==other.endlessRoute;
        }
        private boolean arena(){return farm!=null && farm.arena!=null;}
        public boolean toNexus(){return service!=null && service==nexus;}
        public void reportCamp(Player player,Map<String,Camp> camps){
            if(!arena())return;
            Camp camp=camps.get(farm.arena.id());
            if(camp==null)return;
            if(camp.active())player.sendMessage(Component.text("Mini boss đang hiện diện trong sân.",YELLOW));
            else if(camp.ticks()>0)player.sendMessage(Component.text(cooldown(camp),YELLOW));
        }
        public String destination(){
            if(endlessRoute)return "ô Vô Tận";
            if(service!=null)return service.name;
            if(farm!=null && farm==home)return "trung tâm thành";
            if(arena())return "điểm chờ X "+farm.gate.x()+" Y "+farm.arena.waiting().y()+" Z "+farm.gate.z();
            return farm==null?"Guardian":"bãi "+(farm.index+1);
        }
        public boolean matches(HuntDirectory current,long active){
            return current==HuntDirectory.this && active==generation;
        }
        public boolean advance(Player p,int tick){
            return advance(p,tick,List::of);
        }
        public boolean advance(Player p,int tick,java.util.function.Supplier<List<String>> currentNotice){
            return advance(p,tick,currentNotice,false);
        }
        GuardianRoad.State sample(int tick,double x,double y,double z,boolean waitingForEndless){
            var pad=endlessRoute || waitingForEndless?GuardianRoad.Pad.ENDLESS:GuardianRoad.Pad.NORMAL;
            return walk.sample(tick,x,y,z,pad);
        }
        public boolean advance(Player p,int tick,java.util.function.Supplier<List<String>> currentNotice,boolean endless){
            if(!world.equals(p.getWorld().getName()))return false;
            var at=p.getLocation();
            switch(sample(tick,at.getX(),at.getY(),at.getZ(),endless)){
                case WAIT->{return true;}
                case LOST->{
                    var direct=farm!=null?farm.gate:service!=null?service.end:guardianRoad.rally();
                    double dist=Math.hypot(at.getX()-direct.x()-.5,at.getZ()-direct.z()-.5);
                    if(dist<=3.0){
                        p.sendMessage(Component.text(toNexus()?"Đã tới trước cổng. Bước lên nền vàng phía Nam để về Nexus.":
                                service!=null?"Đã tới vị trí "+destination()+". "+service.desk.hint:
                                arena()?"Đã đến "+destination()+". Kiểm tra lại sân trong /ashen hunt.":
                                farm==null?"Đã đến điểm đăng ký Guardian.":
                                farm==home?"Đã về thành. Gõ /ashen quest để xem nhiệm vụ.":
                                "Đã đến lối vào "+destination()+" · "+atlas.zones().get(farm.index).name(),GOLD));
                        return false;
                    }
                    // Keep GPS continuously locked straight to the final destination even if the player cuts off-road.
                    MapNavigation.show(p,List.of(direct),true,false);
                    announced=true;
                    return true;
                }
                case IDLE->p.sendMessage(Component.text("Đã dừng dẫn đường sau một phút đứng yên.",GRAY));
                case HEIGHT->p.sendMessage(Component.text(toNexus()?"Trở lại phố ở Y "+service.end.y()+" rồi gõ /ashen tower.":service!=null?"Tìm đường phố ở Y "+service.end.y()+" rồi chọn lại NPC.":
                        arena()?"Kiểm tra độ cao tại "+destination():
                        "Kiểm tra độ cao tại điểm đăng ký · Y "+guardianRoad.rally().y(),YELLOW));
                case ARRIVED->{
                    p.sendMessage(Component.text(toNexus()?"Đã tới trước cổng. Bước lên nền vàng phía Nam để về Nexus.":
                            service!=null?"Đã tới vị trí "+destination()+". "+service.desk.hint:
                            arena()?"Đã đến "+destination()+". Kiểm tra lại sân trong /ashen hunt.":
                            endlessRoute?"Đã đến ô Vô Tận.":farm==null?"Đã đến điểm đăng ký Guardian.":
                            farm==home?"Đã về thành. Gõ /ashen quest để xem nhiệm vụ.":
                            "Đã đến lối vào "+destination()+" · "+atlas.zones().get(farm.index).name(),GOLD));
                    if(farm==null)for(String line:currentNotice.get())p.sendMessage(Component.text(line,AQUA));
                }
                case WALK->{
                    var path=walk.preview(endlessRoute || endless?GuardianRoad.Pad.ENDLESS:GuardianRoad.Pad.NORMAL);
                    var finalGoal=farm!=null?farm.gate:service!=null?service.end:guardianRoad.rally();
                    var pts=new ArrayList<>(path.points());
                    boolean done=path.complete();
                    if(!done && finalGoal!=null){
                        if(pts.isEmpty() || !pts.getLast().equals(finalGoal))pts.add(finalGoal);
                        done=true;
                    }
                    if(!announced){
                        String stop=toNexus()?"Gõ lại /ashen tower để dừng.":"Chọn lại để dừng.";
                        p.sendMessage(Component.text(MapNavigation.hint(destination(),pts)+" · "+stop
                                +(arena()?" Cẩn thận khi vào sân.":""),GOLD));
                    }
                    announced=true;
                    MapNavigation.show(p,pts,done,false);
                    return true;
                }
            }
            return false;
        }
    }
    public void point(Player p,int slot){
        point(p,slot,0);
    }
    public void point(Player p,int slot,int level){
        point(p,slot,level,null);
    }
    public void point(Player p,int slot,int level,Map<String,Camp> camps){
        if(!world.equals(p.getWorld().getName()))return;
        var t=targets.get(slot);
        var from=p.getEyeLocation().subtract(0,.35,0);
        var service=services.get(slot);
        if(service!=null){
            MapNavigation.show(p,List.of(service.end),true,true);
            p.sendMessage(service.name+" · "+bearing(service.end,from.getX(),from.getZ())
                    +". Trở lại đường săn hoặc tâm thành để bật dẫn đường.");
            return;
        }
        if(slot==40 && pointsTo(slot)){
            var area=atlas.territory(from.getX(),from.getZ());
            if(area!=null && arenaRoads.containsKey(area.mob())){
                p.sendMessage("Đi vòng tránh tâm sân tới lối ra. "+waitingLabel(arenaRoads.get(area.mob()).arena)+". Chọn lại đèn khi đến nơi.");
                return;
            }
            MapNavigation.show(p,List.of(atlas.city()),true,true);
            p.sendMessage(distance(atlas.city(),from.getX(),from.getZ())<=1.5
                    ?"Đã ở trung tâm thành. Gõ /ashen quest để xem nhiệm vụ."
                    :"Về thành · "+bearing(atlas.city(),from.getX(),from.getZ())+". Trở lại đường săn để bật dẫn đường.");
            return;
        }
        if(slot==22 || slot==23){
            var stone=slot==23 && sources!=null?sources.upgradeStone(level,from.getX(),from.getZ()):null;
            if(slot==23 && stone==null)return;
            var tip=stone==null?tip(from.getX(),from.getZ(),level):zoneTip(stone.source().index(),from.getX(),from.getZ());
            if(tip==null)return;
            t=new Target(tip.label(),tip.site(),List.of(),Material.COMPASS,atlas);
        }
        if(t==null || t.site()==null)return;
        var destination=t.site();
        String direction=bearing(destination,from.getX(),from.getZ());
        if(slot==31 && guardianRoad!=null){
            var mark=guardianRoad.approach(home,from.getX(),from.getZ());
            if(mark!=null){
                destination=mark.site();
                direction=mark.text(from.getX(),from.getZ());
            }else if(guardianRoad.rally()!=null){
                destination=guardianRoad.rally();
                direction=bearing(destination,from.getX(),from.getZ());
            }
        }
        if(camps!=null && atlas.terrainV4() && t.region() instanceof HuntingAtlas.Territory area){
            var camp=camps.get(area.mob());
            if(camp!=null && !camp.open()){
                p.sendMessage(Component.text(entryHint(area.mob(),camp),YELLOW)
                        .clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/ashen hunt keys")));
                return;
            }
            var mark=marker(area,camp,from.getX(),from.getZ());
            if(mark==null){p.sendMessage(Component.text(UNKNOWN_CAMP,YELLOW));return;}
            destination=mark.site();
            direction=mark.text(from.getX(),from.getZ());
            if(!camp.active() && camp.ticks()>0)p.sendMessage(Component.text(cooldown(camp),YELLOW));
        }
        p.sendMessage(Component.text(t.label()+" · "+direction,GOLD));
        MapNavigation.show(p,List.of(destination),true,true);
    }
    static int particleCount(double distance,int limit){
        if(!(distance>0) || !Double.isFinite(distance) || limit<=0)return 0;
        return Math.min(limit,Math.max(1,(int)(distance*2)));
    }
}
