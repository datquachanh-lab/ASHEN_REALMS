package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.StatType;
import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.event.HandlerList;
import org.bukkit.event.Listener;
import org.bukkit.scheduler.BukkitTask;

import java.io.File;
import java.util.List;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.Collections;
import java.util.Map;
import java.util.Objects;
import java.util.function.Predicate;
import java.util.function.ToLongFunction;
import com.ashenrealms.rpg.stats.DamageInput;
import java.util.Set;
import java.util.UUID;

/** Owns the S4 registration and the single main-thread pump. */
public final class PaperCombat implements AutoCloseable {
    private static final Set<String> LEGACY_TOWER_WORLDS = Set.of("floor_01_valthera", "floor_02_sylvaris",
            "floor_03_khaz_drumm", "floor_04_drakthar", "floor_05_fenrir", "floor_06_noctharis",
            "floor_07_aurelion", "world_eternal_nexus");
    public enum DestinationDecision { ALLOW, DENY, UNKNOWN }
    public interface Extensions {
        default boolean parry(SessionKey victim) { return false; }
        default SessionKey bond(SessionKey victim) { return null; }
        default DamageInput.Element fireElement(SessionKey target) {
            return new DamageInput.Element(0, 0);
        }
        default void durability(SessionKey player) {}
        default boolean duel(Player a, Player b) { return false; }
        /** Providers with region geometry can authorize a destination in their own arena. */
        default DestinationDecision arenaDestination(Player player, Location to) { return DestinationDecision.UNKNOWN; }
        default boolean arena(Player player) { return player.getScoreboardTags().contains("ashen.arena"); }
        default boolean safe(Player player) { return player.getScoreboardTags().contains("ashen.safe"); }
    }
    volatile PaperSkills skills;
    volatile PaperHudBridge hud;
    final AshenRPG plugin;
    final CombatMailbox mailbox = new CombatMailbox();
    final CombatLife life;
    final DeathPenaltyListener death;
    private final CombatDamageListener damage;
    final YamlConfiguration config;
    final SanctuaryResolver<Location> sanctuary;
    private final com.ashenrealms.rpg.stats.StatChangeListener observer;
    private final List<Listener> handlers;
    private final BukkitTask timer;
    private final Contributions extensions;

    /** Legacy base first; registration handles own only their contribution. */
    public static final class Contributions implements Extensions {
        private Extensions base=new Extensions() {};
        private final ToLongFunction<SessionKey> deathIds;
        private final ArrayList<Extensions> extras=new ArrayList<>();
        private record Delivery(long id,Set<Extensions> providers) {}
        private final Map<SessionKey,Delivery> lastDeath=new HashMap<>();
        private final Predicate<SessionKey> validRecipient;
        public Contributions(ToLongFunction<SessionKey> deathIds) { this(deathIds,key -> true); }
        public Contributions(ToLongFunction<SessionKey> deathIds,Predicate<SessionKey> validRecipient) {
            this.deathIds=deathIds; this.validRecipient=validRecipient;
        }
        public void base(Extensions value) { base=Objects.requireNonNull(value); }
        public AutoCloseable register(Extensions value) {
            Objects.requireNonNull(value);
            if (value==base || extras.stream().anyMatch(p -> p==value)) throw new IllegalArgumentException("Already registered");
            extras.add(value);
            return new AutoCloseable() {
                boolean active=true;
                public void close() { if (active) { extras.removeIf(p -> p==value); active=false; } }
            };
        }
        private List<Extensions> providers() {
            var result=new ArrayList<Extensions>(); result.add(base);
            for (var extra:extras) if (extra!=base) result.add(extra);
            return result;
        }
        public boolean parry(SessionKey key) { return providers().stream().anyMatch(p -> p.parry(key)); }
        public SessionKey bond(SessionKey key) {
            for (var p:providers()) { var recipient=p.bond(key); if (recipient!=null && !recipient.equals(key) && validRecipient.test(recipient)) return recipient; }
            return null;
        }
        public DamageInput.Element fireElement(SessionKey target) {
            double bonus=0,resistance=0;
            for (var p:providers()) { var e=p.fireElement(target); bonus+=e.bonus(); resistance+=e.resistance(); }
            return new DamageInput.Element(bonus,resistance);
        }
        public void durability(SessionKey key) {
            long id=deathIds.applyAsLong(key);
            Delivery delivery=id==0?null:lastDeath.compute(key,(k,old) -> old!=null && old.id()==id?old:
                    new Delivery(id,Collections.newSetFromMap(new IdentityHashMap<>())));
            for (var p:providers()) if (delivery==null || delivery.providers().add(p)) p.durability(key);
        }
        public boolean duel(Player a,Player b) { return providers().stream().anyMatch(p -> p.duel(a,b)); }
        boolean permitsBlink(Player player, Location to) {
            if (player.getWorld() != to.getWorld()) return false;
            return permitsArenaBlink(arena(player), providers().stream().map(p -> p.arenaDestination(player,to)).toList());
        }
        static boolean permitsArenaBlink(boolean inArena, List<DestinationDecision> decisions) {
            return !decisions.contains(DestinationDecision.DENY)
                    && (!inArena || decisions.contains(DestinationDecision.ALLOW));
        }
        public boolean arena(Player a) { return providers().stream().anyMatch(p -> p.arena(a)); }
        public boolean safe(Player a) { return providers().stream().anyMatch(p -> p.safe(a)); }
        void quit(SessionKey key) { lastDeath.remove(key); }
        void clear() { extras.clear(); lastDeath.clear(); base=new Extensions() {}; }
    }

    public PaperCombat(AshenRPG plugin) {
        this.plugin = plugin;
        var characters = plugin.getCharacterManager();
        life = new CombatLife(characters.sessions(), plugin.getResourceManager(), CombatClock.system());
        extensions=new Contributions(life::deathId,life::alive);
        File file = new File(plugin.getDataFolder(), "combat.yml");
        config = file.isFile() ? YamlConfiguration.loadConfiguration(file) : new YamlConfiguration();
        sanctuary = new SanctuaryResolver<>(this::floorSpawn, () -> {
            World world = plugin.getServer().getWorld("world_nexus");
            return world == null ? null : world.getSpawnLocation();
        }, () -> plugin.getServer().getWorlds().getFirst().getSpawnLocation(), plugin.getLogger()::warning);
        death = new DeathPenaltyListener(this);
        damage = new CombatDamageListener(this);
        handlers = List.of(death, damage, new DodgeListener(this));
        handlers.forEach(listener -> plugin.getServer().getPluginManager().registerEvents(listener, plugin));
        var baselineObserver = new CombatStatListener(characters.sessions(), plugin.getStatManager(), plugin.getResourceManager(),
                mailbox, plugin::isEnabled, id -> {
                    Player player = plugin.getServer().getPlayer(id);
                    return player != null && player.isOnline();
                });
        observer = (id, previous, next) -> {
            // The installed skill observer also synchronizes resource maxima, fenced by life generation.
            if (skills == null) baselineObserver.onStatsRecalculated(id, previous, next);
        };
        plugin.getStatManager().registerListener(observer);
        timer = plugin.getServer().getScheduler().runTaskTimer(plugin, () -> {
            mailbox.drain();
            life.tick();
            for (Player player : plugin.getServer().getOnlinePlayers()) {
                if (player.isOnGround()) life.grounded(key(player));
            }
            if (skills == null && hud != null) {
                hud.pump(org.bukkit.Bukkit.getCurrentTick());
            }
        }, 1L, 1L);
    }

    public void setExtensions(Extensions extensions) { this.extensions.base(extensions); }
    public AutoCloseable registerExtension(Extensions extension) { return extensions.register(extension); }
    boolean permitsBlink(Player player, Location to) { return extensions.permitsBlink(player,to); }
    public Extensions extensions() { return extensions; }
    public CombatLife life() { return life; }
    public CombatHits hits() { return damage.pipeline(); }
    public void dispatch(Runnable action) { mailbox.post(action); }
    public boolean dawnwatchEnabled() {
        return skills != null && skills.hasDawnwatch()
                && plugin.getConfig().getBoolean("progression.nexus-dawnwatch-gate", false);
    }

    public List<String> suggestMarket(Player player,String[] args,boolean auction){
        if(!org.bukkit.Bukkit.isPrimaryThread() || !dawnwatchEnabled()
                || !player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_PROFILE))return List.of();
        return auction?MarketSuggestions.auction(args):skills.trade.suggest(player,args);
    }
    public void auction(Player player,String[] args){
        if(dawnwatchEnabled())skills.auction.command(player,args);
        else player.sendMessage("§eChợ chưa mở.");
    }
    public void trade(Player player,String[] args){
        if(dawnwatchEnabled())skills.trade.command(player,args);
        else player.sendMessage("§eGiao dịch chưa mở.");
    }
    public void effects(Player player,String[] args){
        var current=skills;
        if(current==null || !current.ready(player)) {
            player.sendMessage("§eChờ nhân vật vào game.");
            return;
        }
        player.sendMessage(current.effects.command(key(player),args));
    }
    public void guild(Player player,String[] args){
        if(dawnwatchEnabled())skills.guild.command(player,args);
    }
    public void party(Player player,String[] args){
        if(dawnwatchEnabled())skills.party.command(player,args);
    }
    public void reputation(Player player){
        if(dawnwatchEnabled())skills.reputation(player);
    }
    public void quest(Player player){
        if(dawnwatchEnabled())skills.quest(player,false);
    }
    public void questGuide(Player player){
        if(dawnwatchEnabled())skills.quest(player,true);
    }
    public void relics(Player player,int floor){
        if(dawnwatchEnabled())skills.relics(player,floor);
    }
    public void questRewards(Player player,int floor){
        if(dawnwatchEnabled())skills.questRewards(player,floor);
    }
    public void huntParty(Player player){
        if(dawnwatchEnabled())skills.huntParty(player);
    }
    public void huntKeys(Player p,int action){
        if(dawnwatchEnabled())skills.huntKeys(p,action);
    }
    public void huntWallet(Player player){
        if(dawnwatchEnabled())skills.huntWallet(player);
    }
    public void huntHistory(Player player){
        if(dawnwatchEnabled())skills.huntHistory(player);
    }
    public void guardianReceipts(Player player,java.util.UUID encounter){
        if(dawnwatchEnabled())skills.guardianReceipts(player,encounter);
    }
    public void guideEndless(Player player){
        if(dawnwatchEnabled())skills.guideEndless(player);
    }
    public void joinGuardian(Player player){
        if(dawnwatchEnabled())skills.joinGuardian(player);
    }
    public void huntMaterial(Player player,String id){
        if(dawnwatchEnabled())skills.huntMaterial(player,id);
    }
    public void hunt(Player player,com.ashenrealms.rpg.gui.HuntDirectory guide,int slot){
        if(dawnwatchEnabled())skills.hunt(player,guide,slot);
    }
    public void pointTower(Player player,com.ashenrealms.rpg.gui.TowerDirectory.Gate gate){
        if(dawnwatchEnabled())skills.pointTower(player,gate);
    }
    public void localMap(Player player,String target){
        if(dawnwatchEnabled())skills.localMap(player,target);
    }
    public void towerDirectory(Player player){
        towerDirectory(player,null);
    }
    public void towerDirectory(Player player,String destination){
        if(dawnwatchEnabled())skills.towerDirectory(player,destination);
    }
    public void enterDawnwatch(Player player) {
        if (dawnwatchEnabled()) skills.enterDawnwatch(player);
    }

    public boolean trainingGateEnabled() {
        return skills != null && plugin.getConfig().getBoolean("progression.valthera-training", false)
                && plugin.getConfig().getBoolean("progression.nexus-training-gate", false);
    }

    public void enterTraining(Player player) {
        if (trainingGateEnabled()) skills.enterTraining(player);
    }

    PracticePad trainingPad() {
        Location spawn = floorSpawn(config.getConfigurationSection("valthera-training-spawn"),
                name -> plugin.getServer().getWorld(name));
        return spawn != null && managed(spawn.getWorld()) ? PracticePad.capture(spawn) : null;
    }

    /** The profile remains readable after training and with skills disabled. */
    public void readingProfile(Player player) {
        var bridge = hud;
        if (bridge != null && player.isOnline() && !player.isDead())
            bridge.actionBar().readingProfile(key(player), player.getWorld().getUID());
    }

    public String trainingHint(Player player) {
        return skills == null ? null : skills.trainingHint(player);
    }
    public void joined(SessionKey key) { life.enter(key); }
    public com.ashenrealms.rpg.skills.SkillPorts.Life skillJoin(Player p,SessionKey key) {
        return skills==null?null:skills.startLoad(p,key);
    }
    public boolean skillLifeCurrent(com.ashenrealms.rpg.skills.SkillPorts.Life captured) {
        return skills==null?captured==null:skills.current(captured);
    }
    boolean joinCurrent(SessionKey key,com.ashenrealms.rpg.skills.SkillPorts.Life ticket) {
        return life.current(key) && (skills==null ? ticket==null
                : ticket!=null && key.equals(ticket.session()) && skills.loading(ticket));
    }
    void checkTowerReturn(Player player,SessionKey key,CharacterData row,java.util.function.Consumer<Boolean> resume,Runnable deny){
        var route=com.ashenrealms.rpg.world.TowerPortal.entryFor(player.getWorld().getName());
        if(!dawnwatchEnabled() || route==null){resume.accept(true);return;}
        var world=player.getWorld();
        skills.savedAccess(key,row,route).whenComplete((allowed,error)->dispatch(()->{
            if(!life.current(key) || !player.isOnline() || plugin.getServer().getPlayer(key.uuid())!=player)return;
            if(error!=null || allowed==null || world!=player.getWorld() || !dawnwatchEnabled()
                    || plugin.getDatabaseManager().requiresReconciliation()
                    || row!=null && row.generation()!=plugin.getCharacterManager().generation(key.uuid())){
                if(error!=null)plugin.getLogger().log(java.util.logging.Level.WARNING,"Tower return "+key.uuid(),error);
                deny.run();
                return;
            }
            resume.accept(allowed);
        }));
    }
    Location nexusLanding(World origin){
        return towerRecovery(origin)?skills.sanctuary(origin,false):null;
    }
    boolean returnToNexus(Player player){
        if(!dawnwatchEnabled() || player.isDead())return false;
        var target=skills.sanctuary(player.getWorld(),false);
        if(target==null || !com.ashenrealms.rpg.world.TowerPortal.HUB.equals(target.getWorld().getName())
                || !sanctuaryTravel(player,target) || player.getWorld()!=target.getWorld()
                || player.getLocation().distanceSquared(target)>.01)return false;
        player.sendMessage("§eNhân vật chưa có quyền ở tầng đã lưu. Bạn đã trở về Nexus.");
        return true;
    }
    boolean finishSkillJoin(Player player,SessionKey key,com.ashenrealms.rpg.skills.SkillPorts.Life ticket,boolean showHud) {
        return joinCurrent(key,ticket) && (skills==null || skills.finishLoad(player,key,ticket,showHud));
    }
    public void quit(SessionKey key) {
        if(hud!=null) hud.onLifePendingDeath(key);
        if(skills!=null) skills.quit(key);
        death.quit(key);
        life.quit(key); extensions.quit(key);
    }

    SessionKey key(Player player) {
        UUID id = player.getUniqueId();
        return new SessionKey(id, plugin.getCharacterManager().sessions().currentEpoch(id));
    }

    CharacterData data(Player player) {
        return plugin.getCharacterManager().getCached(player.getUniqueId()).orElse(null);
    }

    double incomingDefense(UUID id) {
        return incomingDefense(stat(id,StatType.DEF),skills!=null && skills.sealed());
    }
    static double incomingDefense(double defense,boolean seal){
        return seal && defense>0 ? defense*1.05 : defense;
    }
    double stat(UUID id, StatType type) {
        return plugin.getStatManager().getStats(id).map(s -> s.getFinal(type)).orElse(0.0);
    }

    boolean debugTelemetry() {
        return config.getBoolean("debug-telemetry", false);
    }

    boolean managed(World world) {
        var configured=config.getStringList("combat-worlds");
        return managedWorld(world.getName(),configured,dawnwatchEnabled());
    }

    static boolean managedWorld(String name, List<String> configured) {
        return managedWorld(name,configured,false);
    }

    static boolean managedWorld(String name,List<String> configured,boolean towerActive){
        if(name.equals("world_nexus"))return true;
        if(!configured.isEmpty())return configured.contains(name);
        if(!towerActive)return LEGACY_TOWER_WORLDS.contains(name);
        return name.equals("world_eternal_nexus") || com.ashenrealms.rpg.world.TowerPortal.FLOORS.contains(name);
    }

    boolean safe(Player p) { return p.getWorld().getName().equals("world_nexus") || extensions.safe(p); }

    CombatHits.Policy policy(Player victim, Entity source) {
        Player attacker = source instanceof Player p ? p : null;
        CharacterData target = data(victim);
        boolean rejected = safe(victim) || skills!=null && skills.raidDenied(victim,source) || victim.isInvulnerable() || victim.hasMetadata("NPC")
                || target == null || !target.hasRace() || (source != null && source.hasMetadata("NPC"));
        boolean exempt = safe(victim) || extensions.arena(victim);
        if (attacker != null) {
            CharacterData from = data(attacker);
            boolean duel = extensions.duel(attacker, victim);
            var team = victim.getScoreboard().getEntryTeam(victim.getName());
            boolean allies = (team != null && team.hasEntry(attacker.getName()) && !team.allowFriendlyFire())
                    || (from != null && target != null && from.getGuildId() != null && from.getGuildId().equals(target.getGuildId()));
            rejected |= safe(attacker) || from == null || !from.hasRace() || (allies && !duel);
            exempt = safe(victim) || duel || (extensions.arena(attacker) && extensions.arena(victim));
        }
        var policy = new CombatHits.Policy(managed(victim.getWorld()), rejected, attacker != null,
                config.getBoolean("pvp-enabled", false), exempt);
        if (skills == null || attacker == null || attacker == victim || !policy.managed() || rejected) return policy;
        return policy.isolateGuardian(skills.guardianParty(skills.admittedLife(attacker)) != null,
                skills.guardianParty(skills.admittedLife(victim)) != null);
    }

    private Location floorSpawn(int floor) {
        ConfigurationSection s = config.getConfigurationSection("sanctuary-spawns.floor_" + floor);
        return floorSpawn(s, name -> plugin.getServer().getWorld(name));
    }

    static Location floorSpawn(ConfigurationSection s, java.util.function.Function<String, World> worlds) {
        if (s == null || !s.isString("world")) return null;
        for (String axis : List.of("x", "y", "z")) {
            if (!(s.get(axis) instanceof Number n) || !Double.isFinite(n.doubleValue())) return null;
        }
        World w = worlds.apply(s.getString("world"));
        if (w == null) return null;
        double y = s.getDouble("y");
        if (y < w.getMinHeight() || y >= w.getMaxHeight()) return null;
        return new Location(w, s.getDouble("x"), y, s.getDouble("z"));
    }

    boolean towerRecovery(World world){
        return dawnwatchEnabled() && (com.ashenrealms.rpg.world.TowerPortal.gated(world.getName())
                || com.ashenrealms.rpg.world.TowerPortal.HUB.equals(world.getName()));
    }
    Location recoveryPoint(Player player,CharacterData row){
        var world=player.getWorld();
        if(towerRecovery(world)){
            boolean trained=row!=null && row.hasRace() && row.hasPlayerClass() && row.isTutorialCompleted();
            return skills.sanctuary(world,trained);
        }
        return sanctuary.resolve(row.getCurrentFloor());
    }

    public void aliveJoin(Player player, SessionKey key) {
        completeAliveJoin(player, key);
    }

    public boolean completeAliveJoin(Player player, SessionKey key) {
        if (!life.current(key) || player.isDead() || !plugin.getResourceManager().hasActiveEntry(key.uuid())) {
            return false;
        }
        if (plugin.getResourceManager().getCurrent(key.uuid(), com.ashenrealms.rpg.resources.ResourceType.HP) <= 0) {
            var data = data(player);
            var point=data==null?null:recoveryPoint(player,data);
            if (point==null || !sanctuaryTravel(player,point)) {
                return false;
            }
            death.restore(key);
        }
        return life.alive(key)
                && plugin.getResourceManager().getCurrent(key.uuid(), com.ashenrealms.rpg.resources.ResourceType.HP) > 0;
    }

    private boolean sanctuaryTravel(Player player,Location target){
        return dawnwatchEnabled()?skills.cross(player,target):player.teleport(target);
    }

    public void notifyHudReady(com.ashenrealms.rpg.skills.SkillPorts.Life skillLife) {
        if (hud != null && skillLife != null) {
            hud.onLifeReady(skillLife);
        }
    }

    @Override public void close() {
        if (hud != null) hud.close();
        life.close();
        extensions.clear();
        mailbox.close();
        timer.cancel();
        plugin.getStatManager().unregisterListener(observer);
        handlers.forEach(HandlerList::unregisterAll);
    }
}
