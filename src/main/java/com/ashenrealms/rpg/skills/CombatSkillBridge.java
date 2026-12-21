package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.DamageInput;
import java.util.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

/** Single owner-thread entry point for RPG skill impacts. Scene supplies immutable geometry and life snapshots. */
public final class CombatSkillBridge implements WorldPort,Ledger,Sink,AutoCloseable {
    public interface Scene {
        default boolean ascended(){return false;}
        Life lifeOf(UUID id);
        default void supported(Cast c,UUID target,double gain) {}
        default void watchBash(NonPlayerTarget target, Runnable onInterrupt) {}
        default boolean chestContact(Cast c,NonPlayerTarget target) { return false; }
        default boolean frontContact(Cast c,NonPlayerTarget target) { return false; }
        CombatTarget target(UUID id);
        Target playerView(PlayerTarget player);
        List<CombatCandidate> candidates(Cast c,SkillPhase.Kind phase,int n,double range,double radius,double angle);
        /** Fresh line/shape and policy check, including DoT eligibility, at the actual impact. */
        CombatCandidate inspect(Cast c,CombatTarget target,SkillPhase.Kind phase,int ordinal);
        Blink blink(Life life,double range);
        double distance(UUID a,UUID b);
        double roll();
        boolean partyAvailable(Life life);
        List<Target> partyMembers(Life life);
        default UUID encounter(Life owner,UUID target){return null;}
        boolean insideZone(Cast c,UUID recipient,int n);
        boolean stunned(UUID id);
        void effect(Cast c,UUID id,Effect effect,double amount,double seconds);
        void cleanse(Cast c,UUID id,List<String> removed);
    }
    public record Resolution(boolean cancelVanilla,boolean committed,HitReport report) {}
    private record Pin(CombatTarget target,Life life) {}
    private record Hold(Life owner,CharacterResources entry,ResourceType type,double amount) {}
    private static final class Flight {
        final Cast cast;
        final CombatClock.Deadline expiry;
        boolean contactShown;
        final Map<UUID,Pin> targets=new HashMap<>();
        final Map<HitReport.ImpactId,Boolean> ownership=new HashMap<>();
        Flight(Cast cast,CombatClock clock) { this.cast=cast; expiry=clock.deadlineAfter(30_000_000_000L); }
    }
    private final Scene scene;
    private final CombatLife life;
    private final CombatHits.SkillWriter writer;
    private final ResourceManager resources;
    private final NonPlayerCombatRegistry registry;
    private final MobCombatSink mobs;
    private final CastArbiter casts;
    private final List<Runnable> detach=new ArrayList<>();
    private final Map<UUID,Flight> flights=new HashMap<>();
    private final Map<UUID,Hold> holds=new HashMap<>();
    private java.util.function.BiConsumer<Life, PassiveRecovery.Event> recovery;

    public void observeRecovery(java.util.function.BiConsumer<Life, PassiveRecovery.Event> listener) {
        recovery = listener;
    }

    public boolean reserved(Life owner, ResourceType type) {
        for (Hold h : holds.values()) if (h.owner.equals(owner) && h.type == type) return true;
        return false;
    }
    private boolean closed;
    public CombatSkillBridge(SkillCatalog catalog,CombatLife life,CombatHits hits,ResourceManager resources,
                             NonPlayerCombatRegistry registry,Scene scene) {
        this.life=life; this.resources=resources; this.registry=registry; this.scene=scene;
        mobs=new MobCombatSink(registry,life.clock);
        casts=new CastArbiter(life.clock,catalog,this,this,this);
        writer=hits.bind(this::defense,this::hit);
        detach.add(writer::close);
        detach.add(hits.observe(casts.executor()::onHit));
        detach.add(life.shields().observe(n -> casts.executor().onShield(n.event())));
        detach.add(life.observeRetirement((key,death) -> {
            Life owner=scene.lifeOf(key.uuid());
            if (owner!=null && owner.session().equals(key)) {
                if (death) casts.onDeath(owner); else casts.clearSession(owner);
                flights.values().removeIf(f -> f.cast.life().equals(owner));
            }
        }));
        detach.add(life.observeDodge(key -> {
            Life owner=lifeOf(key.uuid()); if (owner!=null && owner.session().equals(key)) casts.dodge(owner,true);
        }));
    }
    public CastArbiter casts() { return casts; }
    private CombatHits.Defense defense(SessionKey key) {
        Life victim=lifeOf(key.uuid());
        var token=casts.windup(key);
        return new CombatHits.Defense() {
            public SessionKey bondRecipient() {
                return casts.executor().redirect(key.uuid(),1,false).map(redirect -> scene.lifeOf(redirect.warden()))
                        .map(Life::session).orElse(null);
            }
            public DamageInput modifiers(CombatHits.HitContext c,DamageInput input) {
                var effects=casts.executor().effects(); UUID id=key.uuid();
                var reductions=new ArrayList<>(input.incomingReductions());
                for (String name:List.of("wall","mountain","sanctuary","unbreakable")) reductions.add(effects.strongest(id,name));
                var outgoing=new ArrayList<>(input.outgoingBonuses());
                boolean redirect=c.skill().equals("redirected_bond");
                if (c.source()!=null && !redirect) outgoing.add(effects.strongest(c.source(),"human")
                        -effects.strongest(c.source(),"valthera-weaken"));
                var armor=input.armor();
                var effective=new DamageInput.Armor(armor.defense()*(1+effects.strongest(id,"vow-def"))*(1-effects.strongest(id,"def-down")),
                        armor.resistance()*(1+effects.strongest(id,"vow-res")+effects.strongest(id,"sacred-res")),armor.penetrationPct(),armor.penetrationFlat());
                var critical=input.critical(); var element=input.element();
                String race=scene.target(id) instanceof PlayerTarget p?scene.playerView(p).race():"";
                double fire=0;
                if (!redirect && c.source()!=null && scene.target(c.source()) instanceof PlayerTarget attacker) {
                    String sourceRace=scene.playerView(attacker).race();
                    critical=new DamageInput.Critical(critical.canCrit(),
                            critical.stat()+effects.strongest(c.source(),"predator"),critical.baseMultiplier()
                                +RaceModifierResolver.critMultiplier(sourceRace)-1.5,critical.bonus());
                    fire=RaceModifierResolver.fireBonus(sourceRace,c.element());
                }
                return new DamageInput(input.type(),input.power(),effective,
                        new DamageInput.Element(element.bonus()+fire,
                                element.resistance()+RaceModifierResolver.frostResistance(race,c.element())),
                        critical,outgoing,reductions,input.hasUltimate() || effects.strongest(id,"unbreakable")>0,input.evaded(),input.blocked());
            }
            public boolean casting() { return token!=null && token.state()==CastArbiter.State.WINDUP; }
            public double poiseReduction() {
                return Math.max(casts.windupPoiseDr(key),casts.executor().poiseReduction(key.uuid()));
            }
            public boolean poiseImmune() { return casts.executor().effects().strongest(key.uuid(),"poise-immune")>0; }
            public boolean parry(CombatHits.HitContext c) {
                return victim!=null && victim.session().equals(key)
                        && casts.executor().parryReduction(victim,c.id(),c.canParry(),false,c.riposte())>0;
            }
            public void committed(HitReport r) {
                if (victim==null || !victim.session().equals(key)) return;
                casts.executor().incoming(victim,r,result -> {
                    if (token!=null && r.castInterrupted()) casts.stagger(token,result.castInterrupted()?result:
                            new StaggerResult(false,0,0,true,.5,2_000_000_000L));
                });
            }
        };
    }
    @Override public boolean ascended(){return !closed && scene.ascended();}
    public boolean current(Life owner) { return !closed && life.alive(owner.session()) && owner.equals(scene.lifeOf(owner.id())); }
    public Life lifeOf(UUID id) { return scene.lifeOf(id); }
    public long nonPlayerGeneration(UUID id) {
        return scene.target(id) instanceof NonPlayerTarget mob?mob.generation():-1;
    }
    public OptionalLong lastSuccessfulDodge(Life owner) { return life.lastDodgeNanos(owner.session()); }
    public Blink blinkDestination(Life owner,double range) { return scene.blink(owner,range); }
    public void committed(Cast c) {
        if (current(c.life()) && flights.putIfAbsent(c.id(),new Flight(c,life.clock)) == null
                && recovery != null && c.skill().slot() != 1) {
            // Only confirmed non-basic casts start the opt-in combat recovery window.
            life.tag(c.life().session());
            recovery.accept(c.life(), PassiveRecovery.Event.COMBAT_CAST);
        }
    }
    private boolean alive(CombatTarget target) {
        if (target==null || !target.equals(scene.target(target.id()))) return false;
        if (target instanceof NonPlayerTarget mob) return registry.alive(mob);
        Life owner=lifeOf(target.id());
        return owner!=null && owner.world().toString().equals(target.worldId())
                && owner.session().equals(((PlayerTarget)target).session()) && current(owner) && resources.hasActiveEntry(target.id());
    }
    private boolean usable(Flight flight) {
        return flight!=null && current(flight.cast.life()) && flight.expiry.isActiveAt(life.clock.monotonicNanos());
    }
    private Pin pin(CombatTarget target) { return new Pin(target,target instanceof PlayerTarget?lifeOf(target.id()):null); }
    private boolean same(Flight flight,CombatTarget target) {
        Pin old=flight.targets.get(target.id()); return alive(target) && (old==null || old.equals(pin(target)));
    }
    public List<Target> enemies(Cast c,SkillPhase.Kind phase,int n,double range,double radius,double angle) {
        Flight flight=flights.get(c.id());
        if (!usable(flight)) return List.of();
        var contacts=CombatCandidate.select(scene.candidates(c,phase,n,range,radius,angle),c.life().world().toString(),
                Integer.MAX_VALUE,t -> !t.id().equals(c.life().id()) && same(flight,t));
        List<Target> result=new ArrayList<>();
        for (var contact:contacts) {
            var target=contact.target();
            flight.targets.putIfAbsent(target.id(),pin(target));
            if (target instanceof NonPlayerTarget mob) {
                var pool=registry.snapshot(mob).orElseThrow();
                result.add(new Target(target.id(),target.kind(),"",pool.armor(),pool.resistance(),pool.maxHp(),pool.hp()/pool.maxHp(),contact.distance()));
            } else {
                Target t=scene.playerView((PlayerTarget)target);
                result.add(new Target(t.id(),t.kind(),t.race(),t.defense(),t.resistance(),t.maxHp(),t.hpFraction(),contact.distance()));
            }
        }
        return List.copyOf(result);
    }
    public Target self(Actor actor) { return scene.playerView(new PlayerTarget(actor.life().session(),actor.life().world().toString())); }
    public boolean partyAvailable(Life owner) { return scene.partyAvailable(owner); }
    public List<Target> partyMembers(Life owner) { return List.copyOf(scene.partyMembers(owner)); }
    public UUID encounter(Life owner,UUID target){return scene.encounter(owner,target);}
    public double distance(UUID a,UUID b) { return scene.distance(a,b); }
    public double hpFraction(UUID id) {
        if (scene.target(id) instanceof PlayerTarget && resources.hasActiveEntry(id))
            return resources.getCurrent(id,ResourceType.HP)/resources.getMax(id,ResourceType.HP);
        return scene.target(id) instanceof NonPlayerTarget mob?registry.snapshot(mob).map(s->s.hp()/s.maxHp()).orElse(0.):0;
    }
    public double critRoll() { return scene.roll(); }
    public boolean stunned(UUID id) {
        if (scene.target(id) instanceof NonPlayerTarget mob)
            return registry.snapshot(mob).map(NonPlayerCombatRegistry.Snapshot::stunned).orElse(false) || scene.stunned(id);
        return casts.executor().effects().strongest(id,"control-STUN")>0 || scene.stunned(id);
    }
    public boolean inGroundZone(Cast c,UUID id,int n) { return scene.insideZone(c,id,n); }
    public boolean liveTarget(UUID id,UUID world) {
        CombatTarget t=scene.target(id); return t!=null && t.worldId().equals(world.toString()) && alive(t);
    }
    public boolean reserve(Life owner,UUID token,SkillDefinition.Resource type,long quote) {
        ResourceType pool=ResourceType.valueOf(type.name());
        var entry=resources.getResources(owner.id()).orElse(null);
        if (!current(owner) || entry==null || holds.containsKey(token) || !resources.consume(owner.id(),pool,quote).isSuccess()) return false;
        holds.put(token,new Hold(owner,entry,pool,quote)); return true;
    }
    public void settle(UUID token,double charge) {
        Hold h=Objects.requireNonNull(holds.remove(token),"Unknown hold");
        if (charge<h.amount && resources.getResources(h.owner.id()).orElse(null)==h.entry)
            resources.restore(h.owner.id(),h.type,h.amount-charge);
        if (recovery != null && charge > 0 && current(h.owner)
                && resources.getResources(h.owner.id()).orElse(null) == h.entry) {
            if (h.type == ResourceType.MP) recovery.accept(h.owner, PassiveRecovery.Event.SPENT_MP);
            if (h.type == ResourceType.STA) recovery.accept(h.owner, PassiveRecovery.Event.SPENT_STA);
        }
    }
    public void restore(UUID target,SkillDefinition.Resource type,double amount) {
        if (scene.target(target) instanceof PlayerTarget player && alive(player)) resources.restore(target,ResourceType.valueOf(type.name()),amount);
    }
    public HitReport hit(Impact impact) { return resolve(impact).report(); }
    /** Retain the ticket with a managed projectile/event through despawn and cast cleanup. */
    public static final class Ownership {
        private final UUID castId;
        private final Map<HitReport.ImpactId,Boolean> decisions;
        private Ownership(Flight f) { castId=f.cast.id(); decisions=f.ownership; }
        public boolean cancelVanilla(HitReport.ImpactId impact) {
            return castId.equals(impact.castId()) && decisions.getOrDefault(impact,true);
        }
    }
    private HitReport publishingHit;
    private Cast publishingCast;

    /** Exact synchronous publication only. Covers hits inside start(), before Paper tracks the cast. */
    public Optional<Cast> publishingMobCast(HitReport report) {
        return report != null && report == publishingHit && current(publishingCast.life())
                ? Optional.of(publishingCast) : Optional.empty();
    }

    /** Cosmetic only. Consume from the live hit observer, including hits published inside start(). */
    public Optional<Cast> claimContactCue(HitReport report) {
        if (!report.landed() || report.parried() || !(report.appliedHp()>0)) return Optional.empty();
        Flight f=flights.get(report.castId());
        if (f==null || f.contactShown || !f.cast.life().id().equals(report.sourceId())
                || !f.cast.skill().id().equals(report.skillId())
                || !Boolean.TRUE.equals(f.ownership.get(report.impactId())) || !usable(f)) return Optional.empty();
        Pin pin=f.targets.get(report.targetId());
        if (pin==null || pin.target.kind()!=report.targetKind()
                || (pin.life!=null && !pin.life.equals(scene.lifeOf(report.targetId())))) return Optional.empty();
        f.contactShown=true;
        return Optional.of(f.cast);
    }

    public Optional<Ownership> ownership(Cast cast) {
        Flight f=flights.get(cast.id());
        return usable(f) && f.cast.equals(cast)?Optional.of(new Ownership(f)):Optional.empty();
    }
    /** A duplicate returns a filtered receipt. An unowned external event goes back to Vanilla. */
    public Resolution resolve(Impact i) {
        var context=CombatHits.context(i);
        var blocked=CombatHits.rejected(context,i.target().kind(),false);
        Flight f=flights.get(i.cast().id());
        if (f==null || !f.cast.equals(i.cast())) return new Resolution(false,false,blocked);
        if (resources.isCustodyPending(i.cast().life().id())) return new Resolution(true,false,blocked);
        if (!usable(f) || !i.id().castId().equals(i.cast().id()) || !i.id().targetId().equals(i.target().id())) return new Resolution(true,false,blocked);
        Boolean previous=f.ownership.putIfAbsent(i.id(),true);
        if (previous!=null) return new Resolution(previous,false,blocked);
        Pin pin=f.targets.get(i.target().id());
        if (pin==null || !same(f,pin.target)) return new Resolution(true,false,blocked);
        CombatCandidate checked=scene.inspect(f.cast,pin.target,i.id().phase(),i.id().ordinal());
        if (checked!=null && checked.target().equals(pin.target) && !checked.inCombatWorld()) {
            f.ownership.put(i.id(),false);
            return new Resolution(false,false,blocked);
        }
        if (checked==null || !checked.target().equals(pin.target) || !checked.eligible(f.cast.life().world().toString())
                || !usable(f) || !same(f,pin.target)) return new Resolution(true,false,blocked);
        HitReport r;
        if (pin.target instanceof PlayerTarget player) {
            var policy=new CombatHits.Policy(true,false,true,checked.pvpAllowed(),checked.duelAllowed());
            r=writer.player(player.session(),i,policy);
        } else {
            var mob=(NonPlayerTarget)pin.target;
            boolean dot=i.id().phase()==SkillPhase.Kind.DOT;
            var phase=i.id().phase();
            boolean chest=(phase==SkillPhase.Kind.MELEE || phase==SkillPhase.Kind.PROJECTILE)
                    && registry.coreOpen(mob) && scene.chestContact(f.cast,mob);
            boolean direct=phase==SkillPhase.Kind.MELEE || phase==SkillPhase.Kind.PROJECTILE;
            boolean front=direct && registry.guarding(mob) && scene.frontContact(f.cast,mob);
            var loss=mobs.apply(mob,i.damage(),dot?0:i.poise(),i.interruptCast(),"PHYSICAL".equals(i.element()),!dot && i.crit(),chest,
                    context.source(),front,context.basic(),direct);
            r=new HitReport(i.id(),context.skill(),context.basic(),context.source(),mob.kind(),i.element(),false,false,
                    false,!dot && i.crit(),loss.hp(),loss.poise(),loss.stagger(),loss.interrupted());
            HitReport previousHit = publishingHit;
            Cast previousCast = publishingCast;
            publishingHit = r;
            publishingCast = f.cast;
            try { writer.mob(r); }
            finally {
                publishingHit = previousHit;
                publishingCast = previousCast;
            }
            if (mob.kind()==TargetKind.MOB && i.interruptCast() && !r.castInterrupted()
                    && r.landed() && r.appliedHp()>0 && registry.alive(mob)
                    && i.cast().skill().behavior()==SkillBehaviorId.SHIELD_BASH) {
                Life owner=i.cast().life();
                var entry=resources.getResources(owner.id()).orElse(null);
                if (entry!=null) scene.watchBash(mob, new Runnable() {
                    private boolean consumed;
                    public void run() {
                        if (consumed) return;
                        consumed=true;
                        if (current(owner) && resources.hasActiveEntry(owner.id()) && !resources.isCustodyPending(owner.id())
                                && resources.getResources(owner.id()).orElse(null)==entry)
                            casts.executor().nativeInterrupt(r);
                    }
                });
            }
        }
        return new Resolution(true,r.landed(),r);
    }
    private CombatTarget recipient(Cast c,UUID id) {
        var t=scene.target(id); Flight f=flights.get(c.id());
        return usable(f) && t!=null && t.worldId().equals(c.life().world().toString()) && same(f,t)?t:null;
    }
    private CcInput.Kind cc(Effect effect) {
        return switch(effect) { case KNOCKBACK -> CcInput.Kind.KNOCKBACK; case ROOT -> CcInput.Kind.ROOT;
            case SLOW -> CcInput.Kind.SLOW; default -> CcInput.Kind.HARD_CC; };
    }
    @Override public void trackedControl(Cast c, Target target, Effect effect, double amount, double seconds,
                                         ActiveEffectRegistry effects) {
        if (target.kind() != TargetKind.PLAYER ||
                (effect != Effect.STUN && effect != Effect.ROOT && effect != Effect.STAGGER)) {
            Sink.super.trackedControl(c, target, effect, amount, seconds, effects);
            return;
        }
        if (!(recipient(c, target.id()) instanceof PlayerTarget player)) return;
        Life receiver = lifeOf(target.id());
        if (receiver == null || !receiver.session().equals(player.session())) return;
        var input = new CcInput(cc(effect), Math.max(1, ActiveEffectRegistry.nanos(seconds)),
                false, 0, c.skill().poisePerHit(c.actor().level()));
        var deadline = life.acceptSkillControl(player.session(), input);
        if (deadline == null) return;
        var key = ActiveEffectRegistry.key(c, target.id(), ActiveEffectRegistry.Kind.MARK, "control-" + effect.name());
        effects.putBuff(key, amount, deadline.startedAt() + deadline.durationNanos(), true);
        syncControl(receiver, effects);
        scene.effect(c, target.id(), effect, amount, deadline.durationNanos()/1e9);
    }

    public double control(Cast c,Target target,Effect effect,double amount,double seconds) {
        CombatTarget t=recipient(c,target.id()); if (t==null) return 0;
        var input=new CcInput(cc(effect),Math.max(1,ActiveEffectRegistry.nanos(seconds)),t.kind()==TargetKind.BOSS,
                effect==Effect.SLOW?amount:0,c.skill().poisePerHit(c.actor().level()));
        CcResult result=t instanceof PlayerTarget player?life.applyControl(player.session(),input):mobs.control((NonPlayerTarget)t,input);
        if (result.effectiveDuration()>0) scene.effect(c,t.id(),effect,amount,result.effectiveDuration()/1e9);
        return result.effectiveDuration()/1e9;
    }
    public void bossControl(Cast c,Target target,Effect effect,double poise) {
        if (recipient(c,target.id()) instanceof NonPlayerTarget mob && mob.kind()==TargetKind.BOSS)
            mobs.control(mob,new CcInput(cc(effect),1,true,0,poise));
    }
    public void effect(Cast c,UUID id,Effect effect,double amount,double seconds) {
        CombatTarget t=recipient(c,id); if (t==null) return;
        if (effect==Effect.DEF && t instanceof NonPlayerTarget mob && amount<0 && seconds>0) registry.breakAegis(mob);
        if (effect==Effect.HEAL && t instanceof PlayerTarget) {
            double before=resources.getCurrent(id,ResourceType.HP);
            var restored=resources.restore(id,ResourceType.HP,amount*(1-casts.executor().effects().strongest(id,"valthera-wound")));
            if(restored.isSuccess() && !id.equals(c.life().id())){
                double gain=resources.getCurrent(id,ResourceType.HP)-before;
                if(gain>0)scene.supported(c,id,gain);
            }
        }
        else if (effect==Effect.SLOW) {
            var input=new CcInput(CcInput.Kind.SLOW,ActiveEffectRegistry.nanos(seconds),t.kind()==TargetKind.BOSS,amount,0);
            if (t instanceof PlayerTarget player) life.applyControl(player.session(),input);
            else mobs.control((NonPlayerTarget)t,input);
            scene.effect(c,id,effect,amount,seconds);
        } else scene.effect(c,id,effect,amount,seconds);
    }
    public void shield(Cast c,UUID id,UUID correlation,double amount,double seconds) {
        if (recipient(c,id) instanceof PlayerTarget player && amount>0) {
            var grant=new ShieldGrant(c.life().id()+"/"+c.skill().id(),amount,ActiveEffectRegistry.nanos(seconds));
            double gain=life.shields().grant(player.session(),grant,resources.getMax(id,ResourceType.HP),life.clock.monotonicNanos(),
                    correlation,c.life().id(),c.skill().id());
            if(gain>0 && !id.equals(c.life().id()))scene.supported(c,id,gain);
        }
    }
    @Override public boolean tryCleanse(Cast c,UUID target,ActiveEffectRegistry effects,int limit) {
        // Resolve once before mutating the FIFO. No second scene lookup between removal and stun sync.
        CombatTarget recipient = recipient(c,target);
        if (!(recipient instanceof PlayerTarget) || effects != casts.executor().effects()) return false;
        finishCleanse(c,target,recipient,effects.cleanse(target,limit));
        return true;
    }
    public void cleanse(Cast c,UUID target,List<String> removed) {
        CombatTarget recipient = recipient(c,target);
        if (recipient != null) finishCleanse(c,target,recipient,removed);
    }
    void mobControl(Life receiver,String name,double seconds) {
        if (!current(receiver)) return;
        var effects=casts.executor().effects();
        var kind=name.equals("control-ROOT") ? CcInput.Kind.ROOT : CcInput.Kind.HARD_CC;
        var deadline=life.acceptSkillControl(receiver.session(),new CcInput(kind,ActiveEffectRegistry.nanos(seconds),false,0,0));
        if (deadline==null) return;
        var key=new ActiveEffectRegistry.Key(receiver,receiver.id(),ActiveEffectRegistry.Kind.MARK,name);
        effects.extendMark(key,deadline);
        syncControl(receiver,effects);
    }
    private void syncControl(Life receiver, ActiveEffectRegistry effects) {
        life.syncSkillControl(receiver.session(), effects.remainingStun(receiver), effects.remainingRoot(receiver));
    }
    private void finishCleanse(Cast c,UUID target,CombatTarget recipient,List<String> removed) {
        if (recipient instanceof PlayerTarget player && removed.stream().anyMatch(ActiveEffectRegistry::playerControl)) {
            Life receiver = lifeOf(target);
            if (receiver != null && receiver.session().equals(player.session()))
                syncControl(receiver, casts.executor().effects());
        }
        scene.cleanse(c,target,List.copyOf(removed));
    }
    public void advance() {
        life.shields().sweepExpired(life.clock.monotonicNanos()); casts.advance();
        flights.values().removeIf(f -> !usable(f));
    }
    public void clearSession(Life owner) {
        casts.clearSession(owner); flights.values().removeIf(f -> f.cast.life().equals(owner));
    }
    public void close() {
        casts.close(); closed=true; detach.forEach(Runnable::run); detach.clear(); flights.clear();
    }
}
