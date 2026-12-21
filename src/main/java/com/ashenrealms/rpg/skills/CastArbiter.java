package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.combat.StaggerResult;
import java.util.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.skills.ActiveEffectRegistry.nanos;

/** One owner thread serializes start, interrupts, lifecycle changes and commit. */
public final class CastArbiter implements AutoCloseable {
    public enum State { RESERVING, WINDUP, SETTLING, COMMITTED, CANCELLED_DODGE, FIZZLED_STAGGER, INVALIDATED }
    public static final class Token {
        private final Cast cast;
        private final long quote;
        private final CombatClock.Deadline windup;
        private State state = State.RESERVING;
        private boolean invalid;
        private SkillExecutor.CastBuffs buffs;
        private Token(Cast cast, long quote, CombatClock.Deadline windup) {
            this.cast = cast; this.quote = quote; this.windup = windup;
        }
        public Cast cast() { return cast; }
        public State state() { return state; }
        public long quote() { return quote; }
        public double hyperArmor() {
            return state == State.WINDUP && cast.skill().behavior() == SkillBehaviorId.HEAVY_STRIKE
                    ? cast.param("windup-poise-dr") : 0;
        }
    }
    private final CombatClock clock;
    private final SkillCatalog catalog;
    private final WorldPort world;
    private final Ledger ledger;
    private final CastCooldowns cooldowns;
    private final SkillExecutor executor;
    private final Map<SessionKey,Token> active = new HashMap<>();
    private final Set<String> races = new HashSet<>();
    private boolean closed;

    public CastArbiter(CombatClock clock, SkillCatalog catalog, WorldPort world, Ledger ledger, Sink sink) {
        this.clock = clock; this.catalog = catalog; this.world = world; this.ledger = ledger;
        for (SkillDefinition skill:catalog.definitions()) if (skill.ownerType()==SkillDefinition.OwnerType.RACE) races.add(skill.ownerId());
        cooldowns = new CastCooldowns(clock,catalog);
        executor = new SkillExecutor(clock,world,ledger,sink,cooldowns);
        executor.interrupts(this::stagger);
    }
    public Token windup(SessionKey key) {
        Token token=active.get(key);
        return token!=null && token.state==State.WINDUP?token:null;
    }
    public SkillExecutor executor() { return executor; }
    public void setWeaponPowerBridge(WeaponPowerBridge weaponPowerBridge) {
        executor.setWeaponPowerBridge(weaponPowerBridge);
    }
    public long remaining(UUID id,String skill) { return cooldowns.remaining(id,skill); }
    public double windupPoiseDr(SessionKey key) { Token token = active.get(key); return token == null ? 0 : token.hyperArmor(); }
    public boolean aiming(SessionKey key) {
        Token token = active.get(key);
        return token != null && token.state == State.WINDUP && token.cast.skill().behavior() == SkillBehaviorId.PRECISE_SHOT;
    }

    public Optional<Token> start(Actor actor, int requestedSlot, String skillId) {
        if (closed || skillId == null || actor == null) return Optional.empty();
        SkillDefinition skill;
        try { skill = catalog.get(skillId); } catch (IllegalArgumentException unknown) { return Optional.empty(); }
        Life life = actor.life();
        String owner = skill.ownerType() == SkillDefinition.OwnerType.CLASS ? actor.profession() : actor.race();
        if (!races.contains(actor.race()) || !skill.ownerId().equals(owner) || requestedSlot != skill.slot()
                || active.containsKey(life.session())) return Optional.empty();
        long quote = SkillCostCalculator.quote(skill,actor.level(),actor.preRacialMp()).amount();
        Cast cast = new Cast(UUID.randomUUID(),actor,skill);
        Token token = new Token(cast,quote,clock.deadlineAfter(nanos(skill.castTimeSec())));
        if (active.putIfAbsent(life.session(),token) != null) return Optional.empty();
        boolean reserved;
        try {
            if (!world.current(life) || !eligible(life,skill)
                    || (skill.slot() == 1 && !executor.weaponPowerBridge().resolve(actor, skill).allowed())
                    || token.invalid || closed) {
                active.remove(life.session(),token);
                return Optional.empty();
            }
            token.buffs = executor.snapshot(cast);
            reserved = quote == 0 || ledger.reserve(life,cast.id(),skill.resource(),quote);
        } catch (RuntimeException e) {
            active.remove(life.session(),token);
            throw e;
        }
        if (!reserved) {
            token.state = State.INVALIDATED;
            active.remove(life.session(),token);
            return Optional.empty();
        }
        token.state = State.WINDUP;
        if (token.invalid || !world.current(life)) {
            finish(token,State.INVALIDATED);
            return Optional.empty();
        }
        executor.breakVeil(life.id());
        if (skill.castTimeSec() == 0) commit(token);
        return Optional.of(token);
    }
    private boolean eligible(Life life, SkillDefinition skill) {
        if (!cooldowns.available(life.id(),skill) || executor.effects().encounterCastLocked(life)) return false;
        boolean blink = skill.behavior() == SkillBehaviorId.SHADOW_STEP;
        OptionalLong dodge = world.lastSuccessfulDodge(life);
        if (dodge.isPresent() && new CombatClock.Deadline(dodge.getAsLong(),nanos(blink ? .8 : .4))
                .isActiveAt(clock.monotonicNanos())) return false;
        return !blink || world.blinkDestination(life,skill.range()).valid();
    }

    public void commit(Token token) {
        if (token.state != State.WINDUP || token.windup.isActiveAt(clock.monotonicNanos())) return;
        finish(token,State.COMMITTED);
    }
    public void dodge(Life life, boolean successful) {
        if (!successful || closed || !world.current(life)) return;
        executor.breakVeil(life.id());
        Token token = active.get(life.session());
        if (token != null && token.cast.life().equals(life)) dodge(token,true);
    }
    /** Queue-bound Dodge callbacks retain the token selected on the input event. */
    public void dodge(Token token, boolean successful) {
        if (successful) finish(token,State.CANCELLED_DODGE);
    }
    public void stagger(Life life, StaggerResult result) {
        Token token = active.get(life.session());
        if (token != null && token.cast.life().equals(life)) stagger(token,result);
    }
    public void stagger(Token token, StaggerResult result) {
        if (result != null && result.castInterrupted()) finish(token,State.FIZZLED_STAGGER);
    }
    private void finish(Token token, State outcome) {
        Cast cast = token.cast;
        Life life = cast.life();
        if (active.get(life.session()) != token || token.state != State.WINDUP) return;
        token.state = State.SETTLING;
        try {
            if (token.invalid || closed || !world.current(life)) outcome = State.INVALIDATED;
            if (outcome == State.COMMITTED &&
                    (!eligible(life,cast.skill()) || token.invalid || !cooldowns.commit(cast))) outcome = State.INVALIDATED;
            double charge = switch (outcome) {
                case COMMITTED -> token.quote;
                case FIZZLED_STAGGER -> token.quote * .5; // Resource pools support exact half units.
                default -> 0;
            };
            if (outcome == State.CANCELLED_DODGE) cooldowns.penalty(cast,1.5);
            if (outcome == State.FIZZLED_STAGGER) cooldowns.penalty(cast,2);
            if (token.quote > 0) ledger.settle(cast.id(),charge);
            token.state = outcome;
            if (outcome == State.COMMITTED && !token.invalid && world.current(life)) executor.execute(cast,token.buffs);
        } finally {
            active.remove(life.session(),token);
        }
    }
    public void clearSession(Life life) {
        Token token = active.get(life.session());
        if (token != null && token.cast.life().equals(life)) {
            token.invalid = true;
            finish(token,State.INVALIDATED);
        }
        executor.clearSession(life);
    }
    public void onDeath(Life life) {
        clearSession(life);
        if (world.lifeOf(life.id()) == null || life.equals(world.lifeOf(life.id()))) cooldowns.death(life.id());
    }
    public void advance() {
        if (closed) return;
        for (Token token : List.copyOf(active.values())) {
            if (!world.current(token.cast.life())) clearSession(token.cast.life());
            else commit(token);
        }
        executor.advance();
        cooldowns.prune();
    }
    @Override public void close() {
        closed = true;
        for (Token token : List.copyOf(active.values())) clearSession(token.cast.life());
        executor.close();
    }

    public record CooldownView(long activeSkillRemainingNanos, long gcdRemainingNanos,
                               boolean focusReady, long focusReadyRemainingNanos, long focusCooldownRemainingNanos,
                               String castingSkillId, long castElapsedNanos, long castDurationNanos) {}

    /** UI slots are one-based. Sampling never settles a windup or starts a cooldown. */
    public CooldownView peekCooldownView(SessionKey session, String skill, int slot, long now) {
        Life owner = world.lifeOf(session.uuid());
        if (closed || owner == null || !session.equals(owner.session())) {
            return new CooldownView(0, 0, false, 0, 0, "", 0, 0);
        }
        boolean micro = false;
        if (skill != null && !skill.isEmpty()) {
            try {
                micro = catalog.get(skill).microGcd();
            } catch (IllegalArgumentException unknownSkill) {
                // An unbound hotbar item still permits sampling Focus and an existing windup.
            }
        }
        var base = cooldowns.peek(session.uuid(), skill, slot, micro, now);
        Token token = windup(session);
        long duration = token == null ? 0 : token.windup.durationNanos();
        long elapsed = token == null ? 0 : Math.clamp(now - token.windup.startedAt(), 0L, duration);
        return new CooldownView(base.skillRemainingNanos(), base.gcdRemainingNanos(),
                base.focusReadyRemainingNanos() > 0, base.focusReadyRemainingNanos(), base.focusCooldownRemainingNanos(),
                token == null ? "" : token.cast.skill().id(), elapsed, duration);
    }
}
