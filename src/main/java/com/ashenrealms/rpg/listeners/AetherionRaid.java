package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.SkillPorts.Cast;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.logging.Level;
import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.persistence.PersistentDataType;

/** Single arena per server. Every member opts in. Main thread polls immutable DB results. */
final class AetherionRaid implements Listener,AutoCloseable {
    static final String GUIDE="§dAetherion §f· Eternal Nexus X 0 Y 100 Z -34 · Cấp 50 và bảy ấn. Mỗi người gõ /ashen party aetherion trong 30 giây.";
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Valthera rules;
    private final FrontierRoute route;
    private final EternalCouncil.Cycle cycle;
    private final ValtheraJournal journal;
    private final boolean enabled;
    private record Team(PartyManager.Roster party,List<Member> players) {}
    private final Map<UUID,Long> signed=new HashMap<>();
    private Team team;
    private CompletableFuture<AetherionTrial> pending;
    private CompletableFuture<Integer> settlement;
    private AetherionTrial trial;
    private AetherionFight fight;
    private Husk host;
    private long tick,deadline;
    private boolean paused;
    AetherionRaid(PaperCombat combat,PaperSkills skills,Valthera rules,FrontierRoute route,EternalCouncil.Cycle cycle){
        this.combat=combat;
        this.skills=skills;
        this.rules=rules;
        this.route=route;
        this.cycle=cycle;
        enabled=cycle!=null && route!=null && route.floors().size()==4
                && combat.plugin.getConfig().getBoolean("eternal-council.aetherion-raid",false);
        journal=enabled?new ValtheraJournal(combat.plugin.getDatabaseManager(),rules,combat.plugin.getCharacterManager()::syncCachedGold):null;
    }
    boolean enabled(){return enabled;}
    boolean owns(Entity e){return host!=null && host==e;}
    private Member capture(Player p){
        var seat=skills.party.seat(p);
        if(seat==null || p.getGameMode()!=GameMode.SURVIVAL || !combat.managed(p.getWorld())
                || !combat.dawnwatchEnabled() || combat.plugin.getDatabaseManager().requiresReconciliation())return null;
        var loc=p.getLocation();
        if(!AetherionArena.inside(p.getWorld().getName(),loc.getX(),loc.getY(),loc.getZ()))return null;
        int level=combat.data(p).getLevel();
        return level<50?null:new Member(skills.admittedLife(p),seat.generation(),level);
    }
    private Team snapshot(Player p){
        var seat=skills.party.seat(p);
        if(seat==null)return null;
        var party=skills.party.manager.roster(seat);
        var players=new ArrayList<Member>();
        for(var s:party==null?List.of(seat):party.members()){
            var m=capture(skills.party.resolve(s));
            if(m==null)return null;
            players.add(m);
        }
        return new Team(party,List.copyOf(players));
    }
    boolean insideTeam(Player p){
        if(host==null || team==null || p==null || p.getWorld()!=host.getWorld())return false;
        var m=capture(p);
        return m!=null && team.players.contains(m) && team.equals(snapshot(p));
    }
    private void tell(String text){
        if(team==null)return;
        for(var m:team.players){
            var p=Bukkit.getPlayer(m.owner());
            if(p!=null && m.life().equals(skills.admittedLife(p)))p.sendMessage(text);
        }
    }
    void join(Player p){
        if(!enabled || paused){p.sendMessage("§eTrận Aetherion chưa mở.");return;}
        if(host!=null || pending!=null || settlement!=null){p.sendMessage("§eĐấu trường đang bận.");return;}
        var group=snapshot(p);
        if(group==null){p.sendMessage(GUIDE+" Cả đội cần có mặt và sẵn sàng.");return;}
        if(team!=null && !team.equals(group)){p.sendMessage("§eMột đội khác đang đăng ký.");return;}
        if(team==null){team=group;deadline=tick+600;}
        signed.put(p.getUniqueId(),tick);
        if(signed.size()!=team.players.size()){
            tell("§eAetherion · "+signed.size()+"/"+team.players.size()+" · Gõ /ashen party aetherion để tham gia.");
            return;
        }
        deadline=tick+200;
        pending=AetherionTrial.prepare(rules,journal,route,cycle,p.getWorld().getName(),p.getWorld().getUID(),team.players,96000);
    }
    private void spawn(World world){
        var at=new Location(world,.5,100,-33.5);
        for(int x=-1;x<=0;x++)for(int z=-3;z<=-2;z++)if(!world.isChunkLoaded(x,z))
            throw new IllegalStateException("Unloaded arena");
        if(!at.clone().subtract(0,1,0).getBlock().getType().isSolid() || !at.getBlock().isEmpty()
                || !at.clone().add(0,1,0).getBlock().isEmpty())throw new IllegalStateException("Arena obstructed");
        host=world.spawn(at,Husk.class,CreatureSpawnEvent.SpawnReason.CUSTOM,false,h->{
            h.setAdult();
            h.setAI(false);
            h.setPersistent(false);
            h.setRemoveWhenFarAway(false);
            h.setCanPickupItems(false);
            h.setCollidable(false);
            h.setSilent(true);
            h.getEquipment().clear();
            h.addScoreboardTag("ashen.boss");
            h.customName(net.kyori.adventure.text.Component.text("Aetherion · Lv. 50"));
            h.setCustomNameVisible(true);
            h.getAttribute(Attribute.MAX_HEALTH).setBaseValue(1024);
            h.setHealth(1024);
            h.getAttribute(Attribute.ARMOR).setBaseValue(74);
            h.getAttribute(Attribute.KNOCKBACK_RESISTANCE).setBaseValue(1);
            h.getPersistentDataContainer().set(new NamespacedKey(combat.plugin,"max_poise"),PersistentDataType.DOUBLE,780d);
            h.getPersistentDataContainer().set(new NamespacedKey(combat.plugin,"resistance"),PersistentDataType.DOUBLE,67d);
        });
        fight=new AetherionFight(trial,host,combat,skills,270);
        skills.bindRaid(host,trial,fight,()->tick);
        ValtheraHost.finaleVisual(combat.plugin,host,null);
        deadline=tick+20*60*15;
        tell("§dAetherion · §fỞ trong vòng bán kính 14 khối. Rời sân hoặc đổi đội sẽ hủy trận.");
    }
    void support(Cast cast,UUID target,double gain){
        if(fight==null || cast==null || target==null)return;
        var from=Bukkit.getPlayer(cast.life().id());
        var ally=Bukkit.getPlayer(target);
        if(!insideTeam(from) || !insideTeam(ally) || !cast.life().equals(skills.admittedLife(from)))return;
        var helper=capture(from);
        if(helper!=null && helper.characterGeneration()==cast.actor().characterGeneration())
            trial.support(helper,capture(ally),gain);
    }
    void tick(){
        if(!enabled || paused)return;
        tick++;
        if(team==null)return;
        try{
            if(settlement!=null){
                if(settlement.isDone()){
                    int n=settlement.join();
                    tell("§aĐã hạ Aetherion · "+n+" chứng nhận mới trong mùa.");
                    tell("§bGõ /ashen quest để xem quyền bỏ phiếu tại bốn bục Z −12.");
                    reset();
                }
                return;
            }
            if(trial!=null && trial.phase()==AetherionTrial.Phase.DEFEATED){
                retire();
                settlement=trial.record();
                return;
            }
            var first=Bukkit.getPlayer(team.players.getFirst().owner());
            if(tick>=deadline || !team.equals(snapshot(first))){
                tell("§eĐã hủy trận Aetherion do hết giờ hoặc đội hình thay đổi.");
                reset();
                return;
            }
            if(pending!=null && pending.isDone()){
                if(pending.isCompletedExceptionally()){
                    tell("§eChưa xác minh được cấp và bảy ấn của cả đội.");
                    reset();
                    return;
                }
                trial=pending.join();
                pending=null;
                spawn(first.getWorld());
            }
            if(fight!=null){
                fight.tick(tick);
                if(trial.phase()==AetherionTrial.Phase.ABORTED)reset();
            }
        }catch(RuntimeException ex){
            paused=true;
            combat.plugin.getLogger().log(Level.SEVERE,"Aetherion suspended; reconcile before reopening",ex);
            tell("§cTạm ngưng Aetherion để đối soát.");
            reset();
        }
    }
    @EventHandler(priority=EventPriority.HIGHEST)
    public void preventVanilla(EntityDamageEvent e){
        if(owns(e.getEntity()))e.setCancelled(true);
    }
    @EventHandler(priority=EventPriority.HIGHEST)
    public void preventTransport(EntityTeleportEvent e){
        if(owns(e.getEntity()))e.setCancelled(true);
    }
    private void retire(){
        if(fight!=null){fight.close();fight=null;}
        if(host!=null){
            skills.retireRaid(host.getUniqueId());
            host.remove();
            host=null;
        }
    }
    private void reset(){
        retire();
        team=null;
        signed.clear();
        trial=null;
        pending=null;
        settlement=null;
    }
    @Override public void close(){
        HandlerList.unregisterAll(this);
        reset();
    }
}
