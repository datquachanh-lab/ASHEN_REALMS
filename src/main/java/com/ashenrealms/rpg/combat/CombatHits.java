package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.*;
import java.util.*;
import java.util.function.Consumer;
import com.ashenrealms.rpg.skills.HitReport;
import com.ashenrealms.rpg.skills.SkillPhase;
import com.ashenrealms.rpg.skills.SkillPorts.Impact;

/** Owner-thread damage pipeline. Callers resolve world policy and provide attack data before entry. */
public final class CombatHits {
    public enum Cause { DIRECT, PROJECTILE, FALL, LAVA, VOID, DROWNING, SUFFOCATION, WIPE, BOND, DOT, OTHER }
    public enum Outcome { UNTOUCHED, BLOCKED, APPLIED }
    public record Policy(boolean managed, boolean rejected, boolean pvp, boolean pvpEnabled, boolean exempt) {
        public boolean denied() { return rejected || (pvp && !pvpEnabled && !exempt); }
        /** A Guardian encounter excludes hostile player contact in either direction, including duels. */
        public Policy isolateGuardian(boolean attackerInTrial, boolean victimInTrial) {
            if (!managed || !pvp || rejected || !(attackerInTrial || victimInTrial)) return this;
            return new Policy(true, true, true, pvpEnabled, exempt);
        }
    }
    public record Attack(DamageType type, DamageInput.Power power, DamageInput.Critical critical, double roll,
                         double basePoise, int level, boolean hyperArmor, boolean casting, CcInput control) {}
    public interface Hooks {
        default boolean consumeParry(SessionKey victim) { return false; }
        default SessionKey bondRecipient(SessionKey victim) { return null; }
        default DamageInput.Element fireElement(SessionKey target) { return new DamageInput.Element(0, 0); }
        /** Additional source/element/target modifiers for the legacy calculation, evaluated at impact. */
        default DamageInput modifiers(HitContext context,SessionKey target,DamageInput input) { return input; }
        DamageInput.Armor armor(SessionKey target);
        void lethal(SessionKey target, boolean exempt);
    }

    private final CombatLife life;
    private final ResourceManager resources;
    private final Hooks hooks;
    private final DamageCalculator calculator = new DamageCalculator();

    public CombatHits(CombatLife life, ResourceManager resources, Hooks hooks) {
        this.life = life;
        this.resources = resources;
        this.hooks = hooks;
    }

    /** Read the current admission gate at impact, including shots fired before a reconnect. */
    public boolean outgoingPending(UUID source) {
        return resources.isCustodyPending(source);
    }

    public record HitContext(HitReport.ImpactId id,String skill,boolean basic,UUID source,String element,
                             boolean canParry,boolean interrupt,boolean riposte) {}
    public interface Defense {
        default SessionKey bondRecipient() { return null; }
        default DamageInput modifiers(HitContext context,DamageInput input) { return input; }
        default boolean casting() { return false; }
        default double poiseReduction() { return 0; }
        default boolean poiseImmune() { return false; }
        default boolean parry(HitContext context) { return false; }
        default void committed(HitReport report) {}
    }
    public interface DefensePort { Defense capture(SessionKey target); }
    private static final Defense EMPTY=new Defense() {};
    private final List<Consumer<HitReport>> observers=new ArrayList<>();
    /** One synchronous mob impact, with the original two session keys preserved. */
    public record Protection(SessionKey ally,SessionKey protector,HitReport primary,HitReport redirected) {}
    private final List<Consumer<Protection>> protections=new ArrayList<>();
    public Runnable observeProtection(Consumer<Protection> observer){
        protections.add(Objects.requireNonNull(observer));
        return ()->protections.remove(observer);
    }
    private DefensePort defensePort=key -> EMPTY;
    public interface SkillWriter extends AutoCloseable {
        HitReport player(SessionKey victim,Impact impact,Policy policy);
        void mob(HitReport report);
        @Override void close();
    }
    private java.util.function.Function<Impact,HitReport> route;
    public SkillWriter bind(DefensePort port,java.util.function.Function<Impact,HitReport> router) {
        if (route!=null) throw new IllegalStateException("Skill bridge already attached");
        defensePort=Objects.requireNonNull(port);
        route=Objects.requireNonNull(router);
        return new SkillWriter() {
            private boolean attached=true;
            public HitReport player(SessionKey victim,Impact impact,Policy policy) {
                if (!attached) return rejected(context(impact),TargetKind.PLAYER,false);
                return applySkill(victim,impact,policy);
            }
            public void mob(HitReport report) { if (attached) publish(report); }
            public void close() {
                if (attached) { attached=false; route=null; defensePort=key -> EMPTY; }
            }
        };
    }
    public Runnable observe(Consumer<HitReport> observer) {
        observers.add(observer); return () -> observers.remove(observer);
    }
    private void publish(HitReport report) { for (var observer:List.copyOf(observers)) observer.accept(report); }
    public static HitReport rejected(HitContext c,TargetKind kind,boolean evaded) {
        return new HitReport(c.id(),c.skill(),c.basic(),c.source(),kind,c.element(),!evaded,evaded,false,false,0,0,StaggerResult.NONE,false);
    }
    public static HitContext context(Impact i) {
        return new HitContext(i.id(),i.cast().skill().id(),i.cast().skill().slot()==1,i.cast().life().id(),
                i.element(),i.canParry(),i.interruptCast(),i.cast().skill().behavior()==com.ashenrealms.rpg.skills.SkillBehaviorId.COUNTER_STANCE);
    }

    public Outcome hit(SessionKey target, SessionKey attacker, Cause cause, Policy policy,
                       boolean alreadyCancelled, Attack hit, double fallDistance) {
        if (alreadyCancelled || !policy.managed()) return Outcome.UNTOUCHED;
        if (attacker != null && outgoingPending(attacker.uuid())) return Outcome.BLOCKED;
        return resolve(target,attacker,cause,policy,hit,fallDistance,null,0).landed() ? Outcome.APPLIED : Outcome.BLOCKED;
    }

    /** The exact primary receipt, even if bond, lethal or parry callbacks publish nested hits. */
    public HitReport mobHit(UUID source, SessionKey target, Cause cause, Policy policy, Attack hit, double pierce) {
        if (cause!=Cause.DIRECT && cause!=Cause.PROJECTILE && cause!=Cause.DOT)
            throw new IllegalArgumentException("Invalid mob damage source");
        if (!(pierce>=0 && pierce<=1) || hit.control()!=null)
            throw new IllegalArgumentException("Apply mob controls only after confirming a landed hit");
        return resolve(target,null,cause,policy,hit,0,Objects.requireNonNull(source),pierce);
    }

    private HitReport resolve(SessionKey target,SessionKey attacker,Cause cause,Policy policy,Attack hit,
                              double fallDistance,UUID mob,double pierce) {
        boolean direct=cause==Cause.DIRECT || cause==Cause.PROJECTILE;
        SkillPhase.Kind phase=switch(cause) {
            case PROJECTILE -> SkillPhase.Kind.PROJECTILE; case DOT -> SkillPhase.Kind.DOT;
            case DIRECT -> SkillPhase.Kind.MELEE; default -> SkillPhase.Kind.UTILITY;
        };
        var c=new HitContext(new HitReport.ImpactId(UUID.randomUUID(),phase,0,target.uuid()),"legacy_"+cause.name(),
                false,attacker==null?mob:attacker.uuid(),cause==Cause.LAVA?"FIRE":hit.type().name(),direct,false,false);
        if (mob!=null && (!policy.managed() || resources.isCustodyPending(target.uuid()))) return deny(c,false);
        if (attacker!=null && !life.alive(attacker)) return deny(c,false);
        if (direct) life.attack(attacker);
        if (policy.denied() || !life.alive(target) || !resources.hasActiveEntry(target.uuid())) return deny(c,false);
        life.advance(target);
        if (cause!=Cause.BOND && life.grace(target)) return deny(c,false);
        if (direct && life.immuneFrame(target)) return deny(c,true);
        if ((cause==Cause.LAVA || cause==Cause.DROWNING) && !life.periodDue(target,cause.name(),1_000_000_000L)) return deny(c,false);
        double max=resources.getMax(target.uuid(),ResourceType.HP);
        double base=switch(cause) {
            case FALL -> .03*max*Math.max(0,fallDistance-3); case LAVA -> .08*max; case DROWNING -> .05*max;
            case VOID -> max; default -> hit.power().base();
        };
        if (base<=0 && cause!=Cause.VOID) return deny(c,false);
        Defense defense=defensePort.capture(target);
        boolean parried=direct && (hooks.consumeParry(target) || defense.parry(c));
        double fraction=parried?.25:1;
        SessionKey recipient=direct?bond(target,defense):null;
        HitReport redirected=null;
        life.shields.begin();
        try {
            if (recipient!=null && !target.equals(recipient) && life.alive(recipient) && resources.hasActiveEntry(recipient.uuid())) {
                var bond=new HitContext(new HitReport.ImpactId(c.id.castId(),SkillPhase.Kind.UTILITY,0,recipient.uuid()),
                        "legacy_BOND",false,c.source,c.element,false,false,false);
                redirected=legacyApply(recipient,Cause.BOND,hit,base,fraction*.25,policy.exempt(),bond,false,defensePort.capture(recipient),0);
                fraction*=.75;
            }
            var result=legacyApply(target,cause,hit,base,fraction,policy.exempt(),c,parried,defense,pierce);
            life.tag(attacker);
            if(mob!=null && redirected!=null && redirected.appliedHp()>0 && !protections.isEmpty()){
                var event=new Protection(target,recipient,result,redirected);
                for(var observer:List.copyOf(protections))observer.accept(event);
            }
            return result;
        } finally { life.shields.end(); }
    }
    private SessionKey bond(SessionKey target,Defense defense) {
        SessionKey recipient=hooks.bondRecipient(target);
        if (recipient==null || recipient.equals(target) || !life.alive(recipient)) recipient=defense.bondRecipient();
        return recipient!=null && !recipient.equals(target) && life.alive(recipient)
                && resources.hasActiveEntry(recipient.uuid())?recipient:null;
    }
    private HitReport deny(HitContext c,boolean evaded) {
        var result=rejected(c,TargetKind.PLAYER,evaded);
        publish(result);
        return result;
    }

    private HitReport legacyApply(SessionKey key,Cause cause,Attack hit,double base,double fraction,boolean exempt,
                             HitContext c,boolean parried,Defense defense,double pierce) {
        var power=new DamageInput.Power(base*fraction,hit.power().stat(),hit.power().scalingRate(),hit.power().multiplier());
        var elem=cause==Cause.LAVA?hooks.fireElement(key):new DamageInput.Element(0,0);
        var armor=hooks.armor(key);
        if (pierce>0) armor=new DamageInput.Armor(armor.defense(),armor.resistance(),
                1-(1-armor.penetrationPct())*(1-pierce),armor.penetrationFlat());
        var input=new DamageInput(hit.type(),power,armor,elem,hit.critical(),List.of(),List.of(),false,false,false);
        var damage=calculator.calculate(defense.modifiers(c,hooks.modifiers(c,key,input)),hit.roll());
        boolean poise=cause!=Cause.BOND && cause!=Cause.DOT;
        return commit(key,c,damage.finalDamage(),damage.critical(),parried,poise,hit.basePoise(),hit.level(),hit.hyperArmor(),
                hit.casting(),poise?hit.control():null,cause==Cause.VOID,exempt,defense);
    }

    /** The skill executor already evaluated DamageInput with offensive snapshot and current defenses. */
    public HitReport hit(SessionKey victim,Impact i,Policy policy) {
        if (route==null || !life.alive(victim) || !i.target().id().equals(victim.uuid()) || i.target().kind()!=TargetKind.PLAYER
                || !policy.managed() || policy.denied()) return rejected(context(i),TargetKind.PLAYER,false);
        return route.apply(i);
    }
    private HitReport applySkill(SessionKey victim,Impact i,Policy policy) {
        HitContext c=context(i);
        boolean evaded=i.canDodge() && life.immuneFrame(victim);
        if (!policy.managed() || policy.denied() || outgoingPending(i.cast().life().id()) || !life.alive(i.cast().life().session()) || !life.alive(victim)
                || !resources.hasActiveEntry(victim.uuid()) || life.grace(victim) || evaded) {
            var r=rejected(c,TargetKind.PLAYER,evaded); publish(r); return r;
        }
        life.advance(victim);
        Defense defense=defensePort.capture(victim);
        boolean parried=c.canParry && !c.riposte && (hooks.consumeParry(victim) || defense.parry(c));
        life.shields.begin();
        try {
            life.attack(i.cast().life().session());
            life.tag(i.cast().life().session());
            double fraction=parried?.25:1;
            double amount=i.damage()*fraction;
            boolean direct=i.id().phase()!=SkillPhase.Kind.DOT && i.id().phase()!=SkillPhase.Kind.UTILITY;
            var recipient=direct && i.formula()!=null?bond(victim,defense):null;
            if (recipient!=null) {
                DamageInput original=i.formula();
                var redirect=new HitContext(new HitReport.ImpactId(c.id.castId(),SkillPhase.Kind.UTILITY,c.id.ordinal(),recipient.uuid()),
                        "redirected_bond",false,c.source,c.element,false,false,false);
                var guardian=defensePort.capture(recipient);
                var split=new DamageInput(original.type(),scaled(original.power(),.25*fraction),hooks.armor(recipient),
                        new DamageInput.Element(original.element().bonus(),0),original.critical(),original.outgoingBonuses(),
                        List.of(),false,false,false);
                var damage=calculator.calculate(guardian.modifiers(redirect,hooks.modifiers(redirect,recipient,split)),i.roll());
                commit(recipient,redirect,damage.finalDamage(),damage.critical(),false,false,0,1,false,false,null,false,policy.exempt(),guardian);
                var retained=new DamageInput(original.type(),scaled(original.power(),.75*fraction),original.armor(),original.element(),
                        original.critical(),original.outgoingBonuses(),original.incomingReductions(),original.hasUltimate(),false,false);
                amount=calculator.calculate(retained,i.roll()).finalDamage();
            }
            return commit(victim,c,amount,i.crit(),parried,i.poise()>0,i.poise(),1,false,false,
                    null,false,policy.exempt(),defense);
        } finally { life.shields.end(); }
    }

    private static DamageInput.Power scaled(DamageInput.Power p,double fraction) {
        return new DamageInput.Power(p.base()*fraction,p.stat(),p.scalingRate(),p.multiplier());
    }
    private HitReport commit(SessionKey key,HitContext c,double damage,boolean crit,boolean parried,boolean usePoise,
                             double base,int level,boolean hyper,boolean casting,CcInput cc,boolean voidHit,
                             boolean exempt,Defense defense) {
        long now=life.clock.monotonicNanos();
        var shield=life.shields.absorb(key,damage,now,c.id.phase()==SkillPhase.Kind.MELEE);
        var hp=resources.applyLossUpToCurrent(key.uuid(),ResourceType.HP,voidHit?resources.getCurrent(key.uuid(),ResourceType.HP):shield.remaining());
        boolean winding=defense.casting() || casting;
        StaggerResult stagger=StaggerResult.NONE;
        double appliedPoise=0;
        if (usePoise) {
            double reduction=Math.max(hyper || shield.absorbedAll()?.5:0,defense.poiseReduction());
            var input=new PoiseInput(defense.poiseImmune()?0:base*(1-reduction),level,false,false,TargetKind.PLAYER,winding);
            var impact=life.poise.evaluate(key,input,now);
            var loss=resources.applyLossUpToCurrent(key.uuid(),ResourceType.POISE,impact.damage());
            appliedPoise=loss.applied(); stagger=life.poise.onPoiseApplied(key,loss,now);
            if (cc!=null) life.applyControl(key,cc);
        }
        life.tag(key);
        boolean interrupted=stagger.castInterrupted() || (c.interrupt && winding);
        var report=new HitReport(c.id,c.skill,c.basic,c.source,TargetKind.PLAYER,c.element,false,false,parried,
                crit,hp.applied(),appliedPoise,stagger,interrupted);
        if (hp.crossedZero() || voidHit) hooks.lethal(key,exempt);
        defense.committed(report);
        publish(report);
        return report;
    }
}
