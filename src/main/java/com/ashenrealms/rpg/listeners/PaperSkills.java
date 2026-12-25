package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.gui.MapNavigation;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.gui.NexusWalk;
import com.ashenrealms.rpg.gui.ForgeSources;
import com.ashenrealms.rpg.gui.TowerDirectory;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.resources.PassiveRecovery;
import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.stats.*;
import org.bukkit.*;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.Route;
import org.bukkit.attribute.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.player.*;
import org.bukkit.event.block.Action;
import org.bukkit.inventory.*;
import org.bukkit.scheduler.BukkitTask;
import java.util.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

public final class PaperSkills implements Listener,AutoCloseable {
    private record Profile(String race,String profession,long generation) {}
    private record Contact(UUID caster,UUID target) {}
    private record Receipt(CombatSkillBridge.Ownership owner,HitReport.ImpactId key,int tick) {}
    private final PaperCombat combat;
    final PaperParty party;
    final PaperGuild guild;
    final PaperTrade trade;
    final PaperAuction auction;
    private final PaperDirectory directory;
    public String displayPlaceholder(OfflinePlayer viewer,String field){
        return directory.cache.read(viewer,field,System.nanoTime());
    }
    private final StatConfig stats;
    private final ClassModifierRegistry classes;
    private final SkillCatalog catalog;
    private final TrainingGate gate = new TrainingGate();
    private final ValtheraTraining training;
    private final TrainingHud trainingHud = new TrainingHud();
    private final HuntMessages rewards = new HuntMessages();
    private PaperValthera valthera;
    private final RecoveryPulses recovery;
    private final SkillLives sessions=new SkillLives();
    private final PaperSkillScene scene;
    private final CombatSkillBridge bridge;
    private final SkillHotbar layout;
    private final PaperCastInput input=new PaperCastInput();
    private final PaperHotbar items;
    private final SkillInventoryListener inventory;
    private final NamespacedKey speedKey;
    private final Map<UUID,UUID> issuances=new HashMap<>();
    // Mark only temporary icons whose tooltips we hid. No ItemStack snapshot or slot restore.
    private final Map<UUID,SkillHotbar.Binding[]> coveredIcons=new HashMap<>();
    private final Set<UUID> panelOpened=new HashSet<>();
    private final Map<UUID,Profile> synced=new HashMap<>();
    private final Set<UUID> awaitingWorldLoad=new HashSet<>();
    private final Set<UUID> admitted=new HashSet<>(),syncing=new HashSet<>(),publishingMob=new HashSet<>();
    private final Map<Contact,Receipt> receipts=new HashMap<>();
    private final Map<UUID,List<HitReport.ImpactId>> earlyBasic=new HashMap<>();
    private final CastCue cues;
    final EnemyCues enemyCues;
    final EffectPreferences effects=new EffectPreferences();
    private final Map<UUID,Cast> recent=new HashMap<>();
    private final Map<UUID,CombatClock.Deadline> tutorialCd=new HashMap<>();
    private final StatChangeListener observer;
    private final List<Runnable> detach=new ArrayList<>();
    private AutoCloseable extension;
    private BukkitTask timer;
    private boolean open;
    private final RpgHunger hunger;
    private PaperSkills(PaperCombat combat,SkillCatalog catalog,StatConfig stats,ClassModifierRegistry classes) {
        cues=new CastCue(combat.plugin,this);
        enemyCues=new EnemyCues(combat.plugin,p->effects.mode(combat.key(p)).enemies());
        this.combat=combat;this.catalog=catalog;this.stats=stats;this.classes=classes;layout=new SkillHotbar(catalog);
        party=new PaperParty(combat,this);
        guild=new PaperGuild(combat,this);
        trade=new PaperTrade(combat,this);
        auction=new PaperAuction(combat,this);
        directory=new PaperDirectory(combat,this);
        training = combat.plugin.getConfig().getBoolean("progression.valthera-training", false)
                ? new ValtheraTraining() : null;
        scene=new PaperSkillScene(combat,sessions.current);items=new PaperHotbar(combat.plugin);
        inventory=new SkillInventoryListener(items::marked,items::generated);speedKey=new NamespacedKey(combat.plugin,"skill_movement");
        bridge=new CombatSkillBridge(catalog,combat.life,combat.hits(),combat.plugin.getResourceManager(),scene.registry,scene);
        hunger=new RpgHunger(combat::managed);
        recovery = combat.plugin.getConfig().getBoolean("progression.passive-recovery", true)
                ? new RecoveryPulses(combat.plugin.getResourceManager(), combat.life) : null;
        if (recovery != null) bridge.observeRecovery(recovery::note);
        observer=(id,previous,snapshot)-> {
            Life captured=sessions.current.get(id);
            sessions.post(combat.mailbox,captured,()->{
                Player player=online(captured);
                if(player!=null && combat.plugin.getStatManager().isSnapshotForSession(id,captured.session().sessionEpoch(),snapshot)) {
                    combat.plugin.getResourceManager().syncMaxResources(id,snapshot);
                    refresh(player);
                    if(combat.hud!=null) combat.hud.flushHealthAfterMaxChange(player,captured);
                }
            });
        };
    }
    public static PaperSkills open(PaperCombat combat,SkillCatalog catalog,StatConfig stats,ClassModifierRegistry classes) {
        PaperSkillScene.main();var s=new PaperSkills(combat,catalog,stats,classes);
        try {
            s.extension=combat.registerExtension(new PaperCombat.Extensions(){
                public boolean arena(Player p) { return false; }
                public boolean safe(Player p) {
                    if(s.valthera==null)return false;
                    return s.combat.dawnwatchEnabled()?!s.valthera.raid.insideTeam(p) && s.valthera.sanctuary.protectedAt(p.getLocation(),false)
                            :s.valthera.inCity(p);
                }
                public SessionKey bond(SessionKey key) {
                    return s.bridge.casts().executor().redirect(key.uuid(),1,false).map(SkillExecutor.Redirect::warden)
                            .map(s.sessions.current::get).map(Life::session).orElse(null);
                }
            });
            s.detach.add(combat.hits().observe(s::afterHit));
            s.detach.add(combat.hits().observeProtection(event->{
                if(!s.open || s.valthera==null)return;
                var roster=s.guardianParty(s.sessions.current.get(event.protector().uuid()));
                if(roster!=null)roster.protection(event);
                else s.valthera.intercept(event);
            }));
            if (s.training != null || s.recovery != null) s.detach.add(combat.life.observeDodge(key -> {
                Life life = s.sessions.current.get(key.uuid());
                if (life != null && life.session().equals(key)) {
                    if (s.recovery != null) s.recovery.note(life, PassiveRecovery.Event.DODGED);
                    s.train(life, ValtheraTraining.Step.DODGE);
                }
            }));
            s.detach.add(combat.life.observeRetirement((key,death)->{
                if(death) s.endLife(key);
            }));
            combat.plugin.getStatManager().registerListener(s.observer);
            var pm=combat.plugin.getServer().getPluginManager();
            pm.registerEvents(s.hunger,combat.plugin);
            pm.registerEvents(s.inventory,combat.plugin);pm.registerEvents(s,combat.plugin);
            if (combat.plugin.getConfig().getBoolean("progression.valthera-encounters", false))
                s.valthera = PaperValthera.open(combat, s);
            s.timer=Bukkit.getScheduler().runTaskTimer(combat.plugin,s::tick,1,1);
            combat.skills=s;s.open=true;return s;
        } catch(RuntimeException ex) { s.close();throw ex; }
    }
    Life join(Player player,SessionKey key) {
        if(!open || !combat.life.current(key))return null;
        Life prior=sessions.current.get(key.uuid());
        if(prior!=null && prior.session().equals(key) && prior.world().equals(player.getWorld().getUID()))return prior;
        if(prior!=null)retire(prior,prior.session().equals(key));
        Life l=sessions.begin(key,player.getWorld().getUID());issuances.put(key.uuid(),UUID.randomUUID());return l;
    }
    Life startLoad(Player p,SessionKey key) {
        return sessions.startLoad(join(p,key));
    }
    boolean loading(Life ticket) {
        return open && sessions.loadTarget(ticket)!=null;
    }
    boolean finishLoad(Player player,SessionKey key,Life ticket,boolean showHud) {
        Life live=sessions.loadTarget(ticket);
        if(live==null || !live.session().equals(key) || player!=online(live) || !resourcesReady(live)
                || !sessions.finishLoad(ticket,live)) return false;
        return publish(live,showHud);
    }
    private boolean resourcesReady(Life live) {
        var resources=combat.plugin.getResourceManager();
        return !resources.isCustodyPending(live.id()) && resources.hasActiveEntry(live.id());
    }
    private boolean publish(Life live,boolean showHud) {
        if(live==null || !sessions.valid(live))return false;
        Player p=online(live);
        var resources=combat.plugin.getResourceManager();
        if(!SkillLives.canPublish(sessions.loading(live),resources.isCustodyPending(live.id()),
                resources.hasActiveEntry(live.id()),p!=null))return false;
        awaitingWorldLoad.remove(live.id());
        if(admitted.add(live.id())) {
            var row=combat.data(p);
            if(row!=null && row.generation()>0 && live.session().sessionEpoch()>0)
                party.manager.admit(new PartyManager.Seat(live.session(),row.generation()));
            refresh(p);
            if(training!=null && combat.dawnwatchEnabled() && TowerPortal.HUB.equals(p.getWorld().getName())
                    && row!=null && row.hasRace() && !row.hasPlayerClass() && p.hasPermission("ashenrpg.profile"))
                newcomer(p,live,row);
            if (recovery != null) recover(live, p);
            if(showHud && isAdmitted(live)) combat.notifyHudReady(live);
        }
        return isAdmitted(live);
    }
    private Player online(Life l) {
        if(!open || !sessions.valid(l) || !combat.plugin.isEnabled() || !combat.life.alive(l.session()))return null;
        Player p=Bukkit.getPlayer(l.id());return p!=null && p.isOnline() && !p.isDead() && p.getWorld().getUID().equals(l.world())?p:null;
    }
    CombatSkillBridge bridge() { return bridge; }
    public void attachWeaponPowerBridge(WeaponPowerBridge weaponPowerBridge) {
        bridge.casts().setWeaponPowerBridge(weaponPowerBridge);
    }
    String measureWeapon(Player p, CharacterData data, WeaponPowerBridge bridge) {
        Life life = sessions.current.get(p.getUniqueId());
        if (life == null || !ready(p) || !data.hasRace()) return "NOT_READY";
        var result = bridge.resolve(actor(p, data), null);
        return result.state() + "/" + result.weaponPower();
    }
    PaperHotbar hotbar() { return items; }
    Collection<Life> activeLives() { return List.copyOf(sessions.current.values()); }
    boolean isAdmitted(Life life) { return life!=null && open && admitted.contains(life.id()) && sessions.valid(life); }
    boolean current(Life life) { return open && sessions.valid(life); }
    boolean ready(Player p) {
        return admitted.contains(p.getUniqueId()) && online(sessions.current.get(p.getUniqueId()))==p
                && combat.plugin.sessionAccess(p).getAsBoolean();
    }
    Life valtheraTarget(Player p, Mob mob) {
        Life life=sessions.current.get(p.getUniqueId());
        return isAdmitted(life) && online(life)==p && combat.life.alive(life.session())
                && !scene.concealed(life.id(),mob) ? life : null;
    }
    boolean valtheraInterrupted(UUID mob) { return immobilized(mob); }

    void idleHost(Mob mob,int cadence){
        if(valthera==null || !mob.isValid() || mob.isDead() || !valthera.tracked(mob))return;
        var id=mob.getUniqueId();
        var target=scene.trackedMob(id);
        if(target==null || publishingMob.contains(id) || !target.worldId().equals(mob.getWorld().getUID().toString()))return;
        if(!MobEntityHealth.idle(scene.registry,target,Bukkit.getCurrentTick(),cadence))return;
        publishHealth(mob,id,scene.hostDisplay(target),publishingMob,scene::publishing);
        var hp=scene.registry.snapshot(target).orElseThrow();
        if(hp.hp()==hp.maxHp())valthera.fullyRecovered(mob);
    }
    com.ashenrealms.rpg.world.valthera.Warbear bindWarbear(UUID id) {
        return scene.registry.bindWarbear(scene.trackedMob(id));
    }
    com.ashenrealms.rpg.world.valthera.Executioner bindExecutioner(UUID id) {
        return scene.registry.bindExecutioner(scene.trackedMob(id));
    }
    com.ashenrealms.rpg.world.valthera.Colossus bindColossus(UUID id) {
        return scene.registry.bindColossus(scene.trackedMob(id));
    }
    com.ashenrealms.rpg.world.valthera.Warhound bindWarhound(UUID id) {
        return scene.registry.bindWarhound(scene.trackedMob(id));
    }
    Life admittedLife(Player player){
        return ready(player)?sessions.current.get(player.getUniqueId()):null;
    }
    boolean fieldSupport(Player p,Life life){
        return valthera!=null && isAdmitted(life) && online(life)==p && combat.life.alive(life.session())
                && resourcesReady(life) && combat.managed(p.getWorld()) && !combat.safe(p)
                && (p.getGameMode()==GameMode.SURVIVAL || p.getGameMode()==GameMode.ADVENTURE)
                && !valthera.guardianArea(p) && !combat.extensions().arena(p);
    }
    void huntSupport(Cast cast,UUID target,double gain){
        if(open && valthera!=null){
            valthera.raid.support(cast,target,gain);
            valthera.assist(cast,target,gain);
        }
    }
    GuardianArena guardianParty(Life life){
        return valthera==null || life==null?null:valthera.party(life);
    }
    List<Life> trailViewers(Life caster) {
        var fight=guardianParty(caster);
        return fight==null?party.fieldAllies(caster)
                :fight.present().stream().map(m->m.life()).filter(l->!l.id().equals(caster.id())).toList();
    }
    UUID trailLink(Life caster,Life viewer) {
        if(!isAdmitted(caster) || !isAdmitted(viewer) || !resourcesReady(caster) || !resourcesReady(viewer))return null;
        return scene.encounter(caster,viewer.id());
    }
    void joinAetherion(Player player){
        if(valthera!=null)valthera.raid.join(player);
    }
    boolean endlessActive(){
        var season=valthera==null?null:valthera.season();
        return season!=null && season.active(com.ashenrealms.rpg.world.valthera.EternalCouncil.Ending.MORTAL_FREEDOM);
    }
    boolean canReportStage(Player player,Life life){
        var row=combat.data(player);
        var arena=valthera==null?null:valthera.guardianArena(player);
        return life!=null && endlessActive() && combat.dawnwatchEnabled() && guardianParty(life)==null
                && (arena==null || !arena.signed(player.getUniqueId()))
                && row!=null && row.getLevel()>=50 && player.getGameMode()==GameMode.SURVIVAL
                && TowerPortal.place(player.getWorld().getName())!=null
                && travelReady(player,life,player.getWorld().getName());
    }
    void checkPartyStage(PartyReadiness.Request request,
            java.util.function.BiConsumer<com.ashenrealms.rpg.world.valthera.EndlessTower.Stage,Throwable> reply){
        valthera.endlessStage(request.seat().id(),request.seat().generation()).whenComplete((step,error)->
                sessions.post(combat.mailbox,request.life(),()->reply.accept(step,error)));
    }
    GuardianArena readinessArena(Player player,Life life){
        if(life==null || valthera==null || !combat.dawnwatchEnabled() || guardianParty(life)!=null
                || player.getGameMode()!=GameMode.SURVIVAL || !travelReady(player,life,player.getWorld().getName())
                || valthera.huntGuide(player)==null)return null;
        var arena=valthera.guardianArena(player);
        return arena!=null && arena.signed(player.getUniqueId())?null:arena;
    }
    void checkPartyKey(GuardianArena arena,PartyReadiness.Request request,java.util.function.BiConsumer<Boolean,Throwable> reply){
        arena.checkKey(request.seat()).whenComplete((ok,error)->
                sessions.post(combat.mailbox,request.life(),()->reply.accept(ok,error)));
    }
    boolean raidDenied(Player p,Entity source){
        return valthera!=null && valthera.raid.insideTeam(p) && !valthera.raid.owns(source);
    }
    void bindRaid(Mob boss,com.ashenrealms.rpg.world.valthera.AetherionTrial trial,AetherionFight fight,
                  java.util.function.LongSupplier tick){
        bindHost(boss,Math.toIntExact(Math.round(trial.hp())));
        scene.registry.bindAetherion(scene.trackedMob(boss.getUniqueId()),trial,()->fight.positions().keySet(),tick);
    }
    void retireRaid(UUID id){scene.retireMob(id);}
    boolean arenaDenied(Player p,Entity entity){
        return valthera!=null && valthera.arenaDenied(p,entity);
    }
    com.ashenrealms.rpg.world.valthera.FallenGuardian bindGuardian(UUID id,int size) {
        return scene.registry.bindGuardian(scene.trackedMob(id),size);
    }
    CombatSkillBridge valtheraBridge() { return bridge; }
    void valtheraWard(Mob ally) {
        if (scene.target(ally.getUniqueId()) instanceof CombatTarget.NonPlayerTarget t)
            scene.registry.warBanner(t);
    }
    boolean marked(ItemStack stack) { return items.marked(stack); }
    private Profile profile(CharacterData d) {
        return new Profile(d!=null && d.hasRace()?d.getRace().getId():null,d!=null && d.hasPlayerClass()?d.getPlayerClass().getId():null,d==null?0:d.generation());
    }
    private SkillHotbar.Binding binding(Player p,Profile profile,int slot) {
        UUID id=p.getUniqueId();
        var binding=layout.binding(id,issuances.get(id),profile.race,profile.profession,slot);
        return binding==null?null:new SkillHotbar.Binding(id,slot,binding.skill(),binding.issuance(),profile.generation);
    }
    void rebind(Player p) {
        synced.remove(p.getUniqueId());
        refresh(p);
    }

    String heldSkill(Player p, ItemStack stack) {
        var weapons = combat.plugin.getWeapons();
        if (p.getInventory().getHeldItemSlot()==0 && weapons!=null && weapons.basicReady(p)) {
            var b=binding(p,profile(combat.data(p)),0);
            if (b!=null) return b.skill();
        }
        return items.skillIdOf(stack);
    }

    private void refresh(Player p) {
        if(!ready(p))return;
        Profile profile=profile(combat.data(p));UUID id=p.getUniqueId();
        List<SkillHotbar.Binding> plan=new ArrayList<>(7);
        for(int i=0;i<7;i++)plan.add(binding(p,profile,i));
        boolean checkCover=panelOpened.remove(id);
        if(!profile.equals(synced.get(id)) && syncing.add(id)) {
            try {
                var weapons = combat.plugin.getWeapons();
                if (items.sync(p, plan, null, weapons==null ? null : weapons.pinned(p))) {
                    synced.put(id, profile);
                    checkCover=true;
                    train(sessions.current.get(id), ValtheraTraining.Step.INTRO);
                }
            } finally { syncing.remove(id); }
        }
        if(checkCover && p.getOpenInventory().getTopInventory().getHolder()
                instanceof com.ashenrealms.rpg.gui.AshenGuiHolder holder && holder.coversInventory(p)) {
            applyCover(p,plan);
        }
        syncSlotCooldowns(p,plan);
        speed(p,profile.race==null?"":profile.race,TargetKind.PLAYER,Math.max(combat.life.slowRatio(combat.key(p)),
                bridge.casts().executor().strongestSlow(id)));
    }
    private void syncSlotCooldowns(Player p,List<SkillHotbar.Binding> plan) {
        Life life=sessions.current.get(p.getUniqueId());
        if(life==null)return;
        long now=combat.life.clock.monotonicNanos();
        items.syncCooldowns(p,plan,b-> {
            if("tutorial_blade".equals(b.skill())) {
                return RemainingTime.nanos(tutorialCd.get(p.getUniqueId()),now);
            }
            return bridge.casts().peekCooldownView(life.session(),b.skill(),b.index()+1,now).activeSkillRemainingNanos();
        });
    }
    private void speed(LivingEntity e,String race,TargetKind kind,double slow) {
        UUID id=e.getUniqueId();Life l=sessions.current.get(id);
        double ratio=MovementSpeedResolver.ratio(race,bridge.casts().executor().effects().strongest(id,"blink-speed")>0,
                l!=null && bridge.casts().aiming(l.session()),kind,slow);
        setSpeed(e,ratio);
    }
    private void setSpeed(LivingEntity e,double ratio) {
        applySpeed(e.getAttribute(Attribute.MOVEMENT_SPEED),speedKey,ratio);
    }
    static void applySpeed(AttributeInstance a,NamespacedKey speedKey,double ratio) {
        if(a==null)return;
        var old=a.getModifier(speedKey);
        if(old!=null && old.getAmount()==ratio-1 && ratio!=1)return;
        if(old!=null)a.removeModifier(speedKey);
        if(ratio!=1)a.addTransientModifier(new AttributeModifier(speedKey,ratio-1,AttributeModifier.Operation.MULTIPLY_SCALAR_1));
    }
    @EventHandler(priority=EventPriority.HIGHEST)
    public void spellRelease(EntitySpellCastEvent event) {
        if (!open) return;
        Spellcaster caster=event.getEntity();
        World world=caster.getWorld();
        if (!combat.managed(world)) return;
        var target=scene.trackedMob(caster.getUniqueId());
        if (event.getSpell()==Spellcaster.Spell.SUMMON_VEX && scene.summons.waiting(target)
                && scene.summoning(target,false)
                && scene.summons.release(target,Bukkit.getCurrentTick(),event::isCancelled)) {
            event.setCancelled(true);
        } else if (!event.isCancelled() && stunnedAtRelease(scene.registry,target,world.getUID())) {
            event.setCancelled(true);
        }
    }

    @EventHandler
    public void finishSummons(com.destroystokyo.paper.event.server.ServerTickEndEvent end) {
        if (open) scene.summons.finish(Bukkit.getCurrentTick(), target -> scene.summoning(target,true));
    }

    static boolean stunnedAtRelease(NonPlayerCombatRegistry registry, CombatTarget.NonPlayerTarget target, UUID world) {
        return target != null && target.worldId().equals(world.toString())
                && registry.snapshot(target).filter(NonPlayerCombatRegistry.Snapshot::alive)
                        .map(NonPlayerCombatRegistry.Snapshot::stunned).orElse(false);
    }

    private boolean immobilized(UUID id) {
        var effects=bridge.casts().executor().effects();
        if(effects.strongest(id,"control-ROOT")>0 || effects.strongest(id,"control-STUN")>0 || effects.strongest(id,"control-STAGGER")>0)return true;
        var l=sessions.current.get(id);
        if(l!=null)return combat.life.staggered(l.session());
        var t=scene.trackedMob(id);
        return t!=null && scene.registry.snapshot(t).map(s->s.staggered() || s.rooted() || s.stunned()).orElse(false);
    }
    @EventHandler(ignoreCancelled=true) public void move(PlayerMoveEvent e) {
        if(!(e instanceof PlayerTeleportEvent) && e.hasChangedPosition() && immobilized(e.getPlayer().getUniqueId())) e.setCancelled(true);
    }
    @EventHandler(ignoreCancelled=true) public void moveMob(io.papermc.paper.event.entity.EntityMoveEvent e) {
        if(e.hasChangedPosition() && scene.trackedMob(e.getEntity().getUniqueId())!=null && immobilized(e.getEntity().getUniqueId()))e.setCancelled(true);
    }
    @EventHandler(ignoreCancelled=true) public void knockback(io.papermc.paper.event.entity.EntityKnockbackEvent e) {
        if(knockbackImmune(e.getEntity().getUniqueId()))e.setCancelled(true);
    }
    boolean knockbackImmune(UUID id) {
        var effects=bridge.casts().executor().effects();
        return effects.strongest(id,"wall-kb")>0 || effects.strongest(id,"sanctuary-kb")>0;
    }
    @EventHandler(ignoreCancelled=true) public void target(EntityTargetLivingEntityEvent e) {
        if(e.getTarget() instanceof Player p && scene.concealed(p.getUniqueId(),e.getEntity()))e.setCancelled(true);
    }
    boolean ascended(){return open && valthera!=null && valthera.ascended();}
    boolean sealed(){return open && valthera!=null && valthera.sealed();}
    private boolean canRecover(Life life, Player p, long generation) {
        if (!isAdmitted(life) || sessions.loading(life) || !resourcesReady(life) || online(life) != p
                || !combat.managed(p.getWorld())
                || p.getGameMode() != GameMode.SURVIVAL && p.getGameMode() != GameMode.ADVENTURE) return false;
        var data = combat.data(p);
        return data != null && data.hasRace() && data.generation() == generation;
    }

    private void recover(Life life, Player p) {
        var data = p == null ? null : combat.data(p);
        if (data == null || !canRecover(life, p, data.generation())) {
            recovery.suspend(life, combat.life.clock.monotonicNanos());
            return;
        }
        long generation = data.generation();
        recovery.pulse(life, generation, combat.life.clock.monotonicNanos(),
                combat.life.staggered(life.session()), combat.life.tagged(life.session()),
                () -> canRecover(life, p, generation), type -> bridge.reserved(life, type),sealed(),combat.safe(p));
    }

    private void tick() {
        if(!open)return;
        bridge.advance();scene.prune();int tick=Bukkit.getCurrentTick();
        cues.tick(tick,this::online);
        enemyCues.tick(tick);
        party.tick(tick);
        rewards.flush(tick,(life,total)->{
            Player recipient=huntRecipient(life,total.generation());
            if(recipient!=null)recipient.sendMessage(total.message(combat.plugin.getItemRegistry()));
        });
        if(tick%20==0)trade.expire(tick);
        directory.tick(tick);
        if (recovery != null && tick % 20 == 0) recovery.prune(combat.life.clock.monotonicNanos());
        earlyBasic.clear();
        receipts.values().removeIf(r->r.tick!=tick);
        recent.values().removeIf(c->bridge.ownership(c).isEmpty() && bridge.casts().windup(c.life().session())==null);
        for(Life l:List.copyOf(sessions.current.values())) {
            Player p=online(l);
            if(gate.waiting())expireGate(l,p,combat.life.clock.monotonicNanos());
            if(!trails.isEmpty())follow(l,p,tick);
            if(tick%10==0 && !nexusWalks.isEmpty())followNexus(l,p,tick);
            if(p!=null && awaitingWorldLoad.contains(l.id()) && !sessions.loading(l)) {
                publish(l,true);
            }
            if(p!=null && tick%20==0)hunger.refresh(p);
            if(p!=null)refresh(p);
            if(training!=null && tick%10==0)showPractice(l,p);
            if (recovery != null) recover(l, p);
        }
        for(UUID id:scene.trackedMobs()) {
            Entity e=PaperSkillScene.entity(id);
            if(!(e instanceof LivingEntity mob) || !e.isValid() || mob.isDead()) {scene.retireMob(id);continue;}
            if(scene.target(id) instanceof CombatTarget.NonPlayerTarget t) scene.registry.snapshot(t).ifPresent(state->
                    speed(mob,"",t.kind(),state.slow()));
        }
        if(combat.hud!=null) combat.hud.pump(tick);
    }
    private void afterHit(HitReport r) {
        if(!open)return;
        if (recovery != null && r.landed() && !r.parried() && (r.appliedHp() > 0 || r.appliedPoise() > 0)) {
            if (r.sourceId() != null) recovery.note(sessions.current.get(r.sourceId()), PassiveRecovery.Event.DEALT_DAMAGE);
            if (r.targetKind() == TargetKind.PLAYER)
                recovery.note(sessions.current.get(r.targetId()), PassiveRecovery.Event.TOOK_HIT);
        }
        Cast c=recent.get(r.castId());
        bridge.claimContactCue(r).ifPresent(source -> cues.impact(source,r.targetId(),this::online));
        if(c==null && r.isBasic()) earlyBasic.computeIfAbsent(r.castId(),k->new ArrayList<>()).add(r.impactId());
        if(c!=null && r.isBasic()) bridge.ownership(c).ifPresent(ticket->receipts.put(new Contact(c.life().id(),r.targetId()),
                new Receipt(ticket,r.impactId(),Bukkit.getCurrentTick())));
        if(r.targetKind()==TargetKind.PLAYER || !r.landed() || r.appliedHp()<=0)return;
        Entity e=PaperSkillScene.entity(r.targetId());
        if(e instanceof LivingEntity mob) {
            if(valthera!=null && valthera.raid.owns(mob)){
                var target=scene.trackedMob(r.targetId());
                if(target!=null){
                    double projected=scene.hostDisplay(target);
                    if(projected>0)publishHealth(mob,r.targetId(),projected,publishingMob,scene::publishing);
                }
                return;
            }
            if (valthera != null && valthera.tracked(mob)) {
                var cast = bridge.publishingMobCast(r).orElse(null);
                var target=scene.trackedMob(r.targetId());
                if (target==null || target.kind()!=r.targetKind() || !target.worldId().equals(mob.getWorld().getUID().toString())) return;
                double projected=scene.hostDisplay(target);
                valthera.publish(mob,r,cast,projected==0,()->publishHealth(mob,r.targetId(),projected,publishingMob,scene::publishing));
            } else publishMobHit(mob,r,publishingMob,scene::publishing);
        }
    }
    void bindHost(LivingEntity mob,int maxHp) { scene.bindHost(mob,maxHp); }
    static void publishMobHit(LivingEntity mob,HitReport hit,Set<UUID> writing,
                              java.util.function.BiConsumer<UUID,Double> observed) {
        publishHealth(mob,hit.targetId(),Math.max(0,mob.getHealth()-hit.appliedHp()),writing,observed);
    }
    private static void publishHealth(LivingEntity mob,UUID id,double hp,Set<UUID> writing,
                              java.util.function.BiConsumer<UUID,Double> observed) {
        if(mob.isDead() || !writing.add(id))return;
        try {
            observed.accept(id,hp);
            mob.setHealth(hp);
        } finally { writing.remove(id); }
    }
    int mobAttackLevel(Entity source) {
        return valthera==null ? 1 : valthera.attackLevel(source);
    }
    boolean ownsDamage(EntityDamageEvent event) {
        if(publishingMob.contains(event.getEntity().getUniqueId())) return true;
        if(!(event instanceof EntityDamageByEntityEvent by) || !(by.getDamager() instanceof Player p)
                || (event.getCause()!=EntityDamageEvent.DamageCause.ENTITY_ATTACK && event.getCause()!=EntityDamageEvent.DamageCause.ENTITY_SWEEP_ATTACK))return false;
        var key=new Contact(p.getUniqueId(),by.getEntity().getUniqueId());
        Receipt receipt=receipts.get(key);
        if(receipt!=null && receipt.tick==Bukkit.getCurrentTick() && receipt.owner.cancelVanilla(receipt.key))return true;
        return input(p,true,true);
    }
    private Actor actor(Player p,CharacterData data) {
        UUID id=p.getUniqueId();Map<String,Double> values=new HashMap<>();
        for(StatType s:StatType.values()) values.put(s.name(),combat.stat(id,s));
        return new Actor(sessions.current.get(id),data.hasPlayerClass()?data.getPlayerClass().getId():"",
                data.getRace().getId(),data.getLevel(),SkillCostCalculator.baseClassMaxMp(id,data.getPlayerClass(),data.getLevel(),stats,classes),
                combat.plugin.getResourceManager().getMax(id,ResourceType.HP),0,values,data.generation());
    }
    private boolean input(Player p,boolean left,boolean mainHand) {
        if(!open)return false;
        var inv=p.getInventory();int index=inv.getHeldItemSlot();ItemStack stack=inv.getItemInMainHand();
        boolean marked=items.marked(stack);
        if(index>=7 || !combat.managed(p.getWorld())) {
            if (combat.debugTelemetry()) {
                combat.plugin.getLogger().info("[SkillDebug] reject player=" + p.getName()
                        + " slot=" + index + " left=" + left + " world=" + p.getWorld().getName()
                        + " reason=" + (index >= 7 ? "SLOT_OUT_OF_RANGE" : "WORLD_NOT_MANAGED"));
            }
            return marked;
        }
        if(!ready(p) || combat.life.staggered(combat.key(p))) {
            if (combat.debugTelemetry()) {
                combat.plugin.getLogger().info("[SkillDebug] reject player=" + p.getName()
                        + " slot=" + index + " left=" + left + " ready=" + ready(p)
                        + " staggered=" + combat.life.staggered(combat.key(p)));
            }
            return marked || left;
        }
        CharacterData data=combat.data(p);Profile profile=profile(data);
        var b=binding(p,profile,index);
        var weapons = combat.plugin.getWeapons();
        boolean physical=index==0 && weapons!=null && weapons.pinned(p)!=null;
        boolean matches=physical ? b!=null && b.weapon() && weapons.basicReady(p) : items.matches(stack,b);
        boolean accepted=input.dispatch(Bukkit.getCurrentTick(),index,left,mainHand,b,matches,
                ()->actor(p,data),bridge,this::track,this::tutorial);
        if (combat.debugTelemetry()) {
            combat.plugin.getLogger().info("[SkillDebug] dispatch player=" + p.getName()
                    + " slot=" + index + " left=" + left + " main=" + mainHand
                    + " skill=" + (b != null ? b.skill() : "null") + " matches=" + matches + " accepted=" + accepted);
        }
        return accepted || marked || left || physical;
    }
    private void track(Cast c) {
        recent.put(c.id(),c);scene.capture(c);
        var caster = online(c.life());
        if (caster != null) cues.start(caster,c,Bukkit.getCurrentTick());
        var impacts=earlyBasic.remove(c.id());
        if(impacts!=null)bridge.ownership(c).ifPresent(ticket->{
            for(var key:impacts)receipts.put(new Contact(c.life().id(),key.targetId()),new Receipt(ticket,key,Bukkit.getCurrentTick()));
        });
    }
    private final Map<UUID,Location> crossings=new HashMap<>();
    boolean cross(Player p, Location target){
        if(!combat.dawnwatchEnabled())return p.teleport(target,PlayerTeleportEvent.TeleportCause.PLUGIN);
        UUID id=p.getUniqueId();
        if(crossings.putIfAbsent(id,target.clone())!=null)return false;
        try{return p.teleport(target,PlayerTeleportEvent.TeleportCause.PLUGIN);}
        finally{crossings.remove(id);}
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void crossing(PlayerTeleportEvent e){
        if(!combat.dawnwatchEnabled() || e.getTo()==null || !TowerPortal.protectedCrossing(
                e.getFrom().getWorld().getName(),e.getTo().getWorld().getName()))return;
        if(e.getCause()!=PlayerTeleportEvent.TeleportCause.PLUGIN ||
                !e.getTo().equals(crossings.get(e.getPlayer().getUniqueId())))e.setCancelled(true);
    }
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void vanillaPortal(PlayerPortalEvent e){
        if(combat.dawnwatchEnabled() && (TowerPortal.gated(e.getFrom().getWorld().getName())
                || e.getTo()!=null && TowerPortal.gated(e.getTo().getWorld().getName())))e.setCancelled(true);
    }
    private static boolean inside(TowerPortal.Arch arch,Location loc){
        return arch.inside(loc.getWorld().getName(),loc.getBlockX(),loc.getBlockY(),loc.getBlockZ());
    }
    private static boolean atArch(Player p,TowerPortal.Arch arch){
        Location at=p.getLocation();
        return inside(arch,at) && at.clone().subtract(0,1,0).getBlock().getType()==Material.GOLD_BLOCK;
    }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void gateTeleport(PlayerTeleportEvent e){
        if(e.getTo()!=null)checkGateExit(e.getPlayer(),e.getTo());
    }
    private void checkGateExit(Player player,Location to){
        var life=sessions.current.get(player.getUniqueId());
        if(life!=null)gate.moved(life,to.getWorld().getName(),to.getBlockX(),to.getBlockY(),to.getBlockZ());
    }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void portalStep(PlayerMoveEvent e){
        if(e instanceof PlayerTeleportEvent || !e.hasChangedBlock() || !combat.dawnwatchEnabled())return;
        String name=e.getFrom().getWorld().getName();
        var to=e.getTo();
        checkGateExit(e.getPlayer(),to);
        var route=TowerPortal.route(name,to.getBlockX(),to.getBlockY(),to.getBlockZ());
        if(route==null || inside(route.origin,e.getFrom()))return;
        Life life=sessions.current.get(e.getPlayer().getUniqueId());
        if(!isAdmitted(life))return;
        Bukkit.getScheduler().runTask(combat.plugin,()->{
            if(!isAdmitted(life))return;
            Player p=online(life);
            if(p==null || !atArch(p,route.origin))return;
            if(!routeEnabled(route)){
                if(route==Route.ETERNAL){p.sendMessage("Cổng Eternal Nexus chưa hoạt động.");return;}
                p.sendMessage(route.destinationFloor()>=5?"Cổng tầng "+route.destinationFloor()+" chưa hoạt động.":
                        route==Route.DRAKGOR?"Cổng Sunfang chưa hoạt động.":
                        route==Route.KHAZRUND?"Cổng Ironhearth Hold chưa hoạt động.":"Cổng Sylvaris chưa hoạt động.");
                return;
            }
            var row=combat.data(p);
            if(route==Route.DAWNWATCH && row!=null && CharacterManager.trainingEligible(row,row.generation()) && combat.trainingGateEnabled())
                enterTraining(p);
            else enterCityGate(p,route);
        });
    }

    private void expireGate(Life life,Player player,long now) {
        var expired=gate.expire(life,now);
        if(expired==null || player==null || !isAdmitted(life))return;
        var data=combat.data(player);
        if(data==null || data.generation()!=expired.generation())return;
        if(expired.origin()==null)player.sendMessage(PassageHint.EXPIRED+" Gõ lại /ashen valthera.");
        else if(atArch(player,expired.origin()))player.sendMessage(PassageHint.EXPIRED+PassageHint.RETRY);
    }

    private String trainingBlock(Player p, Life life, long generation) {
        if(training==null || !combat.trainingGateEnabled())return "Cổng hướng dẫn chưa hoạt động.";
        var data=combat.data(p);
        if(!CharacterManager.trainingEligible(data,generation))
            return data!=null && data.generation()==generation && data.isTutorialCompleted()
                ? "Bạn đã hoàn thành hướng dẫn Tầng 1." : PassageHint.profile(data,generation);
        var reason=travelBlock(p,life,TowerPortal.HUB);
        if(reason!=null)return reason;
        var entrance=TowerPortal.entrance(1);
        return combat.dawnwatchEnabled() && !atArch(p,entrance)?PassageHint.arch(entrance):null;
    }

    boolean travelReady(Player p, Life life,String origin) {
        return travelBlock(p,life,origin)==null;
    }

    private String travelBlock(Player p,Life life,String origin){
        if(!isAdmitted(life) || online(life)!=p)return PassageHint.SESSION;
        if(!resourcesReady(life))return "Đang xác minh trang bị và tài nguyên. Hãy chờ hoàn tất.";
        if(!p.hasPermission("ashenrpg.profile"))return "Bạn chưa có quyền sử dụng cổng.";
        if(!p.getWorld().getName().equals(origin))return "Bạn chưa ở thế giới có cổng này.";
        if(p.isInsideVehicle() || !p.getPassengers().isEmpty())return "Hãy xuống xe, xuống thú cưỡi và bỏ hành khách trước khi qua cổng.";
        if(p.isGliding() || p.isFlying() || p.isSleeping())return "Hãy đứng trên mặt đất khi qua cổng.";
        if(p.getGameMode()!=GameMode.SURVIVAL && p.getGameMode()!=GameMode.ADVENTURE)
            return "Cổng chỉ hoạt động ở chế độ Sinh tồn hoặc Phiêu lưu.";
        if(combat.plugin.getWeapons()==null || combat.plugin.getWeapons().travelBlocked(life.id()))return PassageHint.EQUIPMENT;
        if(combat.life.castLocked(life.session()))return "Hãy chờ thi triển xong kỹ năng.";
        if(immobilized(life.id()))return PassageHint.CONTROL;
        return PassageHint.combat(combat.life.peekStatus(life.session(),combat.life.clock.monotonicNanos()));
    }

    boolean partyChangeReady(Player p){
        Life life=admittedLife(p);
        return life!=null && hasDawnwatch() && !valthera.signedForGuardian(p.getUniqueId())
                && guardianParty(life)==null && travelReady(p,life,p.getWorld().getName());
    }
    boolean hasDawnwatch(){return open && valthera!=null;}
    Location sanctuary(World origin,boolean trained){return valthera.sanctuary.resolve(origin,trained);}

    private String cityBlock(Player p, Life life, long generation,TowerPortal.Arch origin) {
        if(!combat.dawnwatchEnabled())return "Cổng Dawnwatch chưa hoạt động.";
        var data=combat.data(p);
        if(!CharacterManager.dawnwatchEligible(data,generation))return PassageHint.profile(data,generation);
        var reason=travelBlock(p,life,origin.world());
        if(reason!=null)return reason;
        return atArch(p,origin)?null:PassageHint.arch(origin);
    }

    private final DirectoryRequests<Life> directoryRequests=new DirectoryRequests<>();
    private final Map<Life,com.ashenrealms.rpg.gui.HuntDirectory.Trail> trails=new HashMap<>();
    private void follow(Life life,Player p,int tick){
        var trail=trails.get(life);
        if(trail==null)return;
        var arena=p==null || valthera==null?null:valthera.guardianArena(p);
        var row=p==null?null:combat.data(p);
        if(row==null || valthera==null || !travelReady(p,life,p.getWorld().getName())
                || !trail.matches(valthera.huntGuide(p),row.generation())
                || (trail.toNexus() && !routeAvailable(TowerPortal.returnFor(p.getWorld().getName())))
                || !CharacterManager.dawnwatchEligible(row,row.generation())
                || (trail.forEndless() && (arena==null || !arena.endlessOpen()))
                || !trail.advance(p,tick,()->trail.forEndless()?arena.endlessNotice(p):valthera.guardianNotice(p),
                        arena!=null && arena.waitingForEndless()))
            {if(trails.remove(life,trail) && p!=null)MapNavigation.stop(p);}
    }
    private boolean newcomer(Player p,Life life,CharacterData row){
        if(life==null || row==null || !row.hasRace() || row.hasPlayerClass() || row.generation()<=0
                || row.getCurrentFloor()!=1 || !resourcesReady(life) || online(life)!=p)return false;
        String world=p.getWorld().getName();
        if(!TowerPortal.HUB.equals(world)&&!TowerPortal.FLOORS.getFirst().equals(world))return false;
        if(row.isTutorialCompleted()){
            p.sendMessage("Đã hoàn thành hướng dẫn. Gõ /ashen class để chọn lớp.");
            return true;
        }
        if(training==null || (TowerPortal.HUB.equals(world)&&!combat.trainingGateEnabled())){
            p.sendMessage("Sân tập Tầng 1 chưa mở. Hãy báo quản trị viên.");
            return true;
        }
        String hint=trainingHint(p);
        if(hint==null)return false;
        p.sendMessage(hint);
        return true;
    }

    void guardianReceipts(Player p,UUID encounter){
        var life=admittedLife(p);
        var row=combat.data(p);
        var world=p.getWorld();
        if(life==null || row==null || valthera==null || !CharacterManager.dawnwatchEligible(row,row.generation())
                || !travelReady(p,life,world.getName())){
            p.sendMessage("Tra thưởng Guardian khi nhân vật đã sẵn sàng và ngoài giao tranh.");
            return;
        }
        long now=combat.life.clock.monotonicNanos(),gen=row.generation();
        if(!directoryRequests.read(life,now)){
            p.sendMessage("Vui lòng chờ hai giây trước khi tra lại.");
            return;
        }
        valthera.guardianReceipts(life.id(),gen,encounter).whenComplete((rows,error)->sessions.post(combat.mailbox,life,()->{
            if(!directoryRequests.current(life,now)||combat.life.clock.monotonicNanos()-now>10_000_000_000L
                    || !combat.dawnwatchEnabled() || p.getWorld()!=world || !travelReady(p,life,world.getName())
                    || !CharacterManager.dawnwatchEligible(combat.data(p),gen))return;
            if(error!=null || rows==null){
                p.sendMessage("§cChưa xác minh được biên nhận Guardian. Liên hệ quản trị viên để đối soát.");
                return;
            }
            if(encounter==null)p.sendMessage("§6Tối đa 3 trận Guardian trong 64 giao dịch đã giao gần nhất. Tra trận cũ bằng /ashen quest boss <mã trận>.");
            if(rows.isEmpty())p.sendMessage("§eKhông tìm thấy biên nhận phù hợp. Nếu vừa kết thúc trận, hãy kiểm tra lại sau.");
            for(var record:rows)for(String line:GuardianArena.historyLines(record,combat.plugin.getItemRegistry()))p.sendMessage(line);
        }));
    }
    void questRewards(Player p,int floor){
        rewardSummary(p,floor,Summary.QUEST);
    }
    void huntParty(Player p){
        var actor=party.seat(p);
        if(actor==null || valthera==null || valthera.huntGuide(p)==null){
            p.sendMessage("§eCần chọn lớp và vào tầng đã mở để kiểm tra đội săn.");
            return;
        }
        var roster=party.manager.roster(actor);
        if(roster==null || roster.members().size()<2){
            p.sendMessage("§eCần ít nhất hai người trong đội. Dùng /ashen party list.");
            return;
        }
        valthera.describeHuntParty(p,actor,roster);
    }
    Map<UUID,Life> huntAudience(Life finisher,List<com.ashenrealms.rpg.world.valthera.HuntShare.Member> peers){
        var lives=new HashMap<UUID,Life>();
        lives.put(finisher.id(),finisher);
        for(var peer:peers){
            var life=sessions.current.get(peer.id());
            if(isAdmitted(life))lives.put(peer.id(),life);
        }
        return Map.copyOf(lives);
    }

    // Worker thread. No player, cache or world access before dispatch to Paper.
    void reportHunt(Map<UUID,Life> audience,com.ashenrealms.rpg.world.valthera.ValtheraLoot.Kill kill,
                    com.ashenrealms.rpg.world.valthera.ValtheraLoot.PaidHunt paid){
        HuntMessages.distribute(audience,kill,paid,(life,award)->sessions.post(combat.mailbox,life,()->{
            if(huntRecipient(life,award.generation())!=null)rewards.offer(life,award,Bukkit.getCurrentTick());
        }));
    }

    private Player huntRecipient(Life life,long generation){
        var p=online(life);
        if(p==null || !ready(p) || !resourcesReady(life) || !p.hasPermission("ashenrpg.profile"))return null;
        var data=combat.data(p);
        return data!=null && data.generation()==generation?p:null;
    }

    void huntHistory(Player p){
        rewardSummary(p,0,Summary.HISTORY);
    }
    String bossName(int floor,int slot){
        return valthera!=null?valthera.bossName(floor,slot):"Thủ lĩnh "+slot;
    }
    void huntKeys(Player p,int action){
        var life=admittedLife(p);
        var row=combat.data(p);
        if(life==null || row==null || valthera==null || !CharacterManager.dawnwatchEligible(row,row.generation())
                || !travelReady(p,life,p.getWorld().getName())){
            p.sendMessage("§eHãy kiểm tra mảnh khi đã sẵn sàng và ngoài giao tranh.");return;
        }
        if(!directoryRequests.read(life,combat.life.clock.monotonicNanos())){
            p.sendMessage("§7Chờ hai giây trước khi thao tác tiếp.");return;
        }
        valthera.huntKeys(p,action);
    }
    void huntWallet(Player p){
        rewardSummary(p,0,Summary.WALLET);
    }
    void reputation(Player p){rewardSummary(p,0,Summary.REPUTATION);}
    void relics(Player p,int floor){rewardSummary(p,floor,Summary.RELICS);}
    private enum Summary { QUEST, HISTORY, WALLET, REPUTATION, RELICS }
    private void rewardSummary(Player p,int floor,Summary summary){
        var life=admittedLife(p);
        var row=combat.data(p);
        var world=p.getWorld();
        if(life==null || row==null || valthera==null || !CharacterManager.dawnwatchEligible(row,row.generation())
                || !travelReady(p,life,world.getName())){
            p.sendMessage("Tra phần thưởng khi nhân vật đã sẵn sàng và ngoài giao tranh.");return;
        }
        long now=combat.life.clock.monotonicNanos(),gen=row.generation();
        if(!directoryRequests.read(life,now)){
            p.sendMessage("Vui lòng chờ hai giây trước khi tra lại.");return;
        }
        var request=switch(summary){
            case REPUTATION->valthera.reputation(life.id(),gen);
            case HISTORY->valthera.huntHistory(life.id(),gen);
            case WALLET->valthera.huntWallet(life.id(),gen);
            case RELICS->valthera.relics(life.id(),gen,floor);
            case QUEST->valthera.rewards(life.id(),gen,floor);
        };
        request.whenComplete((lines,error)->sessions.post(combat.mailbox,life,()->{
            if(!directoryRequests.current(life,now)||combat.life.clock.monotonicNanos()-now>10_000_000_000L
                    || !combat.dawnwatchEnabled() || p.getWorld()!=world || !travelReady(p,life,world.getName())
                    || !CharacterManager.dawnwatchEligible(combat.data(p),gen))return;
            if(admittedLife(p)!=life)return;
            if(error!=null){
                p.sendMessage(summary==Summary.REPUTATION?ChatNotice.WARNING.line("Chưa đối soát được danh vọng. Hãy thử lại sau.")
                        :"§cChưa xác minh được phần thưởng. Liên hệ quản trị viên để đối soát.");
                return;
            }
            lines.forEach(line->p.sendMessage(line));
        }));
    }
    void quest(Player p,boolean guideRequested){
        Life life=admittedLife(p);
        var row=combat.data(p);
        if(newcomer(p,life,row))return;
        var world=p.getWorld();
        int floor=TowerPortal.FLOORS.indexOf(world.getName())+1;
        boolean finale=TowerPortal.FINALE.equals(world.getName());
        if(life==null||row==null||valthera==null||(!finale && (floor==0 || valthera.huntGuide(p)==null))
                || !travelReady(p,life,world.getName()) || !CharacterManager.dawnwatchEligible(row,row.generation())){
            p.sendMessage("Dùng /ashen quest tại tầng đã mở khi ngoài giao tranh. Tại Nexus dùng /ashen tower.");
            return;
        }
        long now=combat.life.clock.monotonicNanos();
        if(!directoryRequests.read(life,now)){
            p.sendMessage("Vui lòng chờ hai giây trước khi tra lại nhiệm vụ.");
            return;
        }
        long gen=row.generation();
        if(finale){
            valthera.councilGuide(life.id(),gen).whenComplete((lines,error)->sessions.post(combat.mailbox,life,()->{
                if(!directoryRequests.current(life,now)||combat.life.clock.monotonicNanos()-now>10_000_000_000L
                        || !combat.dawnwatchEnabled() || p.getWorld()!=world || !travelReady(p,life,world.getName())
                        || !p.hasPermission("ashenrpg.profile")
                        || !CharacterManager.dawnwatchEligible(combat.data(p),gen))return;
                if(error!=null){
                    p.sendMessage("§eChưa xác minh được Hội đồng. Cần cấp 50, bảy ấn và Celestial Sigil. Gõ /ashen tower để về Nexus.");
                    return;
                }
                lines.forEach(line->p.sendMessage(line));
                if(valthera.raid.enabled())p.sendMessage(AetherionRaid.GUIDE);
            }));
            return;
        }
        valthera.inspect(life.id(),gen,floor).whenComplete((visit,error)->sessions.post(combat.mailbox,life,()->{
            if(!directoryRequests.current(life,now)||combat.life.clock.monotonicNanos()-now>10_000_000_000L
                    || !combat.dawnwatchEnabled()||p.getWorld()!=world||!travelReady(p,life,world.getName())
                    || !CharacterManager.dawnwatchEligible(combat.data(p),gen)
                    || !p.hasPermission("ashenrpg.profile"))return;
            if(error!=null){p.sendMessage("Chưa xác minh được sổ nhiệm vụ. Hãy thử lại sau.");return;}
            var current=combat.data(p);
            if(current==null || current.generation()!=gen || current.getLevel()!=visit.level()){
                p.sendMessage("Thông tin nhân vật đã đổi. Hãy tra lại /ashen quest.");
                return;
            }
            var guide=valthera.huntGuide(p);
            if(guide==null)return;
            var pos=p.getLocation();
            for(String line:valthera.questLines(floor,visit))p.sendMessage(line);
            if(visit.firstGuardian()!=null)p.sendMessage("§7Xem các trận gần đây bằng /ashen quest boss.");
            var hint=guide.objective(visit,pos.getX(),pos.getZ(),valthera.camps(p),combat.plugin.getItemRegistry());
            hint.lines().forEach(line->p.sendMessage(line));
            var passage=guide.passage(visit,pos.getX(),pos.getZ(),current.getXp(),this::routeAvailable);
            passage.lines().forEach(line->p.sendMessage(line));
            if(visit.departureBudget()!=null && !combat.plugin.getResourceManager().isCustodyPending(life.id())){
                var worn=combat.plugin.getEquipmentManager().forAttack(life.id(),life.session().sessionEpoch());
                com.ashenrealms.rpg.gui.FusionBudget.departure(floor,life.id(),gen,worn.equippedItems(),
                        visit.departureBudget()).forEach(line->p.sendMessage(line));
            }
            if(visit.completed()==4 && !visit.guardianDefeated()){
                String guardian=guide.guardianHint(pos.getX(),pos.getZ());
                if(guardian!=null)p.sendMessage("§b"+guardian);
            }
            if(passage.next()!=com.ashenrealms.rpg.gui.HuntDirectory.Next.NONE){
                if(!guideRequested)p.sendMessage(passage.button());
                else if(p.getOpenInventory().getType()==org.bukkit.event.inventory.InventoryType.CRAFTING){
                    switch(passage.next()){
                        case TRAIN -> hunt(p,guide,22,false);
                        case RETURN -> towerDirectory(p,null);
                        case NONE -> {}
                    }
                }
            }else if(guide.pointsTo(hint.slot())){
                if(guideRequested){
                    if(p.getOpenInventory().getType()!=org.bukkit.event.inventory.InventoryType.CRAFTING)return;
                    hunt(p,guide,hint.slot(),false);
                }else p.sendMessage("§b/ashen quest guide §7· Dẫn đường đến mục tiêu hiện tại.");
            }else if(guideRequested && passage.lines().isEmpty()){
                p.sendMessage(visit.passageOpen()?"§bDùng /ashen tower để về Nexus.":"§eChưa có tuyến chỉ đường cho bước này. Xem hướng dẫn nhiệm vụ ở trên.");
            }
        }));
    }
    void joinGuardian(Player p){
        var life=admittedLife(p);
        var row=combat.data(p);
        var arena=valthera==null?null:valthera.guardianArena(p);
        if(arena==null || life==null || row==null || !CharacterManager.dawnwatchEligible(row,row.generation())
                || valthera.huntGuide(p)==null || !travelReady(p,life,p.getWorld().getName())){
            p.sendMessage("§eHãy đến tầng đã mở và chờ nhân vật sẵn sàng, ngoài giao tranh.");
            return;
        }
        if(p.getOpenInventory().getType()!=org.bukkit.event.inventory.InventoryType.CRAFTING){
            p.sendMessage("§eĐóng bảng đang mở trước khi đăng ký Guardian.");
            return;
        }
        arena.joinFromGround(p);
    }
    private boolean reserveHuntRequest(Life life){
        long now=combat.life.clock.monotonicNanos();
        return directoryRequests.read(life,now);
    }
    void huntMaterial(Player p,String id){
        var life=admittedLife(p);
        var row=combat.data(p);
        if(newcomer(p,life,row))return;
        var world=p.getWorld().getName();
        if(row==null||life==null||!travelReady(p,life,world)
                || !CharacterManager.dawnwatchEligible(row,row.generation())){
            p.sendMessage("§eĐợi nhân vật sẵn sàng và ra khỏi giao tranh để tìm nguyên liệu.");return;
        }
        if(p.getOpenInventory().getType()!=org.bukkit.event.inventory.InventoryType.CRAFTING)return;
        var registry=combat.plugin.getItemRegistry();
        var material=registry==null?null:registry.findMaterial(id).orElse(null);
        if(id!=null && id.startsWith("stone_")){
            var tier=ForgeSources.huntStone(registry,id).orElse(null);
            if(tier==null){p.sendMessage("§eKhông tìm thấy nguồn đá này.");return;}
            int floor=TowerPortal.FLOORS.indexOf(world)+1;
            if(floor==0 || ForgeSources.dropTier(floor)!=tier){
                p.sendMessage("§eĐá "+tier+" · "+ForgeSources.stoneSource(tier));
                p.sendMessage("§bTới tầng đã mở rồi dùng /ashen hunt "+id);
                if(TowerPortal.HUB.equals(world)){
                    p.sendMessage("§b/ashen tower · Chọn cổng tầng đã mở.");
                    p.sendMessage("§6So giá tại chợ · /ah find "+id);
                }
                return;
            }
            var guide=valthera==null?null:valthera.huntGuide(p);
            var at=p.getLocation();
            var hint=guide==null?null:guide.stoneHint(id,row.getLevel(),at.getX(),at.getZ()).orElse(null);
            if(hint==null){p.sendMessage("§eChưa xác minh được bãi rơi đá "+tier+".");return;}
            if(!reserveHuntRequest(life))return;
            p.sendMessage("§6Đá "+tier+" §f· Cả bãi "+hint.chance()+" mỗi lượt hạ solo, chưa tính sự kiện.");
            p.sendMessage("§7"+hint.estimate());
            p.sendMessage("§b"+hint.where());
            p.sendMessage("§7/ashen hunt · Xem rìu vàng để so với mini boss.");
            hunt(p,guide,hint.slot(),false);
            return;
        }
        if(material==null||material.floor()<1||material.floor()>TowerPortal.FLOORS.size()){
            p.sendMessage("§eKhông tìm thấy nguồn nguyên liệu này.");return;
        }
        if(!TowerPortal.FLOORS.get(material.floor()-1).equals(world)){
            p.sendMessage("§e"+material.displayName()+" · Đến Tầng "+material.floor()+" rồi dùng /ashen hunt "+id);
            if(TowerPortal.HUB.equals(world))p.sendMessage("§b/ashen tower · Chọn cổng tầng đã mở.");
            return;
        }
        var guide=valthera==null?null:valthera.huntGuide(p);
        var at=p.getLocation();
        var hint=guide==null?null:guide.materialHint(id,row.getLevel(),at.getX(),at.getZ()).orElse(null);
        if(hint==null){p.sendMessage("§eChưa xác minh được bãi rơi "+material.displayName()+" ở cấp hiện tại.");return;}
        if(!reserveHuntRequest(life))return;
        p.sendMessage("§6"+material.displayName()+" §f· "+hint.mob()+" §7· "+hint.chance()+" mỗi lần hạ");
        p.sendMessage("§b"+hint.where());
        hunt(p,guide,hint.slot(),false);
    }

    void guideEndless(Player p){
        var life=admittedLife(p);
        var arena=valthera==null?null:valthera.guardianArena(p);
        var guide=valthera==null?null:valthera.huntGuide(p);
        if(life==null || arena==null || guide==null || !guide.hasGuardianRoad()){
            p.sendMessage("§eĐến tầng của chặng Vô Tận trước. Xem tiến độ ở bục Eternal Nexus.");
            return;
        }
        if(!arena.endlessOpen()){
            p.sendMessage("§eTháp Vô Tận chưa mở. Dùng /ashen hunt để tìm Guardian thường.");
            return;
        }
        hunt(p,guide,31,true,true);
    }
    void hunt(Player p,com.ashenrealms.rpg.gui.HuntDirectory expected,int slot){
        hunt(p,expected,slot,true);
    }
    private void hunt(Player p,com.ashenrealms.rpg.gui.HuntDirectory expected,int slot,boolean toggle){
        hunt(p,expected,slot,toggle,false);
    }
    private void hunt(Player p,com.ashenrealms.rpg.gui.HuntDirectory expected,int slot,boolean toggle,boolean endless){
        var life=admittedLife(p);
        var row=combat.data(p);
        if(expected==null && newcomer(p,life,row))return;
        var guide=valthera==null?null:valthera.huntGuide(p);
        if(guide==null || row==null || life==null || !travelReady(p,life,p.getWorld().getName())
                || !CharacterManager.dawnwatchEligible(row,row.generation())){
            p.sendMessage("Dùng /ashen hunt tại tầng đã mở khi ngoài giao tranh. Tại Nexus dùng /ashen tower.");
            return;
        }
        if(p.getOpenInventory().getType()!=org.bukkit.event.inventory.InventoryType.CRAFTING)return;
        // The chat shortcut resolves against the current directory, exactly like its compass.
        if(expected==null && slot==22 && guide.pointsTo(22))expected=guide;
        if(expected!=null){
            if(expected!=guide)return;
            if(slot>=45){
                var action=com.ashenrealms.rpg.gui.HuntPanel.at(slot,true);
                if(action!=null)switch(action){
                    case PARTY -> huntParty(p);
                    case WALLET -> huntWallet(p);
                    case HISTORY -> huntHistory(p);
                    case MAP -> localMap(p,"");
                }
                return;
            }
            var previous=trails.remove(life);
            MapNavigation.stop(p);
            var at=p.getLocation();
            var camps=valthera.camps(p);
            var trail=endless?guide.endlessRoute(row.generation()):guide.route(row.generation(),slot,row.getLevel(),at.getX(),at.getZ(),camps);
            if(trail!=null){
                if(toggle && trail.sameDestination(previous)){
                    p.sendMessage("Đã tắt dẫn đường "+trail.destination()+".");
                    return;
                }
                trail.reportCamp(p,camps);
                trails.put(life,trail);
                follow(life,p,Bukkit.getCurrentTick());
            }else{
                guide.point(p,slot,row.getLevel(),camps);
                if(slot==31)valthera.guardianNotice(p).forEach(line->p.sendMessage("§b"+line));
            }
            return;
        }
        long now=combat.life.clock.monotonicNanos();
        if(!directoryRequests.board(life,now))return;
        var pos=p.getLocation();
        p.openInventory(guide.create(pos.getX(),pos.getZ(),combat.plugin.getItemRegistry(),row.getLevel(),row.getXp(),
                valthera.camps(p),valthera.guardianNotice(p),valthera.activity(p),
                com.ashenrealms.rpg.gui.RoyalUi.regalia(p)
                        && com.ashenrealms.rpg.gui.RoyalUi.HUNT_SHA1.equals(combat.plugin.regaliaContentHash())));
    }
    private final Map<Life,NexusWalk> nexusWalks=new HashMap<>();
    void pointTower(Player p,TowerDirectory.Gate gate){
        var life=admittedLife(p);
        var row=combat.data(p);
        if(life==null || row==null || valthera==null || !travelReady(p,life,TowerPortal.HUB)
                || !CharacterManager.dawnwatchEligible(row,row.generation()))return;
        var prior=nexusWalks.remove(life);
        MapNavigation.stop(p);
        if(prior!=null && prior.route==gate.route && prior.generation==row.generation()){
            p.sendMessage("§7Đã tắt tuyến chỉ đường tới cổng.");
            return;
        }
        if(!TowerDirectory.point(p,gate,this::routeAvailable) || !valthera.usesV4Roads())return;
        var walk=new NexusWalk(gate,row.generation(),Bukkit.getCurrentTick());
        if(walk.advance(p,Bukkit.getCurrentTick())){
            nexusWalks.put(life,walk);
            p.sendMessage("§bTheo tuyến trên bản đồ. Chọn lại cổng trong /ashen tower để dừng.");
        }
    }
    private void followNexus(Life life,Player p,int tick){
        var walk=nexusWalks.get(life);
        if(walk==null)return;
        if(p==null || !combat.dawnwatchEnabled() || !travelReady(p,life,walk.route.origin.world())
                || !CharacterManager.dawnwatchEligible(combat.data(p),walk.generation)
                || !routeAvailable(walk.route) || !walk.advance(p,tick)){
            if(nexusWalks.remove(life,walk) && p!=null)MapNavigation.stop(p);
        }
    }
    void localMap(Player p,String target){
        if(valthera==null || admittedLife(p)==null){
            p.sendMessage("§eChờ nhân vật sẵn sàng để tra bản đồ.");return;
        }
        var loc=p.getLocation();
        var world=p.getWorld();
        p.sendMessage(LocalAtlas.render(world.getName(),valthera.mapResidents(world),
                loc.getX(),loc.getY(),loc.getZ(),loc.getYaw(),target));
    }
    void towerDirectory(Player p,String destination){
        Life life=admittedLife(p);
        var row=combat.data(p);
        if(newcomer(p,life,row))return;
        if(destination!=null && !TowerPortal.HUB.equals(p.getWorld().getName())){
            p.sendMessage("§eChọn cổng tại Nexus. Gõ /ashen tower để tìm đường trở về.");return;
        }
        var back=TowerPortal.returnFor(p.getWorld().getName());
        if(back!=null){
            if(life==null || row==null || valthera==null || !CharacterManager.dawnwatchEligible(row,row.generation())){
                p.sendMessage("§eChờ xác minh nhân vật trước khi tra đường về Nexus.");return;
            }
            var blocked=travelBlock(p,life,back.origin.world());
            if(blocked!=null){p.sendMessage(blocked);return;}
            var plaza=nexusWalks.remove(life);
            MapNavigation.stop(p);
            if(back==Route.ETERNAL_HOME && plaza!=null && plaza.route==back && plaza.generation==row.generation()){
                p.sendMessage("§7Đã tắt dẫn đường về Nexus.");return;
            }
            var previous=trails.get(life);
            if(previous!=null && previous.toNexus()){
                trails.remove(life);
                p.sendMessage("§7Đã tắt dẫn đường về Nexus.");return;
            }
            if(!routeAvailable(back)){p.sendMessage("§eCổng về Nexus chưa hoạt động.");return;}
            var at=p.getLocation();
            var gate=back.origin;
            p.sendMessage("§bCổng về Nexus · X "+gate.x()+" Y "+gate.y()+" Z "+gate.z()+" · "+
                    com.ashenrealms.rpg.world.Bearing.describe(gate.x()+.5-at.getX(),gate.z()+.5-at.getZ()));
            if(back==Route.ETERNAL_HOME){
                if(valthera.usesV4Roads()){
                    int tick=Bukkit.getCurrentTick();
                    var walk=NexusWalk.fromFinale(row.generation(),tick);
                    if(walk.advance(p,tick)){
                        nexusWalks.put(life,walk);
                        p.sendMessage("§bTheo tuyến trên bản đồ về Nexus. Gõ lại /ashen tower để dừng.");
                    }
                }
                return;
            }
            var guide=valthera.huntGuide(p);
            var trail=guide==null?null:guide.toNexus(row.generation(),at.getX(),at.getZ());
            if(trail!=null){
                trails.put(life,trail);
                follow(life,p,Bukkit.getCurrentTick());
            }else if(guide!=null && valthera.usesV4Roads()){
                p.sendMessage("§7Trở lại đường chính rồi gõ /ashen tower để bật tuyến chỉ đường.");
            }
            return;
        }
        if(row==null || life==null || !travelReady(p,life,TowerPortal.HUB)
                || !CharacterManager.dawnwatchEligible(row,row.generation())){
            p.sendMessage("Hoàn thành hướng dẫn, chọn lớp rồi dùng /ashen tower tại Nexus khi ngoài giao tranh.");
            return;
        }
        if(p.getOpenInventory().getType()!=org.bukkit.event.inventory.InventoryType.CRAFTING)return;
        long now=combat.life.clock.monotonicNanos();
        if(!directoryRequests.read(life,now)){
            p.sendMessage("Vui lòng chờ hai giây trước khi tra lại cổng.");
            return;
        }
        long gen=row.generation();
        valthera.directory(life.id(),gen).whenComplete((directory,error)->sessions.post(combat.mailbox,life,()->{
            if(!directoryRequests.current(life,now) || combat.life.clock.monotonicNanos()-now>10_000_000_000L
                    || !p.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_PROFILE)
                    || !combat.dawnwatchEnabled() || !travelReady(p,life,TowerPortal.HUB)
                    || !CharacterManager.dawnwatchEligible(combat.data(p),gen)
                    || p.getOpenInventory().getType()!=org.bukkit.event.inventory.InventoryType.CRAFTING)return;
            if(error!=null || directory==null){
                p.sendMessage("Chưa xác minh được nhật ký Tháp. Hãy thử lại sau.");
                return;
            }
            if(destination!=null){
                var choice=TowerDirectory.direct(directory,destination,this::routeAvailable);
                if(choice==null)p.sendMessage("§eChưa xác minh được cổng. Hãy mở /ashen tower.");
                else if(choice.target()==null)p.sendMessage("§e"+choice.warning());
                else pointTower(p,choice.target());
                return;
            }
            p.openInventory(com.ashenrealms.rpg.gui.TowerDirectory.create(directory,this::routeAvailable,combat.plugin.getItemRegistry()));
        }));
    }

    void enterDawnwatch(Player p) {
        enterCityGate(p,Route.DAWNWATCH);
    }

    private boolean sylvarisEnabled(){
        return combat.plugin.getConfig().getBoolean("progression.nexus-sylvaris-gate",false);
    }
    private boolean routeAvailable(Route route){
        if(route==null)return false;
        World target=Bukkit.getWorld(destination(route).world());
        return routeEnabled(route) && target!=null && combat.managed(target);
    }
    private boolean routeEnabled(Route route){
        var cfg=combat.plugin.getConfig();
        return route.enabled(sylvarisEnabled(),cfg.getBoolean("progression.sylvaris-hunts",false)
                && cfg.getBoolean("progression.nexus-ironhearth-gate",false),
                cfg.getBoolean("progression.khazrund-hunts",false) && cfg.getBoolean("progression.nexus-sunfang-gate",false),
                cfg.getBoolean("progression.drakgor-hunts",false) && cfg.getBoolean("progression.nexus-noctharis-gate",false),
                cfg.getBoolean("progression.noctharis-hunts",false) && cfg.getBoolean("progression.nexus-draconis-gate",false),
                cfg.getBoolean("progression.draconis-hunts",false) && cfg.getBoolean("progression.nexus-aetherion-gate",false),
                cfg.getBoolean("progression.aetherion-hunts",false) && cfg.getBoolean("progression.eternal-nexus-gate",false));
    }

    private TowerPortal.Arch destination(Route route){
        var p=valthera.waystone();
        return route.destination(new TowerPortal.Arch(TowerPortal.RETURN.world(),p.x(),p.y(),p.z()));
    }

    private java.util.concurrent.CompletableFuture<Boolean> passageFor(SessionKey session,long gen,Route route){
        var encounters=valthera;
        UUID id=session.uuid();
        return combat.plugin.getCharacterManager().mayEnterDawnwatch(id,gen,session.sessionEpoch())
                .thenCompose(allowed->allowed && route==Route.SYLVARIS ? encounters.passage(id,gen)
                        : allowed && route==Route.KHAZRUND ? encounters.ironhearth(id,gen)
                        : allowed && route==Route.DRAKGOR ? encounters.sunfang(id,gen)
                        : allowed && route==Route.ETERNAL ? encounters.finale(id,gen)
                        : allowed && route.destinationFloor()>=5 ? encounters.upperPassage(id,gen,route.destinationFloor())
                        : java.util.concurrent.CompletableFuture.completedFuture(allowed));
    }

    java.util.concurrent.CompletableFuture<Boolean> savedAccess(SessionKey session,CharacterData row,Route route){
        if(!routeEnabled(route) || row==null || !row.hasRace())return java.util.concurrent.CompletableFuture.completedFuture(false);
        if(!session.uuid().equals(row.getUuid()) || row.generation()<=0)
            return java.util.concurrent.CompletableFuture.failedFuture(new IllegalStateException("Invalid tower profile"));
        if(route==Route.DAWNWATCH && combat.trainingGateEnabled() && CharacterManager.trainingEligible(row,row.generation()))
            return combat.plugin.getCharacterManager().mayEnterTraining(session.uuid(),row.generation(),session.sessionEpoch());
        return passageFor(session,row.generation(),route);
    }

    private void enterCityGate(Player p,Route route) {
        var origin=route.origin;
        Life life=sessions.current.get(p.getUniqueId());
        CharacterData row=combat.data(p);
        long gen=row==null?0:row.generation();
        String blocked=cityBlock(p,life,gen,origin);
        if(blocked!=null){
            p.sendMessage(blocked);
            return;
        }
        var point=destination(route);
        String expected=point.world();
        World world=Bukkit.getWorld(expected);
        if(world==null || !combat.managed(world)){
            p.sendMessage("Thế giới đích chưa sẵn sàng.");
            return;
        }
        var request=gate.begin(life,gen,combat.life.clock.monotonicNanos(),origin);
        if(request==null){p.sendMessage("Đang kiểm tra quyền qua cổng.");return;}
        UUID destination=world.getUID();
        passageFor(life.session(),gen,route)
                .whenComplete((allowed,error)->sessions.post(combat.mailbox,life,()->{
                    if(!gate.owns(request))return;
                    Player current=online(life);
                    if(current==null){gate.finish(request,combat.life.clock.monotonicNanos());return;}
                    World target=Bukkit.getWorld(destination);
                    long now=combat.life.clock.monotonicNanos();
                    expireGate(life,current,now);
                    if(!gate.owns(request))return;
                    String reason=cityBlock(current,life,gen,origin);
                    if(error!=null || !Boolean.TRUE.equals(allowed) || reason!=null
                            || !routeEnabled(route) || target==null || !combat.managed(target)
                            || !point.equals(destination(route))){
                        if(!gate.finish(request,now))return;
                        if(reason!=null){current.sendMessage(reason);return;}
                        if(route==Route.ETERNAL && error==null && Boolean.FALSE.equals(allowed)){
                            current.sendMessage("Chưa xác nhận được cổng Eternal Nexus. Cần cấp 50, bảy ấn Guardian và Celestial Sigil.");
                            return;
                        }
                        if(route.destinationFloor()>=5 && error==null && Boolean.FALSE.equals(allowed)){
                            current.sendMessage("Chưa mở tầng "+route.destinationFloor()+". "+switch(route){
                                case NOCTHARIS -> "Đạt cấp 30, hạ Primal Behemoth và gặp Bloodhorn Sentinel.";
                                case DRACONIS -> "Đạt cấp 37, hạ Veiled Prophet và gặp Belfry Watcher Malrik.";
                                case AETHERION -> "Đạt cấp 45, hạ Crimson Dragon Lord và gặp Wyrmgate Commander.";
                                default -> throw new IllegalStateException("Unexpected gate");
                            });
                            return;
                        }
                        if(route==Route.DRAKGOR && error==null && Boolean.FALSE.equals(allowed)){
                            current.sendMessage("Chưa xác nhận được lối vào Sunfang. Cần cấp 23, hạ Iron Colossus và gặp Torin tại Khazrund.");
                            return;
                        }
                        if(route==Route.KHAZRUND && error==null && Boolean.FALSE.equals(allowed)){
                            current.sendMessage("Chưa xác nhận được lối vào Ironhearth Hold. Cần cấp 16, hạ Ancient Forest Warden và gặp Faelar tại Sylvaris.");
                            return;
                        }
                        if(route==Route.SYLVARIS && error==null && Boolean.FALSE.equals(allowed)){
                            current.sendMessage("Chưa xác nhận được lối vào Sylvaris. Cần cấp 8, hoàn tất nhiệm vụ Guardian và gặp Vance tại Dawnwatch.");
                            return;
                        }
                        current.sendMessage("Chưa xác minh được cổng. Hãy bước ra rồi thử lại.");
                        return;
                    }
                    if(!gate.beginLoad(request,now,Boolean.TRUE.equals(allowed)))return;
                    try{
                        target.getChunkAtAsync(point.x()>>4,point.z()>>4,false).whenComplete((chunk,failure)->
                                sessions.post(combat.mailbox,life,()->arrive(request,route,point,destination,chunk,failure)));
                    }catch(RuntimeException failure){
                        arrive(request,route,point,destination,null,failure);
                    }
                }));
    }

    private void arrive(TrainingGate.Request ticket,Route route,TowerPortal.Arch point,UUID worldId,
                        Chunk chunk,Throwable failure){
        if(!gate.owns(ticket))return;
        Player current=online(ticket.life());
        long now=combat.life.clock.monotonicNanos();
        expireGate(ticket.life(),current,now);
        if(!gate.finishLoad(ticket,now) || current==null)return;
        String reason=cityBlock(current,ticket.life(),ticket.generation(),route.origin);
        if(reason!=null){current.sendMessage(reason);return;}
        World target=Bukkit.getWorld(worldId);
        if(failure!=null || chunk==null || target==null || chunk.getWorld()!=target
                || chunk.getX()!=(point.x()>>4) || chunk.getZ()!=(point.z()>>4)
                || !combat.managed(target) || !routeEnabled(route) || !point.equals(destination(route))){
            current.sendMessage("Chưa nạp được khu vực đích. Hãy báo quản trị viên.");
            return;
        }
        Location landing=new Location(target,point.x()+.5,point.y(),point.z()+.5);
        if(!TrainingGate.safeLanding(landing,Material.GOLD_BLOCK,point.world())){
            current.sendMessage("Điểm đến chưa an toàn. Hãy báo quản trị viên.");
            return;
        }
        if(!cross(current,landing))current.sendMessage("Dịch chuyển đã bị hủy.");
    }

    void enterTraining(Player p) {
        Life life = sessions.current.get(p.getUniqueId());
        CharacterData row = combat.data(p);
        long generation = row == null ? 0 : row.generation();
        String blocked=trainingBlock(p,life,generation);
        if (blocked!=null) {
            p.sendMessage(blocked);
            return;
        }
        var request = gate.begin(life, generation, combat.life.clock.monotonicNanos(),
                combat.dawnwatchEnabled()?TowerPortal.entrance(1):null);
        if (request == null) {
            p.sendMessage("Đang kiểm tra quyền vào Valthera.");
            return;
        }
        combat.plugin.getCharacterManager().mayEnterTraining(life.id(), generation, life.session().sessionEpoch())
                .whenComplete((allowed, error) -> sessions.post(combat.mailbox, life, () -> {
                    if(!gate.owns(request))return;
                    Player current = online(life);
                    long now=combat.life.clock.monotonicNanos();
                    expireGate(life,current,now);
                    if(!gate.owns(request))return;
                    if(current==null){gate.finish(request,now);return;}
                    String reason=trainingBlock(current,life,generation);
                    if(reason!=null){gate.finish(request,now);current.sendMessage(reason);return;}
                    if (error != null || !Boolean.TRUE.equals(allowed)) {
                        gate.finish(request,now);
                        current.sendMessage("Chưa xác minh được quyền vào Valthera. Bạn vẫn ở Nexus.");
                        return;
                    }
                    var pad=combat.trainingPad();
                    if(pad==null){
                        gate.finish(request,now);
                        current.sendMessage("Điểm đến Valthera chưa sẵn sàng. Hãy báo quản trị viên.");
                        return;
                    }
                    if(!gate.beginPracticeLoad(request,now,true))return;
                    try{
                        pad.load().whenComplete((chunk,failure)->sessions.post(combat.mailbox,life,
                                ()->arriveTraining(request,pad,chunk,failure)));
                    }catch(RuntimeException failure){
                        arriveTraining(request,pad,null,failure);
                    }
                }));
    }

    private void arriveTraining(TrainingGate.Request ticket,PracticePad pad,Chunk chunk,Throwable failure){
        if(!gate.owns(ticket))return;
        Player player=online(ticket.life());
        long now=combat.life.clock.monotonicNanos();
        expireGate(ticket.life(),player,now);
        if(!gate.finishLoad(ticket,now)||player==null)return;
        String reason=trainingBlock(player,ticket.life(),ticket.generation());
        if(reason!=null){player.sendMessage(reason);return;}
        Location landing=failure==null?pad.landing(combat.trainingPad(),chunk):null;
        if(landing==null){
            player.sendMessage("Sân tập chưa sẵn sàng. Hãy báo quản trị viên kiểm tra nền đá nam châm và khoảng trống.");
            return;
        }
        if(!cross(player,landing))player.sendMessage("Dịch chuyển đã bị hủy.");
    }

    private void showPractice(Life life, Player player) {
        if (player == null || !combat.dawnwatchEnabled() || !TowerPortal.FLOORS.getFirst().equals(player.getWorld().getName())
                || !isAdmitted(life) || !ready(player) || !resourcesReady(life)
                || !combat.managed(player.getWorld()) || !player.hasPermission("ashenrpg.profile")
                || (player.getGameMode()!=GameMode.SURVIVAL && player.getGameMode()!=GameMode.ADVENTURE)) {
            trainingHud.retire(life);
            return;
        }
        var row = combat.data(player);
        if (row == null || !CharacterManager.trainingEligible(row,row.generation())) {
            trainingHud.retire(life);
            return;
        }
        var state = training.progress(life,row.generation());
        var first = binding(player,profile(row),0);
        boolean armed = first != null && "tutorial_blade".equals(first.skill())
                && items.matches(player.getInventory().getItem(0),first);
        trainingHud.update(life,player,TrainingHud.frame(state,combat.safe(player),armed));
    }

    private void readingTraining(Life life) {
        var hud = combat.hud;
        if (hud != null) hud.actionBar().readingChat(life);
    }

    String trainingHint(Player p) {
        if(combat.dawnwatchEnabled() && p.getWorld().getName().equals("world_nexus")){
            var record=combat.data(p);
            if(record!=null && CharacterManager.dawnwatchEligible(record,record.generation()))
                return "Bước qua cổng Tầng 1 tại Nexus (-36, 100, 50) để đến Dawnwatch.";
        }
        if (training == null || !open) return null;
        CharacterData row = combat.data(p);
        if (row == null || !CharacterManager.trainingEligible(row, row.generation())) return null;
        Life life = sessions.current.get(p.getUniqueId());
        boolean ready = isAdmitted(life) && resourcesReady(life) && online(life) == p;
        if (!"floor_01_valthera".equals(p.getWorld().getName())) {
            if (ready) readingTraining(life);
            if (ready && combat.trainingGateEnabled() && p.getWorld().getName().equals("world_nexus"))
                return combat.dawnwatchEnabled()?"Bước qua cổng Tầng 1 tại Nexus (-36, 100, 50) để đến sân tập."
                        :"Từ Nexus, gõ /ashen valthera để đến sân tập Tầng 1.";
            return "Hướng dẫn Tầng 1 • Đến Valthera để tập đánh và né. Dùng /ashen profile để xem tiến độ.";
        }
        if (!ready || !combat.managed(p.getWorld())
                || p.getGameMode() != GameMode.SURVIVAL && p.getGameMode() != GameMode.ADVENTURE) return null;
        var guide=valthera==null?null:valthera.huntGuide(p);
        var at=p.getLocation();
        String hint=training.fieldHint(life,row.generation(),combat.safe(p),
                guide==null?null:guide.practiceDirection(at.getX(),at.getZ()));
        if (hint != null) readingTraining(life);
        return hint;
    }

    private void train(Life life, ValtheraTraining.Step step) {
        if (training == null || !isAdmitted(life) || !resourcesReady(life)) return;
        Player p = online(life);
        if (p == null || !"floor_01_valthera".equals(p.getWorld().getName())
                || !combat.managed(p.getWorld()) || combat.safe(p)
                || p.getGameMode() != GameMode.SURVIVAL && p.getGameMode() != GameMode.ADVENTURE) return;
        CharacterData row = combat.data(p);
        if (row == null || !CharacterManager.trainingEligible(row, row.generation())) return;
        long generation = row.generation();
        var result = training.advance(life, generation, step);
        if (result != ValtheraTraining.Result.NONE) readingTraining(life);
        switch (result) {
            case STARTED -> {
                String hint=trainingHint(p);
                if(hint!=null)p.sendMessage(hint);
            }
            case NEED_BLADE -> p.sendMessage("Đã né thành công. Dùng kiếm ô 1 đánh trúng quái.");
            case NEED_DODGE -> p.sendMessage("Đã đánh trúng quái. Chọn ô 1 và nhấn F để né.");
            case SUBMIT -> combat.plugin.getCharacterManager()
                    .completeValtheraTraining(life.id(), generation, life.session().sessionEpoch(),
                            combat.plugin.getConfig().getBoolean("progression.valthera-smith-grant", false))
                    .whenComplete((ok, failure) -> {
                        if (failure != null) combat.plugin.getLogger().log(java.util.logging.Level.SEVERE,
                                "Could not confirm Valthera training", failure);
                        sessions.post(combat.mailbox, life, () -> {
                            Player current = online(life);
                            if (current == null || !isAdmitted(life)) return;
                            CharacterData latest = combat.data(current);
                            if (latest == null || latest.generation() != generation) return;
                            readingTraining(life);
                            if (ok != null && ok.completed() && latest.isTutorialCompleted()) {
                                if (ok.awarded()) {
                                    current.sendMessage(ChatNotice.REWARD.line("Tập luyện §e+150 vàng §f· 4 Ashen Iron Shard · 2 Mossy Stone Core"));
                                    current.sendMessage("Gõ /ashen blacksmith để rèn hoặc /ashen blacksmith cost rồi nhấn Tab.");
                                }
                                current.sendMessage(JourneyNotice.trained(!latest.hasPlayerClass() &&
                                        current.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_CLASS)));
                            } else {
                                training.unconfirmed(life,generation);
                                current.sendMessage("Chưa xác nhận được hướng dẫn. Kiểm tra /ashen profile trước khi thử lại ở phiên sau.");
                            }
                        });
                    });
            case NONE -> { }
        }
    }

    private void tutorial(Actor actor) {
        Life l=actor.life();long now=combat.life.clock.monotonicNanos();var cd=tutorialCd.get(l.id());
        if(combat.life.castLocked(l.session()) || combat.life.staggered(l.session())
                || bridge.casts().executor().effects().encounterCastLocked(l) || (cd!=null && cd.isActiveAt(now)))return;
        var profile=catalog.get("basic_vanguard");
        var blade=new SkillDefinition("tutorial_blade",profile.ownerType(),"",1,profile.behavior(),SkillDefinition.Resource.NONE,
                0,profile.cooldownSec(),0,0,0,1,1,"STR","PHYSICAL",8,1,profile.range(),0,0,false,false,false,false,false,
                profile.phases(),Map.of());
        var c=new Cast(UUID.randomUUID(),actor,blade);
        tutorialCd.put(l.id(),BasicAttackRules.nextAttack(blade,actor.stat("AGI"),now));bridge.committed(c);track(c);
        var foes=bridge.enemies(c,SkillPhase.Kind.MELEE,0,blade.range(),0,0);
        if(foes.isEmpty())return;
        var t=foes.getFirst();
        var formula=new DamageInput(DamageType.PHYSICAL,new DamageInput.Power(BasicAttackRules.weaponPower(actor.level()),actor.stat("STR"),1),
                new DamageInput.Armor(t.defense(),t.resistance(),0,0),new DamageInput.Element(0,0),
                new DamageInput.Critical(true,actor.stat("CRIT"),RaceModifierResolver.critMultiplier(actor.race()),0),
                List.of(-bridge.casts().executor().effects().strongest(l.id(),"valthera-weaken")),List.of(),false,false,false);
        double roll=scene.roll();var calc=new DamageCalculator();var damage=calc.calculate(formula,roll);
        var key=new HitReport.ImpactId(c.id(),SkillPhase.Kind.MELEE,0,t.id());
        var outcome = bridge.resolve(new Impact(key,c,t,"PHYSICAL",damage.finalDamage(),damage.finalDamage(),damage.critical(),
                blade.poisePerHit(actor.level()),true,true,false,formula,roll));
        if (training != null && outcome.committed() && ValtheraTraining.counts(l, outcome.report()))
            train(l, ValtheraTraining.Step.BLADE);
    }
    @EventHandler(priority=EventPriority.HIGH) public void interact(PlayerInteractEvent e) {
        clickEvent(e,(left,main)->main?input(e.getPlayer(),left,true):marked(e.getItem()));
    }
    public static void clickEvent(PlayerInteractEvent e,java.util.function.BiPredicate<Boolean,Boolean> input) {
        // Air interactions can start with useInteractedBlock DENY even when item use is permitted.
        if(e.useItemInHand()==Event.Result.DENY)return;
        Action a=e.getAction();boolean left=a==Action.LEFT_CLICK_AIR || a==Action.LEFT_CLICK_BLOCK;
        if(!left && a!=Action.RIGHT_CLICK_AIR && a!=Action.RIGHT_CLICK_BLOCK)return;
        if(input.test(left,e.getHand()==EquipmentSlot.HAND))e.setCancelled(true);
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void interactEntity(PlayerInteractEntityEvent e) {
        // Both interact-at and ordinary clicks precede quest handling. Leave cancellation to the giver.
        if (valthera!=null && valthera.questGiver(e.getRightClicked())) return;
        entityClick(e,(left,main)->main?input(e.getPlayer(),left,true):marked(e.getPlayer().getInventory().getItem(e.getHand())));
    }
    static void entityClick(PlayerInteractEntityEvent e,java.util.function.BiPredicate<Boolean,Boolean> input) {
        if(!e.isCancelled() && input.test(false,e.getHand()==EquipmentSlot.HAND))e.setCancelled(true);
    }
    @EventHandler(priority=EventPriority.HIGH,ignoreCancelled=true)
    public void interactAtEntity(PlayerInteractAtEntityEvent e) { interactEntity(e); }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true) public void pickup(EntityPickupItemEvent e) {
        if(e.getEntity() instanceof Player player)synced.remove(player.getUniqueId());
    }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void transferred(org.bukkit.event.inventory.InventoryClickEvent e) {
        // Vanilla quick-move can fill an empty reserved slot while a race/class choice is pending.
        if(e.isShiftClick())synced.remove(e.getWhoClicked().getUniqueId());
    }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void inventoryOpened(org.bukkit.event.inventory.InventoryOpenEvent event) {
        if (event.getPlayer() instanceof Player player && event.getInventory().getHolder()
                instanceof com.ashenrealms.rpg.gui.AshenGuiHolder holder && holder.coversInventory(player))
            panelOpened.add(player.getUniqueId());
    }
    private void applyCover(Player player,List<SkillHotbar.Binding> plan) {
        UUID id=player.getUniqueId();
        var hide=io.papermc.paper.datacomponent.DataComponentTypes.HIDE_TOOLTIP;
        for(int slot=0;slot<7;slot++) {
            ItemStack stack=player.getInventory().getItem(slot);
            var binding=plan.get(slot);
            if (!items.tooltipTarget(stack,binding,id,issuances.get(id),slot) || stack.hasData(hide)) continue;
            stack.setData(hide);
            coveredIcons.computeIfAbsent(id,ignored -> new SkillHotbar.Binding[7])[slot]=binding;
        }
    }
    private void releaseCover(Player player) {
        UUID id=player.getUniqueId();
        panelOpened.remove(id);
        var hidden=coveredIcons.remove(id);
        if (hidden==null) return;
        var hide=io.papermc.paper.datacomponent.DataComponentTypes.HIDE_TOOLTIP;
        for(int slot=0;slot<hidden.length;slot++) {
            if (hidden[slot]==null) continue;
            ItemStack stack=player.getInventory().getItem(slot);
            if (items.tooltipTarget(stack,hidden[slot],id,issuances.get(id),slot) && stack.hasData(hide))
                stack.unsetData(hide);
        }
    }
    @EventHandler(priority=EventPriority.MONITOR) public void inventoryClosed(org.bukkit.event.inventory.InventoryCloseEvent e) {
        if (e.getPlayer() instanceof Player player) releaseCover(player);
        synced.remove(e.getPlayer().getUniqueId());
    }
    @EventHandler(priority=EventPriority.MONITOR) public void world(PlayerChangedWorldEvent e) {
        Player p=e.getPlayer();SessionKey key=combat.key(p);boolean ready=admitted.contains(key.uuid());
        if(combat.hud!=null) combat.hud.onWorldTransition(p,sessions.current.get(key.uuid()));
        Life l=join(p,key);
        if(l!=null && (!ready || !publish(l,true))) awaitingWorldLoad.add(key.uuid());
    }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true) public void died(PlayerDeathEvent e) {
        // The WP04 claim retires managed deaths. Vanilla deaths outside combat still end this inventory life.
        if (!combat.managed(e.getEntity().getWorld())) endLife(combat.key(e.getEntity()));
    }
    void respawn(com.destroystokyo.paper.event.player.PlayerPostRespawnEvent e) {
        Player p=e.getPlayer();SessionKey key=combat.key(p);
        var l=join(p,key);sessions.post(combat.mailbox,l,()-> {
            if(!publish(l,true))awaitingWorldLoad.add(key.uuid());
        });
    }
    @EventHandler public void mobRemoved(org.bukkit.event.entity.EntityRemoveEvent e) { scene.retireMob(e.getEntity().getUniqueId()); }
    private void endLife(SessionKey key) {
        Life l = sessions.current.get(key.uuid());
        if (l == null || !l.session().equals(key)) return;
        if (recovery != null) recovery.died(l);
        retire(l);
    }
    void quit(SessionKey key) {
        effects.quit(key);
        party.quit(key);
        guild.quit(key);
        trade.retire(key);
        auction.quit(key);
        Life l = sessions.current.get(key.uuid());
        if (l == null || !l.session().equals(key)) return;
        if (recovery != null) recovery.suspend(l, combat.life.clock.monotonicNanos());
        retire(l);
    }
    private void retire(Life l) { retire(l,false); }
    private void retire(Life l,boolean worldChange) {
        release(()->trade.retire(l.session()));
        release(()->auction.quit(l.session()));
        release(()->guild.retireVisit(l.session()));
        release(()->directory.retire(l));
        if (worldChange && recovery != null) recovery.suspend(l, combat.life.clock.monotonicNanos());
        if(combat.hud!=null) combat.hud.onLifeRetired(l);
        panelOpened.remove(l.id());
        coveredIcons.remove(l.id());
        bridge.clearSession(l);sessions.retire(l,worldChange);scene.retire(l);admitted.remove(l.id());awaitingWorldLoad.remove(l.id());synced.remove(l.id());issuances.remove(l.id());
        recent.values().removeIf(c->c.life().equals(l));receipts.keySet().removeIf(k->k.caster.equals(l.id()) || k.target.equals(l.id()));
        gate.retire(l);
        directoryRequests.remove(l);
        trails.remove(l);
        nexusWalks.remove(l);
        rewards.retire(l);
        trainingHud.retire(l);
        if (training != null) training.retire(l);
        if (recovery != null) recovery.retire(l);
        tutorialCd.remove(l.id());
        Player p=Bukkit.getPlayer(l.id());if(p!=null) {setSpeed(p,1);items.clean(p,0);}
    }
    @Override public void close() {
        rewards.clear();
        release(trainingHud::close);
        release(directory::close);
        release(party::close);
        directoryRequests.clear();panelOpened.clear();coveredIcons.clear();
        trails.clear();
        nexusWalks.clear();
        if(valthera!=null) release(valthera);
        effects.clear();enemyCues.clear();cues.clear();open=false;combat.skills=null;scene.summons.clear();
        release(bridge::close);
        if(timer!=null)release(timer::cancel);
        if(extension!=null)release(extension);
        for(Runnable action:detach)release(action::run);
        release(()->combat.plugin.getStatManager().unregisterListener(observer));
        release(()->HandlerList.unregisterAll(this));
        release(()->HandlerList.unregisterAll(hunger));
        release(()->HandlerList.unregisterAll(inventory));
        for(Life life:List.copyOf(sessions.current.values()))release(()->retire(life));
        for(UUID id:scene.trackedMobs())release(()->{
            if(PaperSkillScene.entity(id) instanceof LivingEntity mob)setSpeed(mob,1);
            scene.retireMob(id);
        });
    }
    private void release(AutoCloseable action) {
        try { action.close(); }
        catch(Exception ex) { combat.plugin.getLogger().log(java.util.logging.Level.SEVERE,"Failed to release skill state",ex); }
    }
}
