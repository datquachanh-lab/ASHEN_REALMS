package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.combat.TargetKind;
import java.util.List;
import java.util.Map;
import java.util.OptionalLong;
import java.util.UUID;

/** S2 works on immutable cast snapshots and owner-thread ports. Entity lookup belongs to the adapter. */
public final class SkillPorts {
    private SkillPorts() {}
    public record Life(SessionKey session, long generation, UUID world) {
        public UUID id() { return session.uuid(); }
    }
    public record Actor(Life life, String profession, String race, int level, double preRacialMp,
                        double maxHp, double cdr, Map<String,Double> stats, long characterGeneration) {
        public Actor(Life life, String profession, String race, int level, double preRacialMp,
                     double maxHp, double cdr, Map<String,Double> stats) {
            this(life,profession,race,level,preRacialMp,maxHp,cdr,stats,0);
        }
        public Actor { stats = Map.copyOf(stats); }
        public double stat(String stat) { return stats.getOrDefault(stat, 0.0); }
    }
    public record Target(UUID id, TargetKind kind, String race, double defense, double resistance,
                         double maxHp, double hpFraction, double distance) {}
    public record Blink(boolean lineOfSight, boolean boxClear, boolean sameWorldAndArena, double height) {
        boolean valid() { return lineOfSight && boxClear && sameWorldAndArena && Math.abs(height) <= 1.5; }
    }
    public interface WorldPort {
        default boolean ascended(){return false;}
        default void committed(Cast cast) {}
        default long nonPlayerGeneration(UUID id) { return -1; }
        boolean current(Life life);
        Life lifeOf(UUID target);
        OptionalLong lastSuccessfulDodge(Life life);
        Blink blinkDestination(Life life, double range);
        /** Geometry/policy-approved contacts for the indexed phase, with distance measured from its center. */
        List<Target> enemies(Cast cast, SkillPhase.Kind phase, int ordinal, double range, double radius, double angle);
        Target self(Actor actor);
        boolean partyAvailable(Life owner);
        List<Target> partyMembers(Life owner);
        /** Encounter-bound links must not cross a roster reset. Solo worlds have no encounter. */
        default UUID encounter(Life owner,UUID target){return null;}
        double distance(UUID first, UUID second);
        double hpFraction(UUID id);
        double critRoll();
        boolean stunned(UUID id);
        boolean inGroundZone(Cast cast, UUID recipient, int pulse);
        boolean liveTarget(UUID id, UUID world);
    }
    public interface Ledger {
        /** True transfers the entire quote to an in-memory hold. False has no side effects. */
        boolean reserve(Life life, UUID token, SkillDefinition.Resource type, long quote);
        /** Infallible completion of an accepted hold: charge this amount and release the remainder. */
        void settle(UUID token, double charge);
        void restore(UUID target, SkillDefinition.Resource resource, double amount);
    }
    public record Cast(UUID id, Actor actor, SkillDefinition skill) {
        public Life life() { return actor.life(); }
        public double param(String name) { return skill.parameters().get(name); }
    }
    public enum Effect { HEAL, SHIELD, DR, DEF, RES, POISE_DR, KB_IMMUNE, CC_IMMUNE, POISE_IMMUNE, TAUNT,
        BOSS_POISE, STUN, ROOT, SLOW, INTERRUPT, STAGGER, KNOCKBACK, CLEANSE, CLEANSE_IMMUNE, TELEPORT, SPEED,
        STEALTH, TRAIL, LOST_SIGHT, EXPOSED, TRAPPED, OUTGOING, CRIT, BOND, BREAK_STEALTH }
    public record Impact(HitReport.ImpactId id, Cast cast, Target target, String element, double damage,
                         double nonCritDamage, boolean crit, double poise, boolean canDodge, boolean canParry, boolean interruptCast,
                         com.ashenrealms.rpg.stats.DamageInput formula,double roll) {
        public Impact(HitReport.ImpactId id,Cast cast,Target target,String element,double damage,double nonCritDamage,
                      boolean crit,double poise,boolean canDodge,boolean canParry,boolean interruptCast) {
            this(id,cast,target,element,damage,nonCritDamage,crit,poise,canDodge,canParry,interruptCast,null,0);
        }
    }
    public interface Sink {
        /** Return the committed outcome, including evasion/filters and the victim's actual interrupt. */
        HitReport hit(Impact impact);
        /** Return accepted duration after the target's WP04 CC tiers and immunity. */
        double control(Cast cast, Target target, Effect control, double amount, double requestedSeconds);
        default void trackedControl(Cast c, Target t, Effect effect, double amount, double seconds,
                                    ActiveEffectRegistry effects) {
            double accepted = control(c, t, effect, amount, seconds);
            if (accepted > 0) effects.buff(ActiveEffectRegistry.key(c, t.id(), ActiveEffectRegistry.Kind.MARK,
                    "control-" + effect.name()), amount, accepted, true);
        }
        /** Translate this CC intent through the target's WP04 Boss Poise policy. */
        void bossControl(Cast cast, Target target, Effect control, double skillPoise);
        void cleanse(Cast cast, UUID target, List<String> oldestFirst);
        default boolean tryCleanse(Cast cast, UUID target, ActiveEffectRegistry effects, int limit) {
            cleanse(cast,target,effects.cleanse(target,limit));
            return true;
        }
        void effect(Cast cast, UUID target, Effect kind, double magnitude, double seconds);
        void shield(Cast cast, UUID target, UUID grantId, double amount, double seconds);
    }
}
