package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.stats.*;
import java.util.*;
import java.util.function.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.skills.ActiveEffectRegistry.*;
import static com.ashenrealms.rpg.skills.SkillPhase.Kind.*;

/** Executes committed casts on the owning thread. Delayed contacts re-query the target port. */
public final class SkillExecutor implements SkillEventObserver, PassiveEngine.Reactions {
    public record Redirect(UUID warden, double retained, double redirected) {}
    record CastBuffs(double outgoing,boolean predator) {}
    private record Offense(Life source,double outgoing, boolean predator, double resolve, double divine, CombatClock.Deadline lifetime) {}
    static double divineBonus(String element,boolean ascended){
        return ascended ? switch(element){
            case "ARCANE","FIRE","FROST","HOLY","SHADOW" -> .05;
            default -> 0;
        } : 0;
    }
    private final CombatClock clock;
    private final WorldPort world;
    private final Sink sink;
    private final DamageCalculator calculator = new DamageCalculator();
    private final ActiveEffectRegistry effects;
    private final PassiveEngine passives;
    private final SupportKits support;
    private final Map<UUID,Offense> offense = new HashMap<>();
    private final Map<Life,HitReport.ImpactId> offeredParries = new HashMap<>();
    private final Map<UUID,Cast> counters = new HashMap<>(), veils = new HashMap<>();
    private final Map<Life,Map<HitReport.ImpactId,CombatClock.Deadline>> incomingSeen = new HashMap<>();
    private final Map<HitReport.ImpactId,Impact> pending = new HashMap<>();
    private BiConsumer<Life,StaggerResult> interrupts;
    private WeaponPowerBridge weaponPowerBridge = WeaponPowerBridge.legacy();
    private boolean closed;

    SkillExecutor(CombatClock clock,WorldPort world,Ledger ledger,Sink sink,CastCooldowns cooldowns) {
        this.clock=clock; this.world=world; this.sink=sink;
        effects=new ActiveEffectRegistry(clock,world);
        passives=new PassiveEngine(clock,world,ledger,cooldowns,effects,this);
        support=new SupportKits(world,sink,effects,passives,cooldowns);
    }
    public void setWeaponPowerBridge(WeaponPowerBridge weaponPowerBridge) {
        this.weaponPowerBridge = Objects.requireNonNull(weaponPowerBridge, "weaponPowerBridge must not be null");
    }
    public WeaponPowerBridge weaponPowerBridge() { return weaponPowerBridge; }
    void interrupts(BiConsumer<Life,StaggerResult> listener) { interrupts=listener; }
    public ActiveEffectRegistry effects() { return effects; }
    public double poiseReduction(UUID target) {
        return Math.max(passives.shieldPoiseDr(target),Math.max(effects.strongest(target,"resolve")*.04,
                effects.strongest(target,"vow-poise")));
    }
    public Optional<Redirect> redirect(UUID target,double incoming,boolean alreadyRedirected) {
        return support.redirect(target,incoming,alreadyRedirected);
    }
    CastBuffs snapshot(Cast c) {
        return new CastBuffs(effects.strongest(c.life().id(),"human")-effects.strongest(c.life().id(),"valthera-weaken"),
                effects.strongest(c.life().id(),"predator")>0);
    }
    void execute(Cast c) { execute(c,snapshot(c)); }
    void execute(Cast c,CastBuffs buffs) {
        if (closed || !world.current(c.life())) return;
        if (c.skill().slot() == 1 && !weaponPowerBridge.resolve(c.actor(), c.skill()).allowed()) return;
        UUID id=c.life().id();
        SkillDefinition s=c.skill();
        world.committed(c);
        passives.register(c);
        offense.put(c.id(),new Offense(c.life(),buffs.outgoing(),buffs.predator(),
                s.behavior()==SkillBehaviorId.HEAVY_STRIKE ? passives.consumeResolve(c) : 0,
                divineBonus(s.element(),world.ascended()),clock.deadlineAfter(nanos(30))));
        switch (s.behavior()) {
            case BASIC_VANGUARD, BASIC_ARCANIST, BASIC_RANGER, BASIC_WARDEN, SHIELD_BASH, HEAVY_STRIKE,
                    FLAME_BURST, FROST_NOVA, DRAGON_ROAR -> primary(c,s.phases().getFirst().kind(),0);
            case ARCANE_BOLT, PRECISE_SHOT -> projectile(c);
            case RAPID_VOLLEY -> {
                for (int arrow=0;arrow<s.hits();arrow++) primary(c,PROJECTILE,arrow);
            }
            case IRON_WALL -> {
                self(c,"wall",Effect.DR,c.param("dr"));
                if (!world.partyAvailable(c.life())) self(c,"wall-kb",Effect.KB_IMMUNE,1);
                for (Target t:contacts(c,UTILITY,0,s.radius(),Integer.MAX_VALUE))
                    if (t.kind()!=TargetKind.PLAYER) sink.effect(c,t.id(),Effect.TAUNT,1,s.durationSec());
            }
            case COUNTER_STANCE -> {
                counters.put(id,c);
                effects.buff(key(c,id,Kind.TEMP_BUFF,"counter"),c.param("parry-reduction"),s.durationSec(),false);
            }
            case UNBREAKABLE -> {
                self(c,"unbreakable",Effect.DR,c.param("dr"));
                self(c,"cc-immune",Effect.CC_IMMUNE,1);
                self(c,"poise-immune",Effect.POISE_IMMUNE,1);
                support.shield(c,world.self(c.actor()),c.actor().maxHp()*c.param("shield-hp-ratio"),false);
                primary(c,DIRECT_AOE,0);
            }
            case ARCANE_SHIELD -> support.shield(c,world.self(c.actor()),c.param("shield-base")
                    +c.param("int-factor")*c.actor().stat("INT")+c.param("wis-factor")*c.actor().stat("WIS"),false);
            case METEOR_FALL -> schedule(c,Kind.PROJECTILE,"meteor-"+c.id(),c.param("descent-sec"),1,1,n -> {
                primary(c,DIRECT_AOE,0);
                schedule(c,Kind.GROUND_ZONE,"meteor-ground",1,1,(int)c.param("ticks"),i ->
                        area(c,DOT,i,c.param("tick-base")*(1+.05*(c.actor().level()-1)),c.param("tick-multiplier"),
                                0,s.radius(),s.aoeTargets()));
            });
            case HUNTER_TRAP -> {
                var trap=key(c,id,Kind.TRAP,"trap");
                double arm=c.param("arm-sec");
                // An armed trap checks one contact set per pump, until the original lifetime expires.
                var life=clock.deadlineAfter(nanos(c.param("lifetime-sec")));
                effects.schedule(trap,arm,.05,1+(int)((c.param("lifetime-sec")-arm)/.05),false,i -> {
                    if (!life.isActiveAt(clock.monotonicNanos())) { effects.remove(trap); return; }
                    List<Target> victims=contacts(c,DIRECT_AOE,i,s.radius(),1);
                    if (!victims.isEmpty()) {
                        effects.remove(trap);
                        hit(c,victims.getFirst(),DIRECT_AOE,0,base(c),s.multiplier(),poise(c));
                    }
                });
            }
            case SHADOW_STEP -> {
                sink.effect(c,id,Effect.TELEPORT,s.range(),0);
                self(c,"blink-speed",Effect.SPEED,c.param("speed-bonus"));
            }
            case RAIN_OF_ARROWS -> schedule(c,Kind.GROUND_ZONE,"rain",c.param("descent-sec"),c.param("wave-sec"),
                    s.hits(),n -> primary(c,GROUND_HIT,n));
            case HEALING_LIGHT, SACRED_SHIELD -> {
                passives.grace(c); support.primary(c,s.behavior()==SkillBehaviorId.SACRED_SHIELD);
            }
            case PURIFYING_WAVE -> { passives.grace(c); support.wave(c); primary(c,DIRECT_AOE,0); }
            case GUARDIAN_BOND -> support.bond(c);
            case DIVINE_SANCTUARY -> schedule(c,Kind.GROUND_ZONE,"sanctuary-zone",1,c.param("tick-sec"),s.hits(),
                    n -> { support.sanctuary(c,n); primary(c,GROUND_HIT,n); });
            case HUMAN_RESOLVE -> self(c,"human",Effect.OUTGOING,c.param("outgoing-bonus"));
            case ELVEN_FOCUS -> { /* The S1 cooldown transaction has already armed Focus. */ }
            case MOUNTAIN_STANCE -> self(c,"mountain",Effect.DR,c.param("dr"));
            case PREDATOR_INSTINCT -> self(c,"predator",Effect.CRIT,c.param("crit-points"));
            case VEIL_OF_SHADOW -> {
                veils.put(id,c); self(c,"veil",Effect.STEALTH,1);
                sink.effect(c,id,Effect.TRAIL,1,c.param("trail-sec"));
                sink.effect(c,id,Effect.LOST_SIGHT,1,c.param("lost-sight-sec"));
            }
            case CELESTIAL_BLESSING -> support.celestial(c);
        }
    }
    private void self(Cast c,String name,Effect effect,double value) {
        support.buff(c,c.life().id(),name,effect,value,c.skill().durationSec());
    }
    private double base(Cast c) {
        if (c.skill().slot() == 1) {
            return weaponPowerBridge.resolve(c.actor(), c.skill()).weaponPower();
        }
        return c.skill().primaryPowerAtLevel(c.actor().level());
    }
    private double poise(Cast c) { return c.skill().poisePerHit(c.actor().level()); }
    private void schedule(Cast c,Kind kind,String name,double delay,double period,int count,IntConsumer run) {
        effects.schedule(key(c,c.life().id(),kind,name),delay,period,count,false,run);
    }
    private List<Target> contacts(Cast c,SkillPhase.Kind phase,int n,double radius,int max) {
        if (closed || !world.current(c.life())) return List.of();
        Set<UUID> unique=new HashSet<>();
        return world.enemies(c,phase,n,c.skill().range(),radius,c.skill().angleDeg()).stream()
                .filter(t -> unique.add(t.id()) && world.liveTarget(t.id(),c.life().world())).limit(max).toList();
    }
    private void projectile(Cast c) {
        var initial=contacts(c,PROJECTILE,0,c.skill().radius(),1);
        if (initial.isEmpty()) return;
        Target aimed=initial.getFirst();
        double delay=world.distance(c.life().id(),aimed.id())/c.param("flight-speed");
        Runnable arrival=() -> contacts(c,PROJECTILE,0,c.skill().radius(),1).stream()
                .filter(t -> t.id().equals(aimed.id())).forEach(t -> hit(c,t,PROJECTILE,0,base(c),c.skill().multiplier(),poise(c)));
        if (delay<=0) arrival.run();
        else effects.schedule(key(c,aimed.id(),Kind.PROJECTILE,c.id().toString()),delay,1,1,false,n -> arrival.run());
    }
    private void primary(Cast c,SkillPhase.Kind phase,int n) {
        area(c,phase,n,base(c),c.skill().multiplier(),poise(c),c.skill().radius(),c.skill().aoeTargets());
    }
    private void area(Cast c,SkillPhase.Kind phase,int n,double base,double mult,double poise,double radius,int max) {
        int index=0;
        List<Target> targets=contacts(c,phase,n,radius,max);
        double arrowRoll=c.skill().behavior()==SkillBehaviorId.RAPID_VOLLEY && !targets.isEmpty()?world.critRoll():Double.NaN;
        for (Target t:targets) {
            double m=c.skill().behavior()==SkillBehaviorId.BASIC_VANGUARD && index>0 ? c.param("secondary-multiplier") : mult;
            hit(c,t,phase,n,base,m,poise,arrowRoll); index++;
        }
    }
    private int pulseOrdinal;
    @Override public void pulse(Cast c,String element,double base,double mult,double poise,double radius,int max) {
        area(c,DIRECT_AOE,++pulseOrdinal,base,mult,poise,radius,max);
    }
    private void hit(Cast c,Target t,SkillPhase.Kind kind,int n,double base,double mult,double poise) {
        hit(c,t,kind,n,base,mult,poise,Double.NaN);
    }
    private void hit(Cast c,Target t,SkillPhase.Kind kind,int n,double base,double mult,double poise,double phaseRoll) {
        Offense snapshot=offense.get(c.id());
        if (snapshot==null || closed || !world.current(c.life()) || !world.liveTarget(t.id(),c.life().world())) return;
        SkillDefinition s=c.skill();
        SkillPhase phase=s.phases().stream().filter(p -> p.kind()==kind).findFirst().orElseThrow();
        double stat=c.actor().stat(s.scalingStat());
        if (s.scalingStat().equals("ADAPTIVE")) stat=Math.max(Math.max(c.actor().stat("STR"),c.actor().stat("INT")),
                Math.max(c.actor().stat("DEX"),c.actor().stat("WIS")));
        double bonus=snapshot.resolve(), critPoints=0;
        if (kind!=DOT) switch (s.behavior()) {
            case FLAME_BURST, FROST_NOVA -> {
                base+=passives.markBonus(c,t.id());
                if (s.behavior()==SkillBehaviorId.FLAME_BURST) bonus+=passives.thermal(c,t.id());
            }
            case HEAVY_STRIKE -> { if (world.stunned(t.id())) bonus+=c.param("stunned-bonus"); }
            case PRECISE_SHOT -> {
                critPoints=c.param("crit-points");
                if (effects.strongest(t.id(),"trapped")>0) bonus+=c.param("trapped-bonus");
            }
            default -> {}
        }
        UUID id=t.id();
        var power=new DamageInput.Power(base,stat,mult);
        var armor=new DamageInput.Armor(t.defense()*(1+effects.strongest(id,"vow-def"))*(1-effects.strongest(id,"def-down")),
                t.resistance()*(1+effects.strongest(id,"vow-res")+effects.strongest(id,"sacred-res")),0,0);
        var elem=new DamageInput.Element(RaceModifierResolver.fireBonus(c.actor().race(),s.element())+snapshot.divine(),
                RaceModifierResolver.frostResistance(t.race(),s.element()));
        var crit=new DamageInput.Critical(phase.canCrit(),RaceModifierResolver.critChance(c.actor().stat("CRIT"),
                snapshot.predator(),critPoints),RaceModifierResolver.critMultiplier(c.actor().race()),0);
        double ultimate=effects.strongest(id,"unbreakable");
        var reductions=List.of(ultimate,effects.strongest(id,"wall"),effects.strongest(id,"mountain"),effects.strongest(id,"sanctuary"));
        var type="PHYSICAL".equals(s.element())?DamageType.PHYSICAL:DamageType.MAGICAL;
        var input=new DamageInput(type,power,armor,elem,crit,List.of(snapshot.outgoing(),bonus),reductions,ultimate>0,false,false);
        double normal=calculator.calculate(new DamageInput(type,power,armor,elem,DamageInput.Critical.disabled(),
                input.outgoingBonuses(),reductions,ultimate>0,false,false),0).finalDamage();
        double roll=phase.canCrit()?(Double.isNaN(phaseRoll)?world.critRoll():phaseRoll):0;
        DamageResult result=calculator.calculate(input,roll);
        double exposed=effects.strongest(id,"exposed");
        if (result.critical() && exposed>0) {
            input=new DamageInput(type,power,armor,elem,crit,List.of(snapshot.outgoing(),bonus,exposed),
                    reductions,ultimate>0,false,false);
            result=calculator.calculate(input,roll);
        }
        deliver(new Impact(new HitReport.ImpactId(c.id(),kind,n,id),c,t,s.element(),result.finalDamage(),normal,
                result.critical(),phase.appliesPoise()?poise:0,phase.canDodge(),phase.canParry(),
                s.behavior()==SkillBehaviorId.SHIELD_BASH && t.kind()!=TargetKind.BOSS,input,roll));
    }
    private void deliver(Impact impact) {
        pending.put(impact.id(),impact);
        try {
            HitReport r=sink.hit(impact);
            if (!r.impactId().equals(impact.id())) throw new IllegalStateException("Mismatched impact receipt");
            onHit(r);
        } finally { pending.remove(impact.id()); }
    }
    void nativeInterrupt(HitReport report) { if (!closed) passives.nativeInterrupt(report); }
    @Override public void onHit(HitReport r) { if (!closed) passives.onHit(r); }
    @Override public void onShield(ShieldGrantEvent e) { if (!closed) passives.onShield(e); }
    @Override public void incoming(HitReport r) {
        Life victim=world.lifeOf(r.targetId());
        if (victim!=null) incoming(victim,r);
    }
    /** External combat adapter supplies the life captured with the incoming hit. */
    public void incoming(Life victim,HitReport r) {
        incoming(victim,r,result -> interrupts.accept(victim,result));
    }
    public void incoming(Life victim,HitReport r,java.util.function.Consumer<StaggerResult> capturedInterrupt) {
        if (closed || !victim.id().equals(r.targetId()) || !world.current(victim)) return;
        if (!r.landed()) { offeredParries.remove(victim,r.impactId()); return; }
        if (incomingSeen.computeIfAbsent(victim,k -> new HashMap<>()).putIfAbsent(r.impactId(),clock.deadlineAfter(nanos(30)))!=null) return;
        breakVeil(victim.id());
        if (offeredParries.remove(victim,r.impactId()) && r.parried()) {
            Cast counter=counters.remove(victim.id());
            if (counter!=null && counter.life().equals(victim) && effects.strongest(victim.id(),"counter")>0) {
                effects.remove(victim.id(),"counter");
                passives.parry(counter);
                primary(counter,DIRECT_AOE,0);
            }
        }
        if (r.staggerResult()!=null) capturedInterrupt.accept(r.staggerResult());
    }
    public double parryReduction(Life victim,HitReport.ImpactId impact,boolean direct,boolean unblockable,boolean riposte) {
        Cast c=counters.get(victim.id());
        if (closed || !direct || unblockable || riposte || impact.phase()==DOT || !impact.targetId().equals(victim.id()) || c==null || !c.life().equals(victim)
                || !world.current(victim) || effects.strongest(victim.id(),"counter")==0) return 0;
        if (incomingSeen.getOrDefault(victim,Map.of()).containsKey(impact)) return 0;
        HitReport.ImpactId offered=offeredParries.putIfAbsent(victim,impact);
        if (offered!=null && !offered.equals(impact)) return 0;
        return c.param("parry-reduction");
    }
    void breakVeil(UUID victim) {
        Cast veil=veils.remove(victim);
        if (veil!=null && effects.strongest(victim,"veil")>0) {
            effects.remove(victim,"veil"); sink.effect(veil,victim,Effect.BREAK_STEALTH,1,0);
        }
    }
    @Override public void landed(Cast c,HitReport r) {
        Impact i=pending.get(r.impactId());
        if (i==null || r.phaseKind()==DOT || !world.current(c.life())) return;
        Target t=i.target(); UUID id=t.id(); double duration=c.skill().durationSec();
        switch (c.skill().behavior()) {
            case SHIELD_BASH -> control(c,t,Effect.STUN,1,c.param("stun-sec"));
            case HEAVY_STRIKE -> debuff(c,t,"def-down",Effect.DEF,c.param("def-reduction"),duration);
            case COUNTER_STANCE -> control(c,t,Effect.STAGGER,1,c.param("stagger-sec"));
            case FROST_NOVA -> {
                control(c,t,Effect.ROOT,1,c.param("root-sec"));
                debuff(c,t,"chill",Effect.SLOW,c.param("slow"),duration);
            }
            case FLAME_BURST -> {
                int ticks=(int)c.param("ticks");
                double each=i.nonCritDamage()*c.param("burn-ratio")/ticks;
                effects.schedule(key(c,id,Kind.DOT,"burn"),1,1,ticks,true,n ->
                        deliver(new Impact(new HitReport.ImpactId(c.id(),DOT,n,id),c,t,"FIRE",each,each,false,0,false,false,false)));
            }
            case METEOR_FALL -> { if (t.distance()<=c.param("stun-radius")) control(c,t,Effect.STUN,1,c.param("stun-sec")); }
            case HUNTER_TRAP -> {
                control(c,t,Effect.ROOT,1,c.param("root-sec"));
                debuff(c,t,"trapped",Effect.TRAPPED,1,duration);
                debuff(c,t,"exposed",Effect.EXPOSED,c.param("exposed-crit-ratio"),duration);
            }
            case DRAGON_ROAR, RAIN_OF_ARROWS, DIVINE_SANCTUARY -> {
                double seconds=switch(c.skill().behavior()) {
                    case RAIN_OF_ARROWS -> c.param("wave-sec"); case DIVINE_SANCTUARY -> c.param("tick-sec"); default -> duration;
                };
                debuff(c,t,"slow-"+c.skill().id(),Effect.SLOW,c.param("slow"),seconds);
            }
            case PURIFYING_WAVE -> control(c,t,Effect.KNOCKBACK,c.param("knockback"),0);
            default -> {}
        }
    }
    public double strongestSlow(UUID id) {
        return Math.max(effects.strongest(id,"valthera-slow"),Math.max(Math.max(effects.strongest(id,"chill"),effects.strongest(id,"slow-dragon_roar")),
                Math.max(effects.strongest(id,"slow-rain_of_arrows"),effects.strongest(id,"slow-divine_sanctuary"))));
    }
    private void control(Cast c,Target t,Effect effect,double magnitude,double seconds) {
        if (effects.strongest(t.id(),"cc-immune")>0 || effects.strongest(t.id(),"cleanse-immunity")>0) return;
        if (t.kind()==TargetKind.BOSS) sink.bossControl(c,t,effect,poise(c));
        else {
            // The target owns its WP04 DR history. Track the duration actually accepted for FIFO cleanse.
            sink.trackedControl(c,t,effect,magnitude,seconds,effects);
        }
    }
    private void debuff(Cast c,Target t,String name,Effect effect,double magnitude,double seconds) {
        if (effects.strongest(t.id(),"cleanse-immunity")>0) return;
        if (effect==Effect.SLOW) magnitude=Math.min(magnitude,t.kind()==TargetKind.BOSS?.30:.50);
        effects.buff(key(c,t.id(),Kind.MARK,name),magnitude,seconds,true);
        sink.effect(c,t.id(),effect,effect==Effect.DEF?-magnitude:magnitude,seconds);
    }
    void advance() {
        effects.advance(); passives.prune(); support.prune();
        incomingSeen.entrySet().removeIf(e -> {
            e.getValue().values().removeIf(d -> !d.isActiveAt(clock.monotonicNanos()));
            return !world.current(e.getKey()) || e.getValue().isEmpty();
        });
        offense.values().removeIf(s -> !world.current(s.source()) || !s.lifetime().isActiveAt(clock.monotonicNanos()));
        counters.entrySet().removeIf(e -> effects.strongest(e.getKey(),"counter")==0);
        offeredParries.keySet().removeIf(life -> !counters.containsKey(life.id()) || !world.current(life));
        veils.entrySet().removeIf(e -> effects.strongest(e.getKey(),"veil")==0);
    }
    void clearSession(Life life) {
        effects.clearSession(life); passives.clear(life); support.prune();
        offense.values().removeIf(s -> s.source().equals(life));
        incomingSeen.remove(life); offeredParries.remove(life);
        counters.computeIfPresent(life.id(),(k,c) -> c.life().equals(life)?null:c);
        veils.computeIfPresent(life.id(),(k,c) -> c.life().equals(life)?null:c);
    }
    void close() {
        closed=true; offeredParries.clear(); incomingSeen.clear(); effects.clear(); passives.close(); support.clear(); offense.clear(); counters.clear(); veils.clear();
    }

    public PassiveEngine.BuffView peekBuffView(Life owner, long now) {
        return passives.peekBuffView(owner, now);
    }
}
