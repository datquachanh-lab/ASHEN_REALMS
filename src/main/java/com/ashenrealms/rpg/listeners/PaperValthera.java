package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.TargetKind;
import com.ashenrealms.rpg.combat.CombatHits;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.skills.HitReport;
import com.ashenrealms.rpg.skills.SkillPorts.Cast;
import com.ashenrealms.rpg.world.valthera.Valthera;
import com.ashenrealms.rpg.world.valthera.BossFragments;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal;
import com.ashenrealms.rpg.world.valthera.AlphaHunt;
import com.ashenrealms.rpg.world.valthera.Heritage;
import com.ashenrealms.rpg.world.valthera.Sylvaris;
import com.ashenrealms.rpg.world.valthera.Khazrund;
import com.ashenrealms.rpg.world.valthera.Frontier;
import com.ashenrealms.rpg.world.valthera.FrontierRoute;
import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.MobModels;
import com.ashenrealms.rpg.world.valthera.UpperHunts;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour;
import com.ashenrealms.rpg.world.valthera.HuntShare;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.Valthera.Tier;
import com.ashenrealms.rpg.world.valthera.ValtheraHost;
import com.ashenrealms.rpg.world.valthera.ValtheraPresence;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Visitor;
import com.ashenrealms.rpg.gui.HuntDirectory.Camp;
import com.ashenrealms.rpg.gui.HuntDirectory.Access;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.scheduler.BukkitTask;

import java.io.IOException;
import java.util.*;
import java.util.logging.Level;
import java.util.random.RandomGenerator;

/** Opt-in World 01 adapter. Core owns each encounter and its attack clock. */
final class PaperValthera implements Listener, AutoCloseable {
    private static final String WORLD = "floor_01_valthera";
    private final PaperCombat combat;
    private final PaperSkills skills;
    private final Valthera rules;
    private final ValtheraLoot loot;
    private final ValtheraDeaths deaths = new ValtheraDeaths();
    private final boolean activeShare;
    private final AlphaHunt hunt=new AlphaHunt();
    private final Map<UUID,Host> hosts = new HashMap<>();
    private final ValtheraGivers givers;
    boolean ascended(){
        return givers.season!=null && givers.season.active(
                com.ashenrealms.rpg.world.valthera.EternalCouncil.Ending.DIVINE_ASCENSION);
    }
    boolean sealed(){
        return givers.season!=null && givers.season.active(
                com.ashenrealms.rpg.world.valthera.EternalCouncil.Ending.ETERNAL_SEAL);
    }
    final TowerSanctuary sanctuary;
    final AetherionRaid raid;
    private final GuardianArena arena;
    private final GuardianArena grove,forge;
    private final Map<String,GuardianArena> frontierArenas=new LinkedHashMap<>();
    java.util.concurrent.CompletableFuture<com.ashenrealms.rpg.world.valthera.EndlessTower.Stage> endlessStage(UUID id,long gen){
        return givers.endlessStage(id,gen);
    }
    com.ashenrealms.rpg.world.valthera.CouncilSeason season(){return givers.season;}
    FrontierRoute frontierRoute(){return route;}
    java.util.concurrent.CompletableFuture<ValtheraJournal.Visit> inspect(UUID id,long gen,int floor){
        return givers.inspect(id,gen,floor);
    }
    List<String> questLines(int floor,ValtheraJournal.Visit visit){return givers.questLines(floor,visit);}
    java.util.concurrent.CompletableFuture<List<String>> huntWallet(UUID owner,long gen) {
        return loot.huntWallet(owner,gen).thenApply(HuntHistory::wallet);
    }
    java.util.concurrent.CompletableFuture<List<String>> huntHistory(UUID owner,long gen) {
        return loot.huntHistory(owner,gen).thenApply(HuntHistory::lines);
    }
    java.util.concurrent.CompletableFuture<List<String>> reputation(UUID id,long gen){
        if(givers.reputation==null)return java.util.concurrent.CompletableFuture.completedFuture(
                List.of("§eDanh vọng phe phái chưa mở."));
        return givers.reputation.personal(id,gen).thenApply(ReputationGuide::lines);
    }
    java.util.concurrent.CompletableFuture<List<String>> relics(UUID id,long gen,int floor){
        return givers.relics(id,gen,floor);
    }
    java.util.concurrent.CompletableFuture<List<String>> rewards(UUID id,long gen,int floor){
        return givers.rewards(id,gen,floor);
    }
    java.util.concurrent.CompletableFuture<List<String>> councilGuide(UUID id,long gen){return givers.councilGuide(id,gen);}
    java.util.concurrent.CompletableFuture<List<ValtheraLoot.GuardianReceipt>> guardianReceipts(UUID owner,long gen,UUID encounter){
        return loot.guardianReceipts(owner,gen,encounter);
    }
    java.util.concurrent.CompletableFuture<com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory> directory(UUID id,long gen){
        return givers.directory(id,gen);
    }
    private GuardianArena arenaOf(Entity e){
        for(var a:frontierArenas.values())if(a.owns(e))return a;
        return forge!=null && forge.owns(e)?forge:grove!=null && grove.owns(e)?grove:arena;
    }
    private boolean inTrial(Player p){
        var current=frontierArenas.get(p.getWorld().getName());
        return current!=null && current.member(p) || arena.member(p) || grove!=null && grove.member(p) || forge!=null && forge.member(p);
    }
    boolean guardianArea(Player p){
        var a=frontierArenas.get(p.getWorld().getName());
        var pos=p.getLocation();
        return inTrial(p) || arena.inside(pos) || grove!=null && grove.inside(pos)
                || forge!=null && forge.inside(pos) || a!=null && a.inside(pos);
    }
    boolean signedForGuardian(UUID id){
        return arena.signed(id) || grove!=null && grove.signed(id) || forge!=null && forge.signed(id)
                || frontierArenas.values().stream().anyMatch(a->a.signed(id));
    }
    GuardianArena party(Life owner){
        Player p=Bukkit.getPlayer(owner.id());
        if(p==null || !skills.isAdmitted(owner))return null;
        var a=frontierArenas.get(p.getWorld().getName());
        if(a!=null && a.member(p))return a;
        if(grove!=null && grove.member(p))return grove;
        if(forge!=null && forge.member(p))return forge;
        return arena.member(p)?arena:null;
    }
    boolean outsideForestHome(Entity host,Location home,Location at){
        return arenaOf(host).owns(host)?!arenaOf(host).inside(at):!sameHabitat(home,at);
    }
    // Paper's plugin class loader can hide JDK RandomGeneratorFactory providers.
    private final RandomGenerator random = new SplittableRandom();
    private BukkitTask timer, combatTimer;
    private long ticks;
    private final ValtheraLairs lairs;
    private static final class Host {
        final Mob entity;
        final int level;
        final ValtheraPresence presence=new ValtheraPresence();
        HuntParticipation participation;
        final ValtheraAgent agent;
        Integer miniSector;
        int binding;
        Host(Mob entity,int level,ValtheraAgent agent) { this.entity=entity; this.level=level; this.agent=agent; }
    }

    private final Sylvaris forest;
    private final Khazrund mines;
    private final FrontierRoute route;
    private final List<String> huntingWorlds;
    private final Map<String,com.ashenrealms.rpg.gui.HuntDirectory> guides=new HashMap<>();
    GuardianArena guardianArena(Player viewer){
        var name=viewer.getWorld().getName();
        return WORLD.equals(name)?arena:Sylvaris.WORLD.equals(name)?grove:
                Khazrund.WORLD.equals(name)?forge:frontierArenas.get(name);
    }
    boolean usesV4Roads(){
        var first=guides.get(WORLD);
        return first!=null && first.hasGuardianRoad();
    }
    List<String> guardianNotice(Player viewer){
        var current=guardianArena(viewer);
        return current==null?List.of():current.notice(viewer);
    }
    com.ashenrealms.rpg.gui.HuntDirectory huntGuide(Player p){
        String name=p.getWorld().getName();
        if(!WORLD.equals(name)){
            var life=skills.admittedLife(p);
            var row=combat.data(p);
            if(life==null || row==null || !Objects.equals(rights.get(life),row.generation()))return null;
        }
        return guides.get(name);
    }
    private void registerGuide(UpperHunts roster){
        String name=roster.worldName();
        guides.put(name,new com.ashenrealms.rpg.gui.HuntDirectory(name,roster.atlas(),
                id->roster.book().require(name,id).mob(),roster.quests(),rules,roster));
    }
    private final Map<Life,Long> rights=new HashMap<>();
    private final Set<Life> checking=new HashSet<>();
    private PaperValthera(PaperCombat combat, PaperSkills skills, Valthera rules) throws IOException {
        this.combat=combat;
        this.skills=skills;
        this.rules=rules;
        sanctuary=new TowerSanctuary(combat,rules);
        lairs=new ValtheraLairs(rules,combat.plugin);
        var cfg=combat.plugin.getConfig();
        activeShare=cfg.getBoolean("progression.active-party-hunt",false);
        var layouts=combat.plugin.getDataFolder().toPath();
        forest=cfg.getBoolean("progression.sylvaris-hunts",false) && cfg.getBoolean("progression.nexus-sylvaris-gate",false)
                && cfg.getBoolean("progression.nexus-dawnwatch-gate",false)?new Sylvaris(layouts):null;
        mines=forest!=null && cfg.getBoolean("progression.nexus-ironhearth-gate",false)
                && cfg.getBoolean("progression.khazrund-hunts",false)?new Khazrund(forest.book,layouts):null;
        var names=new ArrayList<String>();
        if(forest!=null)names.add(forest.worldName());
        if(mines!=null)names.add(mines.worldName());
        var frontiers=new ArrayList<Frontier>();
        if(mines!=null && cfg.getBoolean("progression.nexus-sunfang-gate",false)
                && cfg.getBoolean("progression.drakgor-hunts",false))frontiers.add(new Frontier(forest.book,4,layouts));
        for(String key:List.of("noctharis","draconis","aetherion")){
            if(frontiers.isEmpty() || !cfg.getBoolean("progression.nexus-"+key+"-gate",false)
                    || !cfg.getBoolean("progression."+key+"-hunts",false))break;
            frontiers.add(new Frontier(forest.book,4+frontiers.size(),layouts));
        }
        route=mines==null?null:new FrontierRoute(forest,mines,frontiers);
        for(var f:frontiers)names.add(f.worldName());
        huntingWorlds=List.copyOf(names);
        guides.put(WORLD,new com.ashenrealms.rpg.gui.HuntDirectory(WORLD,rules.atlas(),rules.registry()::get,rules.quests(),rules));
        if(forest!=null)registerGuide(forest);
        if(mines!=null)registerGuide(mines);
        frontiers.forEach(this::registerGuide);
        givers=new ValtheraGivers(combat,skills,rules,forest,mines,route);
        loot=new ValtheraLoot(combat.plugin.getDatabaseManager(),rules,combat.plugin.getCharacterManager(),forest,mines,route,givers.reputation,givers.surge,true,ValtheraLoot.LairPolicy.OPEN);
        raid=new AetherionRaid(combat,skills,rules,route,givers.cycle);
        arena=new GuardianArena(this,combat,skills,rules);
        forge=mines==null?null:new GuardianArena(this,combat,skills,rules,mines,forest);
        grove=forest==null?null:new GuardianArena(this,combat,skills,rules,forest);
        for(var f:frontiers)frontierArenas.put(f.worldName(),new GuardianArena(this,combat,skills,rules,f,forest));
    }

    static PaperValthera open(PaperCombat combat, PaperSkills skills) {
        try {
            var adapter = new PaperValthera(combat,skills,Valthera.load(
                    combat.plugin.getDataFolder().toPath().resolve("valthera-layout.yml")));
            try {
                Bukkit.getPluginManager().registerEvents(adapter,combat.plugin);
                adapter.sanctuary.start();
                if(adapter.raid.enabled())Bukkit.getPluginManager().registerEvents(adapter.raid,combat.plugin);
                Bukkit.getPluginManager().registerEvents(adapter.givers,combat.plugin);
                if(adapter.givers.heritageEnabled)combat.plugin.getResourceManager().registerListener(adapter.hunt);
                Bukkit.getPluginManager().registerEvents(adapter.arena,combat.plugin);
                for(var a:adapter.frontierArenas.values())Bukkit.getPluginManager().registerEvents(a,combat.plugin);
                if(adapter.forge!=null)Bukkit.getPluginManager().registerEvents(adapter.forge,combat.plugin);
                if(adapter.grove!=null)Bukkit.getPluginManager().registerEvents(adapter.grove,combat.plugin);
                int interval=adapter.rules.interval();
                adapter.timer=Bukkit.getScheduler().runTaskTimer(combat.plugin,adapter::pulse,interval,interval);
                adapter.combatTimer=Bukkit.getScheduler().runTaskTimer(combat.plugin,adapter::think,1,1);
                return adapter;
            } catch (RuntimeException failure) {
                adapter.close();
                throw failure;
            }
        } catch (IOException ex) { throw new IllegalStateException("Valthera unavailable",ex); }
    }

    boolean questGiver(Entity entity) {
        return givers.owns(entity);
    }

    void fullyRecovered(Mob entity){
        var host=hosts.get(entity.getUniqueId());
        if(host!=null && host.entity==entity)host.participation=null;
    }

    boolean tracked(Entity entity) {
        var host=hosts.get(entity.getUniqueId());
        return host!=null && host.entity==entity;
    }
    private boolean fieldDenied(Player p,Entity entity){
        if(!WORLD.equals(entity.getWorld().getName()) || !rules.atlas().terrainV4())return false;
        var ai=hosts.get(entity.getUniqueId()).agent;
        return ai!=null && ai.fieldBound() && (ai.outsideRoamingField(entity.getLocation()) || ai.outsideRoamingField(p.getLocation()));
    }

    int attackLevel(Entity entity) {
        return entity!=null && tracked(entity) ? hosts.get(entity.getUniqueId()).level : 1;
    }

    @EventHandler(priority=EventPriority.LOWEST,ignoreCancelled=true)
    public void guardAttack(EntityDamageByEntityEvent event) {
        if (tracked(event.getDamager())) event.setCancelled(true);
    }

    void registerArena(Husk h,Valthera.Mob spec){
        skills.bindHost(h,spec.hp());
        int level=upperWorld(h.getWorld())?spec.maxLevel():8;
        var ai=spec.tier()==Tier.WORLD_GUARDIAN?null:new ValtheraAgent(this,combat,skills,rules,spec,level,h,false);
        deaths.add(new ValtheraDeaths.Encounter(h.getUniqueId(),h.getWorld().getUID(),spec.id(),level));
        hosts.put(h.getUniqueId(),new Host(h,level,ai));
    }
    void retireArena(UUID id){
        var host=hosts.get(id);
        if(host!=null)retire(host.entity);
    }
    @org.bukkit.event.EventHandler(priority=org.bukkit.event.EventPriority.HIGHEST,ignoreCancelled=true)
    public void keepHostInWorld(org.bukkit.event.entity.EntityTeleportEvent event){
        var destination=event.getTo();
        var entity=event.getEntity();
        if((tracked(entity) || entity instanceof Husk h && ValtheraHost.bound(h))
                && (destination==null || !entity.getWorld().equals(destination.getWorld())))
            event.setCancelled(true);
    }
    // EntityPortalEvent owns a separate HandlerList on Paper 1.21.4.
    @org.bukkit.event.EventHandler(priority=org.bukkit.event.EventPriority.HIGHEST,ignoreCancelled=true)
    public void keepHostAtPortal(org.bukkit.event.entity.EntityPortalEvent event){
        keepHostInWorld(event);
    }

    java.util.concurrent.CompletableFuture<Boolean> passage(UUID id,long gen){return givers.passage(id,gen);}
    java.util.concurrent.CompletableFuture<Boolean> finale(UUID id,long gen){return givers.finale(id,gen);}
    java.util.concurrent.CompletableFuture<Boolean> ironhearth(UUID id,long gen){return givers.ironhearth(id,gen);}
    java.util.concurrent.CompletableFuture<Boolean> sunfang(UUID id,long gen){return givers.sunfang(id,gen);}
    java.util.concurrent.CompletableFuture<Boolean> upperPassage(UUID id,long gen,int floor){
        if(route==null || floor<5 || floor>7)return java.util.concurrent.CompletableFuture.completedFuture(false);
        return givers.admitted(id,gen,floor);
    }

    Valthera.Waystone waystone(){return rules.waystone();}

    boolean inCity(Player player){
        return WORLD.equals(player.getWorld().getName()) && rules.inCity(point(player.getLocation()));
    }
    boolean resetAggro(Entity entity,Location location){
        if(upperWorld(location.getWorld()))return forbidden(entity,location);
        return !arena.owns(entity) && rules.resetAggro(point(location));
    }
    boolean forbidden(Entity entity,Location at){
        if(arenaOf(entity).owns(entity))return !arenaOf(entity).inside(at);
        if(upperWorld(at.getWorld())){
            var host=hosts.get(entity.getUniqueId());
            if(host==null || host.entity!=entity)return true;
            if(host.miniSector==null)return upperZone(at.getWorld(),point(at))==null;
            var roster=upper(at.getWorld());
            var boundary=roster.territory(point(at));
            return boundary==null || !boundary.mob().equals(roster.lairs().get(-host.miniSector-1).mob());
        }
        return arena.owns(entity)?!arena.inside(at):rules.protectedArea(point(at));
    }
    boolean arenaDenied(Player p,Entity entity){
        if(raid.owns(entity) || raid.insideTeam(p))return !raid.owns(entity) || !raid.insideTeam(p);
        if(!tracked(entity))return false;
        if(p.getWorld()!=entity.getWorld())return true;
        int slot=hosts.get(entity.getUniqueId()).binding;
        if(slot!=0 && !canFight(p,slot))return true;
        if(arenaOf(entity).owns(entity))return !arenaOf(entity).member(p) || !arenaOf(entity).inside(entity.getLocation());
        if(upperWorld(entity.getWorld()))return !eligible(p) || forbidden(entity,entity.getLocation())
                || !sameHabitat(p.getLocation(),entity.getLocation());
        if(arena.owns(entity))return !arena.member(p);
        if(fieldDenied(p,entity))return true;
        var domain=rules.territory(point(p.getLocation()));
        if(domain!=rules.territory(point(entity.getLocation())))return true;
        var host=hosts.get(entity.getUniqueId());
        if(host.miniSector==null ? domain!=null : domain==null ||
                !domain.mob().equals(rules.lairs().get(-host.miniSector-1).mob()))return true;
        return arena.inside(p.getLocation())
                || rules.resetAggro(point(p.getLocation())) || rules.resetAggro(point(entity.getLocation()));
    }
    private void think() {
        raid.tick();
        for(var a:frontierArenas.values())try{a.tick();}
        catch(RuntimeException ex){
            combat.plugin.getLogger().log(Level.SEVERE,"Upper Guardian trial suspended",ex);
            a.reset();
        }
        if(forge!=null)try{forge.tick();}
        catch(RuntimeException ex){
            combat.plugin.getLogger().log(Level.SEVERE,"Iron Colossus trial suspended",ex);
            forge.reset();
        }
        if(grove!=null)try{grove.tick();}
        catch(RuntimeException ex){
            combat.plugin.getLogger().log(Level.SEVERE,"Warden trial suspended",ex);
            grove.reset();
        }
        try { arena.tick(); }
        catch(RuntimeException ex) {
            combat.plugin.getLogger().log(Level.SEVERE,"Guardian trial suspended",ex);
            arena.reset();
        }
        if (hosts.isEmpty()) return;
        boolean blocked=combat.plugin.getDatabaseManager().requiresReconciliation();
        ticks++;
        for (var host:List.copyOf(hosts.values())) {
            if (blocked || !host.entity.isValid() || host.entity.isDead()
                    || !(WORLD.equals(host.entity.getWorld().getName()) || upperWorld(host.entity.getWorld()))
                    || forbidden(host.entity,host.entity.getLocation())) {
                retire(host.entity);
                continue;
            }
            if(host.agent==null)continue;
            try { host.agent.tick(ticks); }
            catch (RuntimeException error) {
                combat.plugin.getLogger().log(Level.SEVERE,"Valthera retiring "+host.entity.getUniqueId(),error);
                retire(host.entity);
            }
        }
    }

    boolean rally(Husk source,double radius,boolean apply,boolean ward) {
        boolean found=false;
        for (Host host:hosts.values()) {
            var ally=host.entity;
            if (ally==source || ally.isDead() || !ally.isValid() || ally.getWorld()!=source.getWorld()
                    || ally.getLocation().distanceSquared(source.getLocation())>radius*radius
                    || rules.protectedArea(point(ally.getLocation())) || !source.hasLineOfSight(ally)) continue;
            found=true;
            if (!apply) break;
            if (ward) skills.valtheraWard(ally);
            else host.agent.howl(ticks);
        }
        return found;
    }

    private static Point point(Location at) { return new Point(at.getX(),at.getZ()); }
    CombatHits.Policy effectPolicy(Life life) {
        Player player=Bukkit.getPlayer(life.id());
        if (!eligible(player) || !skills.isAdmitted(life) || !life.session().equals(combat.key(player))
                || !player.getWorld().getUID().equals(life.world()) || player.isDead()
                || combat.plugin.getDatabaseManager().requiresReconciliation())
            return new CombatHits.Policy(false,true,false,false,false);
        return combat.policy(player,null);
    }
    boolean forestWorld(World w){return forest!=null && w!=null && Sylvaris.WORLD.equals(w.getName());}
    private boolean mineWorld(World w){return mines!=null && w!=null && Khazrund.WORLD.equals(w.getName());}
    private UpperHunts upper(World w){
        return mineWorld(w)?mines:forestWorld(w)?forest:w==null || route==null?null:route.world(w.getName());
    }
    List<Valthera.Giver> mapResidents(World w){
        if(WORLD.equals(w.getName()))return rules.residents();
        var roster=upper(w);
        return roster==null?List.of():roster.givers();
    }
    boolean upperWorld(World w){return upper(w)!=null;}
    private HuntingAtlas.Zone upperZone(World world,Point point){
        return upper(world).zone(point);
    }
    ValtheraBehaviour behaviour(World host,String id){
        if(host==null || !MobModels.permits(host.getName(),id,id))
            throw new IllegalArgumentException("Non-native encounter "+id);
        if(WORLD.equals(host.getName()))return rules.behaviour(id);
        var roster=upper(host);
        if(roster==null || !(roster.roaming(id) || roster.mini(id)))
            throw new IllegalArgumentException("Inactive encounter "+id);
        return roster.style(id);
    }
    boolean sameHabitat(Location a,Location b){
        if(a.getWorld()!=b.getWorld())return false;
        return upperWorld(a.getWorld()) && upper(a.getWorld()).sameHabitat(point(a),point(b));
    }
    private void verifyForest(List<Player> players){
        var live=new HashSet<Life>();
        for(var p:players){
            var life=skills.admittedLife(p);
            var row=combat.data(p);
            if(life==null || !skills.isAdmitted(life) || row==null || !row.hasPlayerClass() || !row.isTutorialCompleted()
                    || !life.world().equals(p.getWorld().getUID()))continue;
            live.add(life);
            long gen=row.generation();
            if(rights.containsKey(life) || !checking.add(life))continue;
            var roster=upper(p.getWorld());
            (roster instanceof Frontier f?givers.admitted(life.id(),gen,f.floor()):
                    mineWorld(p.getWorld())?ironhearth(life.id(),gen):passage(life.id(),gen)).whenComplete((ok,error)->Bukkit.getScheduler().runTask(combat.plugin,()->{
                checking.remove(life);
                if(!skills.isAdmitted(life) || error!=null)return;
                if(!life.equals(skills.admittedLife(p)) || !p.getWorld().getUID().equals(life.world()))return;
                var current=combat.data(p);
                if(current==null || current.generation()!=gen || gen<=0)return;
                rights.put(life,Boolean.TRUE.equals(ok)?gen:-1L);
                if(!Boolean.TRUE.equals(ok) || !skills.travelReady(p,life,p.getWorld().getName()))return;
                var guide=huntGuide(p);
                if(guide==null)return;
                var at=p.getLocation();
                var message=guide.arrival(p.getWorld().getName(),gen,current.getLevel(),at.getX(),at.getY(),at.getZ());
                if(message!=null)p.sendMessage(message);
            }));
        }
        rights.keySet().retainAll(live);
    }
    private boolean eligible(Player player) {
        if(player!=null && upperWorld(player.getWorld())){
            Life life=skills.admittedLife(player);
            var row=combat.data(player);
            return life!=null && row!=null && row.generation()>0 && Objects.equals(rights.get(life),row.generation())
                    && life.world().equals(player.getWorld().getUID()) && player.isOnline() && !player.isDead()
                    && player.getGameMode()==GameMode.SURVIVAL && skills.isAdmitted(life)
                    && !combat.plugin.getResourceManager().isCustodyPending(life.id())
                    && upper(player.getWorld()).habitat(point(player.getLocation()));
        }
        return player!=null && player.isOnline() && !player.isDead()
                && player.getGameMode()==GameMode.SURVIVAL && WORLD.equals(player.getWorld().getName())
                && skills.ready(player) && !combat.plugin.getResourceManager().isCustodyPending(player.getUniqueId())
                && !rules.resetAggro(point(player.getLocation())) && !rules.inArena(point(player.getLocation()));
    }

    private HuntParticipation.Actor contributor(Player p,Life life){
        if(life==null || !eligible(p) || !life.equals(skills.admittedLife(p)) || inTrial(p))return null;
        var row=combat.data(p);
        if(row==null || row.generation()<=0 || !life.session().equals(combat.key(p)))return null;
        var seat=new PartyManager.Seat(life.session(),row.generation());
        var team=skills.party.manager.roster(seat);
        return team==null || team.members().size()<2?null:new HuntParticipation.Actor(team,life,seat);
    }
    private boolean inField(Location pos,Location target){
        var world=pos.getWorld();
        if(world==null || world!=target.getWorld())return false;
        var roster=upper(world);
        if(roster==null && !WORLD.equals(world.getName()))return false;
        return HuntShare.withinGround(roster==null?rules.atlas():roster.atlas(),point(pos),point(target),
                pos.distanceSquared(target),activeShare);
    }
    void assist(Cast cast,UUID target,double gain){
        if(!activeShare || cast==null || !(gain>0) || !Double.isFinite(gain))return;
        var healer=Bukkit.getPlayer(cast.life().id());
        var ally=Bukkit.getPlayer(target);
        var h=contributor(healer,cast.life());
        if(h==null || h.seat().generation()!=cast.actor().characterGeneration() || ally==null
                || skills.party.supportLink(cast.life(),ally)==null)return;
        var a=contributor(ally,skills.admittedLife(ally));
        if(!h.together(a))return;
        var from=healer.getLocation();
        var to=ally.getLocation();
        for(var host:hosts.values()){
            if(host.participation==null || host.entity.getWorld()!=from.getWorld())continue;
            var at=host.entity.getLocation();
            if(inField(from,at) && inField(to,at))host.participation.aid(h,a,gain,Bukkit.getCurrentTick());
        }
    }
    private void contribution(Host host,Life life,long generation,double hp){
        if(host==null || !(hp>0) || !Double.isFinite(hp))return;
        var actor=Bukkit.getPlayer(life.id());
        var proof=contributor(actor,life);
        if(proof==null || proof.seat().generation()!=generation || !inField(actor.getLocation(),host.entity.getLocation()))return;
        if(host.participation==null)host.participation=new HuntParticipation();
        host.participation.strike(proof,hp,Bukkit.getCurrentTick());
    }
    void intercept(com.ashenrealms.rpg.combat.CombatHits.Protection event){
        if(!activeShare)return;
        var primary=event.primary();
        var split=event.redirected();
        var host=hosts.get(primary.sourceId());
        if(host==null || !primary.sourceId().equals(split.sourceId()) || !primary.castId().equals(split.castId())
                || !primary.landed() || !split.landed() || !"legacy_BOND".equals(split.skillId())
                || !event.protector().uuid().equals(split.targetId()) || !event.ally().uuid().equals(primary.targetId()))return;
        var player=Bukkit.getPlayer(split.targetId());
        var ally=Bukkit.getPlayer(primary.targetId());
        if(player==null || ally==null || !event.protector().equals(combat.key(player)) || !event.ally().equals(combat.key(ally)))return;
        var life=skills.admittedLife(player);
        if(life!=null && skills.party.supportLink(life,ally)!=null)
            contribution(host,life,combat.data(player).generation(),split.appliedHp());
    }
    void describeHuntParty(Player p,PartyManager.Seat actor,PartyManager.Roster team){
        var pos=p.getLocation();
        var roster=upper(pos.getWorld());
        var atlas=roster==null?rules.atlas():roster.atlas();
        var here=point(pos);
        var label=HuntReadiness.location(atlas,here,activeShare);
        if(label==null){
            p.sendMessage("§eBạn đang ngoài bãi chia XP. Dùng /ashen hunt để đi tiếp đến tâm bãi.");
            return;
        }
        if(!eligible(p) || inTrial(p) || combat.safe(p)){
            p.sendMessage("§eChưa thể kiểm tra đội tại đây. Cần ở chế độ Sinh tồn ngoài khu an toàn và sân thử.");
            return;
        }
        int level=combat.data(p).getLevel();
        p.sendMessage("§6Đội săn · "+label+" §7· Nếu bạn kết liễu tại đây");
        for(var seat:team.members()){
            if(actor.equals(seat))continue;
            Player ally=skills.party.resolve(seat);
            if(ally==null || !p.canSee(ally) || !ally.canSee(p))continue;
            String status;
            if(ally.getWorld()!=pos.getWorld())status="§eKhác thế giới";
            else if(!eligible(ally) || inTrial(ally) || combat.safe(ally) || !combat.data(ally).isTutorialCompleted())
                status="§eChưa sẵn sàng săn";
            else {
                var at=ally.getLocation();
                status=HuntReadiness.status(atlas,point(at),here,at.distanceSquared(pos),level,
                        combat.data(ally).getLevel(),activeShare);
            }
            p.sendMessage("§f"+ally.getName()+" · "+status);
        }
        HuntReadiness.notes(activeShare).forEach(p::sendMessage);
    }

    private List<HuntShare.Member> companions(Cast cast,Location point,Host host){
        if(cast==null || cast.actor().characterGeneration()<=0 || !skills.isAdmitted(cast.life()))return List.of();
        var owner=new PartyManager.Seat(cast.life().session(),cast.actor().characterGeneration());
        var team=skills.party.manager.roster(owner);
        if(team==null || team.members().size()<2)return List.of();
        var killer=Bukkit.getPlayer(owner.id());
        if(!eligible(killer) || !inField(killer.getLocation(),point))return List.of();
        var result=new ArrayList<HuntShare.Member>();
        var actors=new HashMap<UUID,HuntParticipation.Actor>();
        HuntParticipation.Actor leader=null;
        if(activeShare){
            leader=contributor(killer,cast.life());
            if(leader==null || host==null || host.participation==null)return List.of();
            actors.put(owner.id(),leader);
        }
        for(var seat:team.members()){
            if(seat.equals(owner))continue;
            var player=Bukkit.getPlayer(seat.id());
            if(!eligible(player) || host!=null && host.binding!=0 && !canFight(player,host.binding)
                    || player.getWorld()!=point.getWorld() || !seat.session().equals(combat.key(player))
                    || !killer.canSee(player) || !player.canSee(killer) || combat.safe(player) || inTrial(player)
                    || !inField(player.getLocation(),point))continue;
            var row=combat.data(player);
            if(row!=null && row.generation()==seat.generation() && row.hasPlayerClass() && row.isTutorialCompleted()
                    && HuntShare.nearby(cast.actor().level(),row.getLevel(),player.getLocation().distanceSquared(point))){
                if(activeShare){
                    var actor=contributor(player,skills.admittedLife(player));
                    if(actor==null)continue;
                    actors.put(seat.id(),actor);
                }
                result.add(new HuntShare.Member(seat.id(),seat.generation(),row.getLevel()));
            }
        }
        if(activeShare){
            var finisher=leader;
            int tick=Bukkit.getCurrentTick();
            result.removeIf(m->!host.participation.earned(finisher,actors.get(m.id()),actors.values(),tick));
        }
        return List.copyOf(result);
    }
    private ValtheraDeaths.Source source(Cast cast) {
        if (cast==null || !skills.isAdmitted(cast.life())) return null;
        Player player=Bukkit.getPlayer(cast.life().id());
        if ((!eligible(player) && !inTrial(player)) || !cast.life().session().equals(combat.key(player))) return null;
        var data=combat.data(player);
        if (data==null || !data.hasRace() || data.generation()!=cast.actor().characterGeneration()) return null;
        return new ValtheraDeaths.Source(cast.life(),data.generation(),cast.actor().level());
    }

    void publish(LivingEntity mob, HitReport hit, Cast cast, boolean lethal, Runnable write) {
        UUID id=mob.getUniqueId();
        if(hunt.tracking(id) && hit.appliedHp()>0){
            boolean valid=cast!=null && hit.landed() && !hit.parried() && id.equals(hit.targetId())
                    && cast.life().id().equals(hit.sourceId()) && cast.id().equals(hit.castId())
                    && cast.skill().id().equals(hit.skillId());
            var actor=valid?source(cast):null;
            hunt.damage(id,actor==null?null:actor.life(),actor==null?0:actor.generation(),hit.appliedHp());
        }
        if (!tracked(mob) || cast==null || hit.targetKind()==TargetKind.PLAYER || hit.parried()
                || !hit.landed() || !Double.isFinite(hit.appliedHp()) || hit.appliedHp()<=0
                || !id.equals(hit.targetId()) || !cast.life().id().equals(hit.sourceId())
                || !cast.id().equals(hit.castId()) || !cast.skill().id().equals(hit.skillId())
                || !(WORLD.equals(mob.getWorld().getName()) || upperWorld(mob.getWorld())) || forbidden(mob,mob.getLocation())
                || lethal && !deaths.begin(id,mob.getWorld().getUID(),source(cast))) {
            write.run();
            return;
        }
        if(!lethal){
            var a=arenaOf(mob);
            write.run();
            if(a.owns(mob))a.damage(id,source(cast),hit.appliedHp());
            else if(activeShare && source(cast)!=null)contribution(hosts.get(id),cast.life(),cast.actor().characterGeneration(),hit.appliedHp());
            return;
        }
        boolean wrote=false;
        try {
            write.run();
            wrote=true;
        } finally {
            boolean dead=mob.isDead() && mob.getHealth()<=0;
            var claim=deaths.finish(id,mob.getWorld().getUID(),dead,wrote ? source(cast) : null);
            var defeated=dead?hosts.remove(id):null;
            var logger=combat.plugin.getLogger();
            var trial=arenaOf(mob);
            if (trial.owns(mob)) {
                if(dead)trial.end(id,claim,cast,loot,hit.appliedHp());
            } else claim.ifPresent(kill -> {
                var peers=companions(cast,mob.getLocation(),defeated);
                var audience=skills.huntAudience(cast.life(),peers);
                loot.settleWithShares(kill,hunt.finish(kill),peers).whenComplete((paid,error)->{
                    if(error!=null)logger.log(Level.SEVERE,"[Valthera] Reconcile kill "+kill,error);
                    else {
                        logger.info("[Valthera] "+kill+" "+paid.finisher());
                        skills.reportHunt(audience,kill,paid);
                    }
                });
            });
            if(dead)hunt.retire(id);
        }
    }

    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void suppressNativeDrops(EntityDeathEvent event) {
        if (!tracked(event.getEntity())) return;
        event.getDrops().clear();
        event.setDroppedExp(0);
    }

    @EventHandler(priority=EventPriority.MONITOR)
    public void died(EntityDeathEvent event) {
        if (tracked(event.getEntity())) deaths.observe(event.getEntity().getUniqueId(),event::isCancelled);
    }

    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void transform(EntityTransformEvent event) {
        if (tracked(event.getEntity())) event.setCancelled(true);
    }

    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void target(EntityTargetLivingEntityEvent event) {
        if (tracked(event.getEntity()) && event.getTarget()!=null
                && (!(event.getTarget() instanceof Player player) ||
                !(arenaOf(event.getEntity()).owns(event.getEntity())?arenaOf(event.getEntity()).member(player):eligible(player))
                || hosts.get(event.getEntity().getUniqueId()).binding!=0 && arenaDenied(player,event.getEntity())
                || fieldDenied(player,event.getEntity()))) event.setCancelled(true);
    }

    private record Permit(Life life,long generation,int floor){}
    private final Set<Permit> loading=new HashSet<>();

    private int huntFloor(World world){
        if(WORLD.equals(world.getName()))return 1;
        var roster=upper(world);
        return roster==null?0:roster.quests().floor();
    }

    private Permit permit(Player player){
        var life=skills.admittedLife(player);
        var row=combat.data(player);
        int floor=huntFloor(player.getWorld());
        return life==null || row==null || row.generation()<1 || floor==0 ||
                !life.world().equals(player.getWorld().getUID()) ? null : new Permit(life,row.generation(),floor);
    }

    private boolean canFight(Player player,int slot){
        var ref=permit(player);
        return ref!=null && !combat.plugin.getDatabaseManager().requiresReconciliation()
                && slot>=1 && slot<=4;
    }

    void huntKeys(Player player,int action){
        if(!HuntKeyBoard.walletAction(action)){
            player.sendMessage("§eSân mini-boss đã mở. Guardian cần bước 4 của /ashen quest. Không trừ mảnh.");return;
        }
        var ref=permit(player);
        if(ref==null){player.sendMessage("§eHãy đến tầng muốn săn rồi dùng /ashen hunt keys.");return;}
        if(loading.contains(ref)){player.sendMessage("§eĐang kiểm tra mảnh. Hãy chờ một chút.");return;}
        readKeys(player,ref,action);
    }

    String bossName(int floor,int slot){
        String id=BossFragments.mob(floor,slot);
        if(floor==1)return rules.registry().get(id).name();
        if(forest==null)return id.substring(id.indexOf('_')+1).replace('_',' ');
        return forest.book.require(com.ashenrealms.rpg.world.TowerPortal.FLOORS.get(floor-1),id).mob().name();
    }

    private void readKeys(Player player,Permit ref,int action){
        loading.add(ref);
        BossFragments.request(combat.plugin.getDatabaseManager(),ref.life().id(),ref.generation(),ref.floor(),action)
            .whenComplete((view,error)->Bukkit.getScheduler().runTask(combat.plugin,()->{
                loading.remove(ref);
                if(!player.isOnline() || !ref.equals(permit(player)))return;
                if(error!=null){
                    combat.plugin.getLogger().log(Level.WARNING,"Challenge receipt unavailable",error);
                    player.sendMessage("§cChưa xác nhận được giao dịch. Kiểm tra ví trước khi tiếp tục.");
                    return;
                }
                if(!view.notice().isEmpty())player.sendMessage(view.notice());
                HuntKeyBoard.lines(view,i->bossName(view.floor(),i),false).forEach(player::sendMessage);
                var arena=guardianArena(player);
                if(arena!=null){
                    var seat=new PartyManager.Seat(ref.life().session(),ref.generation());
                    arena.checkKey(seat).whenComplete((ok,failure)->Bukkit.getScheduler().runTask(combat.plugin,()->{
                        if(player.isOnline() && ref.equals(permit(player)))
                            player.sendMessage(HuntKeyBoard.quest(failure==null?ok:null));
                    }));
                }
            }));
    }

    private void pulse() {
        if(combat.dawnwatchEnabled()){
            World hub=Bukkit.getWorld(com.ashenrealms.rpg.world.TowerPortal.HUB);
            if(hub!=null)givers.refresh(hub,combat.plugin.getDatabaseManager().requiresReconciliation()
                    ?List.of():hub.getPlayers().stream().map(Player::getLocation).toList());
        }
        if(forest!=null){
            var groups=new LinkedHashMap<World,List<Player>>();
            for(String name:huntingWorlds){
                var w=Bukkit.getWorld(name);
                if(w!=null)groups.put(w,combat.managed(w) && !combat.plugin.getDatabaseManager().requiresReconciliation()
                        ?w.getPlayers():List.of());
            }
            verifyForest(groups.values().stream().flatMap(List::stream).toList());
            groups.forEach(this::pulseWorld);
        }
        World world=Bukkit.getWorld(WORLD);
        List<Player> players=world==null ? List.of() : world.getPlayers();
        pulseWorld(world,players);
    }
    private void pulseWorld(World world,List<Player> players){
        if(world==null)return;
        var roster=upper(world);
        int floor=huntFloor(world);
        var viewers=new ArrayList<Viewer>(players.size());
        var visitors=new ArrayList<Visitor>(players.size());
        for(Player p:players){
            var at=p.getLocation();
            var v=new Viewer(point(at),at.getY(),eligible(p));
            viewers.add(v);
            var area=roster==null?rules.territory(v.point()):roster.territory(v.point());
            visitors.add(new Visitor(v,area==null?null:area.mob(),Set.of()));
        }
        // Presence and spawn must see exactly the same permissions, even during a DB callback.
        var audience=new HashMap<Integer,List<Viewer>>();
        for(var site:roster==null?rules.lairs():roster.lairs()){
            int slot=BossFragments.index(floor,site.mob());
            audience.put(slot,visitors.stream().map(v->v.forBoss(floor,site.mob())).toList());
        }
        int now=Bukkit.getCurrentTick();
        for (Host host:List.copyOf(hosts.values())) {
            var entity=host.entity;
            if(entity.getWorld()!=world)continue;
            if(arenaOf(entity).owns(entity))continue;
            var at=point(entity.getLocation());
            if (!entity.isValid() || entity.isDead() || entity.getWorld()!=world || forbidden(entity,entity.getLocation())
                    || host.presence.expired(now,rules,at,host.binding==0?viewers:audience.getOrDefault(host.binding,List.of()))) retire(entity);
        }
        if (world==null || combat.plugin.getDatabaseManager().requiresReconciliation()) return;
        givers.refresh(world,players.stream().map(Player::getLocation).toList());
        spawnLairs(world,viewers,audience);
        spawnHunts(world,viewers);
    }

    private void spawnHunts(World world,List<Viewer> viewers) {
        if(!(WORLD.equals(world.getName()) || upperWorld(world)) || combat.plugin.getDatabaseManager().requiresReconciliation())return;
        var admitted=viewers.stream().filter(Viewer::admitted).map(Viewer::point).toList();
        for(var origin:rules.anchors(admitted,random,upperWorld(world)?p->upperZone(world,p):rules::zone))attempt(world,origin,viewers);
    }

    private Host miniHost(World w,int sector){
        return hosts.values().stream().filter(h->h.entity.getWorld()==w && Objects.equals(h.miniSector,sector)).findFirst().orElse(null);
    }
    private boolean miniReady(World w,int sector){
        return lairs.remaining(w,sector,upper(w))==0 && miniHost(w,sector)==null;
    }
    Map<String,Camp> camps(Player player){
        var w=player.getWorld();
        var roster=upper(w);
        if(roster==null && !WORLD.equals(w.getName()))return Map.of();
        var result=new HashMap<String,Camp>();
        var sites=roster==null?rules.lairs():roster.lairs();
        for(var site:sites){
            int sector=roster==null?rules.sector(site.center()):-sites.indexOf(site)-1;
            var host=miniHost(w,sector);
            if(host!=null && (!host.entity.isValid() || host.entity.isDead()))continue;
            long remaining=host!=null?0:lairs.remaining(w,sector,roster);
            var access=Access.OPEN;
            if(remaining>=0)result.put(site.mob(),new Camp(
                    host!=null,remaining,site.y(),(rules.minDistance()+rules.maxDistance())/2,access));
        }
        return Map.copyOf(result);
    }
    private void spawnLairs(World w,List<Viewer> viewers,Map<Integer,List<Viewer>> audience){
        var roster=upper(w);
        boolean syl=roster!=null;
        if(viewers.isEmpty() || (!syl && !WORLD.equals(w.getName())) || combat.plugin.getDatabaseManager().requiresReconciliation())return;
        for(var lair:syl?roster.lairs():rules.lairs()){
            int sector=syl?-roster.lairs().indexOf(lair)-1:rules.sector(lair.center());
            if(!miniReady(w,sector))continue;
            int slot=BossFragments.index(huntFloor(w),lair.mob());
            var admitted=audience.get(slot);
            var site=(syl?lairs.upperSite(w,roster,lair,admitted):lairs.site(w,lair,admitted)).orElse(null);
            if(site==null || !rules.hasCapacity(nearby(w,point(site),viewers),worldCount(w)))continue;
            spawnHost(site,syl?roster.book().require(w.getName(),lair.mob()).mob():rules.registry().get(lair.mob()),sector);
        }
    }
    private int worldCount(World world){
        int count=0;
        for(Host h:hosts.values())if(h.entity.getWorld()==world)count++;
        return count;
    }
    // A menu snapshot taken on the main thread. No location of individual mobs is exposed.
    com.ashenrealms.rpg.gui.HuntDirectory.Activity activity(Player p){
        if(!eligible(p) || combat.plugin.getDatabaseManager().requiresReconciliation())return null;
        return activityAt(p.getLocation());
    }
    private com.ashenrealms.rpg.gui.HuntDirectory.Activity activityAt(Location pos){
        var world=pos.getWorld();
        var center=point(pos);
        if((upperWorld(world)?upperZone(world,center):rules.zone(center))==null)return null;
        int count=nearby(world,center,List.of(new Viewer(center,pos.getY(),true)));
        return com.ashenrealms.rpg.gui.HuntDirectory.Activity.snapshot(world.getName(),center,count,worldCount(world),rules);
    }
    private int nearby(World world,Point point,List<Viewer> viewers){
        int nearby=0;
        for(var other:viewers){
            Point viewer=other.point();
            if(viewer.distance(point)>rules.maxDistance())continue;
            int count=0;
            for(Host h:hosts.values())
                if(h.entity.getWorld()==world && point(h.entity.getLocation()).distance(viewer)<=rules.maxDistance())count++;
            nearby=Math.max(nearby,count);
        }
        return nearby;
    }
    private void attempt(World world, Point origin, List<Viewer> viewers) {
        var zone=upperWorld(world)?upperZone(world,origin):rules.zone(origin);
        if(zone==null || !rules.hasCapacity(0,worldCount(world)))return;
        huntColumns(origin,rules.minDistance(),rules.maxDistance(),random,point->{
            int x=(int)Math.floor(point.x()),z=(int)Math.floor(point.z());
            if(!world.isChunkLoaded(x>>4,z>>4)
                    || (upperWorld(world)?upperZone(world,point):rules.zone(point))!=zone
                    || viewers.stream().anyMatch(v->v.point().distance(point)<rules.minDistance()))return false;
            return rollHunt(world,origin,point,viewers);
        });
    }
    // Retry geometry only. The first valid column consumes the pulse even on a failed density roll.
    static void huntColumns(Point origin,int near,int far,RandomGenerator rng,java.util.function.Predicate<Point> consumed){
        for(int i=0;i<8;i++){
            double angle=rng.nextDouble(Math.PI*2);
            double distance=Math.sqrt(rng.nextDouble((double)near*near,(double)far*far));
            int x=(int)Math.floor(origin.x()+Math.cos(angle)*distance);
            int z=(int)Math.floor(origin.z()+Math.sin(angle)*distance);
            Point point=new Point(x+.5,z+.5);
            double actual=origin.distance(point);
            if(actual>=near && actual<=far && consumed.test(point))return;
        }
    }
    private boolean rollHunt(World world,Point origin,Point point,List<Viewer> viewers){
        int x=(int)Math.floor(point.x()),z=(int)Math.floor(point.z());
        var anchor=viewers.stream().filter(v->v.admitted() && v.point().equals(origin)).findFirst().orElse(null);
        if(anchor==null)return true;
        int y=huntHeight(anchor.y(),feet->{
            if(feet<=world.getMinHeight() || feet>=world.getMaxHeight())return false;
            var support=world.getBlockAt(x,feet-1,z).getType();
            return support.isOccluding() && support!=Material.MAGMA_BLOCK && ValtheraHost.openAtFeet(world.getBlockAt(x,feet,z));
        });
        // A low ceiling rejects this column, never select the roof instead.
        if(y==Integer.MIN_VALUE || y+1>=world.getMaxHeight() || !world.getBlockAt(x,y+1,z).isEmpty())return false;
        int nearby=nearby(world,point,viewers);
        if (random.nextInt(100)>=rules.densityPercent(nearby)) return true;
        int total=worldCount(world);
        if(!rules.hasCapacity(nearby,total))return true;
        Valthera.Mob mob;
        boolean high=upperWorld(world);
        if(high){
            var zone=upperZone(world,point);
            if(zone==null || zone!=upperZone(world,origin))return true;
            mob=upper(world).book().require(world.getName(),zone.roll(random)).mob();
        }else{
            mob=rules.spawn(new Valthera.SpawnSite(origin,point,nearby,total,0),random).orElse(null);
            if(mob==null || !rules.playable(mob.id()))return true;
        }
        spawnHost(new Location(world,point.x(),y,point.z()),mob,high?0:rules.sector(point));
        return true;
    }
    // Only inspect the loaded column near the player. Never fall back to a roof above an occupied floor.
    static int huntHeight(double y,java.util.function.IntPredicate openFloor){
        if(!Double.isFinite(y) || y< -30000000 || y>30000000)return Integer.MIN_VALUE;
        int lower=(int)Math.floor(y),upper=lower+1;
        while(y-lower<=8 || upper-y<=8){
            int at=y-lower<=upper-y?lower--:upper++;
            if(openFloor.test(at))return at;
        }
        return Integer.MIN_VALUE;
    }
    private void spawnHost(Location at,Valthera.Mob mob,int sector){
        World world=at.getWorld();
        Point point=point(at);
        boolean syl=upperWorld(world);
        var shape=syl?upper(world).book().require(world.getName(),mob.id()).clearance():rules.clearance(mob.id());
        if (!ValtheraHost.fits(at,shape) || !world.getNearbyLivingEntities(at,shape.radius()+.85).isEmpty()) return;
        int level=syl?upper(world).level(mob,point,random):rules.levelAt(mob,point,random);
        var atlas=syl?upper(world).atlas():rules.atlas();
        var nativeRow=syl?upper(world).book().require(world.getName(),mob.id()).mob():rules.registry().get(mob.id());
        mob=atlas.huntStats(nativeRow,level);
        Husk entity=ValtheraHost.spawnHunt(combat.plugin,at,mob,level);
        if (!entity.isValid() || entity.isDead()) return;
        try {
            skills.bindHost(entity,mob.hp());
            var agent=new ValtheraAgent(this,combat,skills,rules,mob,level,entity,
                    !syl && rules.atlas().terrainV4() && (mob.tier()==Tier.NORMAL || mob.tier()==Tier.ELITE));
            deaths.add(new ValtheraDeaths.Encounter(entity.getUniqueId(),world.getUID(),mob.id(),level));
            if(givers.heritageEnabled && Heritage.PREY.equals(mob.id()))hunt.track(entity.getUniqueId(),mob.hp());
            var host=new Host(entity,level,agent);
            hosts.put(entity.getUniqueId(),host);
            if (mob.tier()==Tier.MINI_BOSS) {
                host.miniSector=sector;
                host.binding=BossFragments.index(huntFloor(world),mob.id());
                if(syl)lairs.markUpper(world,upper(world),upper(world).lairs().get(-sector-1));
                else lairs.mark(world,sector);
            }
        } catch (RuntimeException failure) {
            retire(entity);
            throw failure;
        }
    }

    private void retire(Mob entity) {
        hunt.retire(entity.getUniqueId());
        hosts.remove(entity.getUniqueId());
        deaths.retire(entity.getUniqueId());
        if (entity.isValid() && !entity.isDead()) entity.remove();
    }

    @Override public void close() {
        raid.close();
        sanctuary.close();
        if(givers.heritageEnabled)combat.plugin.getResourceManager().unregisterListener(hunt);
        rights.clear();
        checking.clear();
        if (timer!=null) timer.cancel();
        if (combatTimer!=null) combatTimer.cancel();
        HandlerList.unregisterAll(this);
        givers.close();
        frontierArenas.values().forEach(GuardianArena::close);
        if(forge!=null)forge.close();
        if(grove!=null)grove.close();
        arena.close();
        for (var host:List.copyOf(hosts.values())) retire(host.entity);
    }
}
