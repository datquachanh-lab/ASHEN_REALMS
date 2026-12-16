package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.resources.PassiveRecovery;
import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.stats.*;
import org.bukkit.*;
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
    private final StatConfig stats;
    private final ClassModifierRegistry classes;
    private final SkillCatalog catalog;
    private final TrainingGate gate = new TrainingGate();
    private final ValtheraTraining training;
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
    private final CastCue cues=new CastCue();
    private final Map<UUID,Cast> recent=new HashMap<>();
    private final Map<UUID,CombatClock.Deadline> tutorialCd=new HashMap<>();
    private final StatChangeListener observer;
    private final List<Runnable> detach=new ArrayList<>();
    private AutoCloseable extension;
    private BukkitTask timer;
    private boolean open;
    private PaperSkills(PaperCombat combat,SkillCatalog catalog,StatConfig stats,ClassModifierRegistry classes) {
        this.combat=combat;this.catalog=catalog;this.stats=stats;this.classes=classes;layout=new SkillHotbar(catalog);
        training = combat.plugin.getConfig().getBoolean("progression.valthera-training", false)
                ? new ValtheraTraining() : null;
        scene=new PaperSkillScene(combat,sessions.current);items=new PaperHotbar(combat.plugin);
        inventory=new SkillInventoryListener(items::marked,items::generated);speedKey=new NamespacedKey(combat.plugin,"skill_movement");
        bridge=new CombatSkillBridge(catalog,combat.life,combat.hits(),combat.plugin.getResourceManager(),scene.registry,scene);
        recovery = combat.plugin.getConfig().getBoolean("progression.passive-recovery", false)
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
                public boolean safe(Player p) { return false; }
                public SessionKey bond(SessionKey key) {
                    return s.bridge.casts().executor().redirect(key.uuid(),1,false).map(SkillExecutor.Redirect::warden)
                            .map(s.sessions.current::get).map(Life::session).orElse(null);
                }
            });
            s.detach.add(combat.hits().observe(s::afterHit));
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
            pm.registerEvents(s.inventory,combat.plugin);pm.registerEvents(s,combat.plugin);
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
            refresh(p);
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
    boolean ready(Player p) { return admitted.contains(p.getUniqueId()) && online(sessions.current.get(p.getUniqueId()))!=null; }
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
                () -> canRecover(life, p, generation), type -> bridge.reserved(life, type));
    }

    private void tick() {
        if(!open)return;
        bridge.advance();scene.prune();int tick=Bukkit.getCurrentTick();
        cues.tick(tick,this::online);
        if (recovery != null && tick % 20 == 0) recovery.prune(combat.life.clock.monotonicNanos());
        earlyBasic.clear();
        receipts.values().removeIf(r->r.tick!=tick);
        recent.values().removeIf(c->bridge.ownership(c).isEmpty() && bridge.casts().windup(c.life().session())==null);
        for(Life l:List.copyOf(sessions.current.values())) {
            Player p=online(l);
            if(p!=null && awaitingWorldLoad.contains(l.id()) && !sessions.loading(l)) {
                publish(l,true);
            }
            if(p!=null)refresh(p);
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
        if(e instanceof LivingEntity mob)publishMobHit(mob,r,publishingMob,scene::publishing);
    }
    static void publishMobHit(LivingEntity mob,HitReport hit,Set<UUID> writing,
                              java.util.function.BiConsumer<UUID,Double> observed) {
        UUID id=hit.targetId();
        if(mob.isDead() || !writing.add(id))return;
        try {
            double hp=Math.max(0,mob.getHealth()-hit.appliedHp());
            observed.accept(id,hp);
            mob.setHealth(hp);
        } finally { writing.remove(id); }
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
                combat.plugin.getResourceManager().getMax(id,ResourceType.HP),0,values);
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
    private boolean canDepart(Player p, Life life, long generation) {
        if (training == null || !combat.trainingGateEnabled() || !isAdmitted(life)
                || !resourcesReady(life) || online(life) != p || !p.hasPermission("ashenrpg.profile")
                || !p.getWorld().getName().equals("world_nexus") || p.isInsideVehicle()
                || !p.getPassengers().isEmpty() || p.isGliding() || p.isFlying() || p.isSleeping()
                || p.getGameMode() != GameMode.SURVIVAL && p.getGameMode() != GameMode.ADVENTURE
                || !CharacterManager.trainingEligible(combat.data(p), generation)
                || combat.plugin.getWeapons() == null || combat.plugin.getWeapons().travelBlocked(life.id())
                || combat.life.castLocked(life.session()) || immobilized(life.id())) return false;
        var status = combat.life.peekStatus(life.session(), combat.life.clock.monotonicNanos());
        return status.alive() && !status.deathPending() && status.combatTagRemainingNanos() == 0
                && status.rootRemainingNanos() == 0 && status.stunRemainingNanos() == 0;
    }

    void enterTraining(Player p) {
        Life life = sessions.current.get(p.getUniqueId());
        CharacterData row = combat.data(p);
        long generation = row == null ? 0 : row.generation();
        if (!canDepart(p, life, generation)) {
            p.sendMessage("Cổng chỉ dành cho nhân vật sẵn sàng tại Nexus, chưa hoàn thành hướng dẫn Tầng 1.");
            return;
        }
        var request = gate.begin(life, generation, combat.life.clock.monotonicNanos());
        if (request == null) {
            p.sendMessage("Đang kiểm tra quyền vào Valthera.");
            return;
        }
        combat.plugin.getCharacterManager().mayEnterTraining(life.id(), generation, life.session().sessionEpoch())
                .whenComplete((allowed, error) -> sessions.post(combat.mailbox, life, () -> {
                    if (!gate.finish(request, combat.life.clock.monotonicNanos())) return;
                    Player current = online(life);
                    if (current == null) return;
                    if (error != null || !Boolean.TRUE.equals(allowed) || !canDepart(current, life, generation)) {
                        current.sendMessage("Chưa xác minh được quyền vào Valthera. Bạn vẫn ở Nexus.");
                        return;
                    }
                    Location target = combat.trainingSpawn();
                    if (target == null) {
                        current.sendMessage("Điểm đến Valthera chưa sẵn sàng. Hãy báo quản trị viên.");
                        return;
                    }
                    if (!current.teleport(target, PlayerTeleportEvent.TeleportCause.PLUGIN)) {
                        current.sendMessage("Dịch chuyển đã bị hủy.");
                    }
                }));
    }

    private void readingTraining(Life life) {
        var hud = combat.hud;
        if (hud != null) hud.actionBar().readingChat(life);
    }

    String trainingHint(Player p) {
        if (training == null || !open) return null;
        CharacterData row = combat.data(p);
        if (row == null || !CharacterManager.trainingEligible(row, row.generation())) return null;
        Life life = sessions.current.get(p.getUniqueId());
        boolean ready = isAdmitted(life) && resourcesReady(life) && online(life) == p;
        if (!"floor_01_valthera".equals(p.getWorld().getName())) {
            if (ready) readingTraining(life);
            if (ready && combat.trainingGateEnabled() && p.getWorld().getName().equals("world_nexus"))
                return "Từ Nexus, gõ /ashen valthera để đến sân tập Tầng 1.";
            return "Hướng dẫn Tầng 1 • Đến Valthera để tập đánh và né. Dùng /ashen profile để xem tiến độ.";
        }
        if (!ready || !combat.managed(p.getWorld()) || combat.safe(p)
                || p.getGameMode() != GameMode.SURVIVAL && p.getGameMode() != GameMode.ADVENTURE) return null;
        String hint = training.hint(life, row.generation());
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
            case STARTED -> p.sendMessage("Valthera • Dùng kiếm ô 1 đánh trúng quái và nhấn F để né. Hoàn thành cả hai trước khi chết, đổi thế giới hoặc thoát.");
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
                                    current.sendMessage("Thưởng tập luyện • 150 vàng, 4 Ashen Iron Shard, 2 Mossy Stone Core.");
                                    current.sendMessage("Gõ /ashen blacksmith để rèn hoặc /ashen blacksmith cost rồi nhấn Tab.");
                                }
                                current.sendMessage("Đã hoàn thành hướng dẫn Valthera. Gõ /ashen class để xem các lớp nhân vật.");
                            } else {
                                current.sendMessage("Chưa xác nhận được hướng dẫn. Kiểm tra /ashen profile trước khi thử lại ở phiên sau.");
                            }
                        });
                    });
            case NONE -> { }
        }
    }

    private void tutorial(Actor actor) {
        Life l=actor.life();long now=combat.life.clock.monotonicNanos();var cd=tutorialCd.get(l.id());
        if(combat.life.castLocked(l.session()) || combat.life.staggered(l.session()) || (cd!=null && cd.isActiveAt(now)))return;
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
                List.of(),List.of(),false,false,false);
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
        Life l = sessions.current.get(key.uuid());
        if (l == null || !l.session().equals(key)) return;
        if (recovery != null) recovery.suspend(l, combat.life.clock.monotonicNanos());
        retire(l);
    }
    private void retire(Life l) { retire(l,false); }
    private void retire(Life l,boolean worldChange) {
        if (worldChange && recovery != null) recovery.suspend(l, combat.life.clock.monotonicNanos());
        if(combat.hud!=null) combat.hud.onLifeRetired(l);
        panelOpened.remove(l.id());
        coveredIcons.remove(l.id());
        bridge.clearSession(l);sessions.retire(l,worldChange);scene.retire(l);admitted.remove(l.id());awaitingWorldLoad.remove(l.id());synced.remove(l.id());issuances.remove(l.id());
        recent.values().removeIf(c->c.life().equals(l));receipts.keySet().removeIf(k->k.caster.equals(l.id()) || k.target.equals(l.id()));
        gate.retire(l);
        if (training != null) training.retire(l);
        if (recovery != null) recovery.retire(l);
        tutorialCd.remove(l.id());
        Player p=Bukkit.getPlayer(l.id());if(p!=null) {setSpeed(p,1);items.clean(p,0);}
    }
    @Override public void close() {
        panelOpened.clear();coveredIcons.clear();
        cues.clear();open=false;combat.skills=null;scene.summons.clear();
        release(bridge::close);
        if(timer!=null)release(timer::cancel);
        if(extension!=null)release(extension);
        for(Runnable action:detach)release(action::run);
        release(()->combat.plugin.getStatManager().unregisterListener(observer));
        release(()->HandlerList.unregisterAll(this));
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
