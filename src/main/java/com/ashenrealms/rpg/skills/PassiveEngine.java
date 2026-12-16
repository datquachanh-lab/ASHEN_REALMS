package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.combat.SessionKey;
import java.util.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import static com.ashenrealms.rpg.skills.ActiveEffectRegistry.*;

/** Match a committed report to the cast/grant that produced it. Unknown or retired IDs have no authority. */
public final class PassiveEngine implements SkillEventObserver {
    interface Reactions {
        void pulse(Cast cast, String element, double base, double multiplier, double poise, double radius, int max);
        void landed(Cast cast,HitReport report);
        void incoming(HitReport report);
    }
    private record Grant(Cast cast, UUID target, Life recipientLife, boolean solo) {}
    private static final class Context {
        final Cast cast;
        final CombatClock.Deadline lifetime;
        // One cast can hit two mobs. Keep each exact receipt until its own release or cast expiry.
        Set<HitReport> nativeBash;
        final Set<HitReport.ImpactId> seen = new HashSet<>();
        Context(Cast cast, CombatClock.Deadline lifetime) { this.cast = cast; this.lifetime = lifetime; }
    }
    private final CombatClock clock;
    private final WorldPort world;
    private final Ledger ledger;
    private final CastCooldowns cooldowns;
    private final ActiveEffectRegistry effects;
    private final Reactions reactions;
    private final Map<UUID,Context> casts = new HashMap<>();
    private final Map<UUID,Grant> grants = new HashMap<>();
    private final Map<UUID,Set<UUID>> absorbedEvents = new HashMap<>();

    PassiveEngine(CombatClock clock, WorldPort world, Ledger ledger, CastCooldowns cooldowns,
                  ActiveEffectRegistry effects, Reactions reactions) {
        this.clock=clock; this.world=world; this.ledger=ledger; this.cooldowns=cooldowns;
        this.effects=effects; this.reactions=reactions;
    }
    void register(Cast c) {
        // The longest armed effect is a 20 s trap; retire the replay set after its last possible report.
        casts.put(c.id(),new Context(c,clock.deadlineAfter(nanos(Math.max(30,c.skill().durationSec()+2)))));
    }
    double stacks(Cast c,String name) { return effects.value(key(c,c.life().id(),Kind.TEMP_BUFF,name)); }
    private void stack(Cast c,String name) {
        effects.buff(key(c,c.life().id(),Kind.TEMP_BUFF,name),Math.min(3,stacks(c,name)+1),8,false);
    }
    double consumeResolve(Cast c) {
        double bonus = stacks(c,"resolve")*.04;
        effects.remove(key(c,c.life().id(),Kind.TEMP_BUFF,"resolve"));
        return bonus;
    }
    void grace(Cast c) { stack(c,"grace"); }
    void parry(Cast c) { stack(c,"resolve"); ledger.restore(c.life().id(),SkillDefinition.Resource.STA,c.param("refund-sta")); }
    void grant(UUID id,Cast c,UUID recipient,boolean solo) { grants.put(id,new Grant(c,recipient,world.lifeOf(recipient),solo)); }

    double markBonus(Cast c,UUID target) {
        if (effects.value(key(c,c.life().id(),Kind.TEMP_BUFF,"resonance-icd")) > 0) return 0;
        return effects.value(key(c,target,Kind.MARK,"arcane-mark")) * .35;
    }
    double thermal(Cast c,UUID target) { return effects.strongest(target,"chill") > 0 ? c.param("chill-bonus") : 0; }

    // Consume only the exact accepted report. Never replay an impact to award Resolve.
    void nativeInterrupt(HitReport report) {
        Context context=casts.get(report.castId());
        if (context==null || context.nativeBash==null || !context.nativeBash.remove(report)) return;
        if (world.current(context.cast.life()) && context.lifetime.isActiveAt(clock.monotonicNanos()))
            stack(context.cast,"resolve");
    }

    @Override public void onHit(HitReport report) {
        Context context = casts.get(report.castId());
        if (context == null || !world.current(context.cast.life()) || !context.lifetime.isActiveAt(clock.monotonicNanos())
                || !context.cast.life().id().equals(report.sourceId()) || !context.cast.skill().id().equals(report.skillId())
                || !context.seen.add(report.impactId()) || !report.landed()) return;
        Cast c = context.cast;
        reactions.incoming(report);
        if (report.phaseKind() != SkillPhase.Kind.DOT) {
            switch (c.skill().behavior()) {
                case BASIC_VANGUARD -> stack(c,"resolve");
                case SHIELD_BASH -> {
                    if (report.castInterrupted()) stack(c,"resolve");
                    else if (report.appliedHp()>0 && report.targetKind()==com.ashenrealms.rpg.combat.TargetKind.MOB) {
                        if (context.nativeBash==null)
                            context.nativeBash=Collections.newSetFromMap(new IdentityHashMap<>(2));
                        context.nativeBash.add(report);
                    }
                }
                case BASIC_WARDEN -> {
                    if (cooldowns.proc(report.sourceId(),"radiant",1.5)) ledger.restore(report.sourceId(),SkillDefinition.Resource.MP,3);
                }
                case ARCANE_BOLT -> effects.buff(key(c,report.targetId(),Kind.MARK,"arcane-mark"),
                        c.skill().primaryPowerAtLevel(c.actor().level()),c.param("mark-sec"),true);
                case FLAME_BURST, FROST_NOVA -> {
                    UUID target = report.targetId();
                    if (markBonus(c,target) > 0) {
                        boolean burned = effects.strongest(target,"burn") > 0;
                        effects.remove(key(c,target,Kind.MARK,"arcane-mark"));
                        effects.buff(key(c,c.life().id(),Kind.TEMP_BUFF,"resonance-icd"),1,2,false);
                        ledger.restore(report.sourceId(),SkillDefinition.Resource.MP,burned ? 8 : 4);
                    }
                    if (c.skill().behavior() == SkillBehaviorId.FLAME_BURST) effects.remove(target,"chill");
                }
                default -> { }
            }
        }
        if ("ranger".equals(c.actor().profession()) && report.crit()
                && cooldowns.proc(report.sourceId(),"deadeye",2)) {
            ledger.restore(report.sourceId(),SkillDefinition.Resource.STA,4);
            cooldowns.shaveBlink(report.sourceId());
        }
        reactions.landed(c,report);
    }
    @Override public void onShield(ShieldGrantEvent event) {
        Grant grant = grants.get(event.grantId());
        if (grant == null || !world.current(grant.cast.life()) || !world.liveTarget(grant.target,grant.cast.life().world())
                || (grant.recipientLife!=null && !world.current(grant.recipientLife)) || !grant.target.equals(event.recipientId())
                || !grant.cast.life().id().equals(event.casterId()) || !grant.cast.skill().id().equals(event.sourceId())) return;
        Cast c = grant.cast;
        if (event.kind() == ShieldGrantEvent.Kind.ABSORBED) {
            if (!absorbedEvents.computeIfAbsent(event.grantId(),ignored -> new HashSet<>()).add(event.eventId())) return;
            if (grant.solo && c.skill().behavior() == SkillBehaviorId.SACRED_SHIELD && event.meleeHit()
                    && event.absorbedAmount() > 0 && cooldowns.proc(event.casterId(),"solo-pulse",1.5)) {
                reactions.pulse(c,"HOLY",c.param("solo-pulse-base"),c.param("solo-pulse-multiplier"),0,3,1);
            }
            return;
        }
        grants.remove(event.grantId());
        absorbedEvents.remove(event.grantId());
        effects.remove(key(c,grant.target,Kind.TEMP_BUFF,"shield-poise-"+event.grantId()));
        if (event.kind() != ShieldGrantEvent.Kind.BROKEN && event.kind() != ShieldGrantEvent.Kind.EXPIRED) return;
        if (c.skill().behavior() == SkillBehaviorId.SACRED_SHIELD && event.hadAbsorbedAnyHit()
                && cooldowns.proc(event.casterId(),"rebuke",3)) ledger.restore(event.casterId(),SkillDefinition.Resource.MP,4);
        if (c.skill().behavior() == SkillBehaviorId.ARCANE_SHIELD && event.kind() == ShieldGrantEvent.Kind.BROKEN) {
            reactions.pulse(c,"ARCANE",c.skill().primaryPowerAtLevel(c.actor().level()),c.skill().multiplier(),
                    c.skill().poisePerHit(c.actor().level()),c.skill().radius(),c.skill().aoeTargets());
        }
    }
    public double shieldPoiseDr(UUID target) {
        return grants.entrySet().stream().filter(e -> e.getValue().target.equals(target))
                .mapToDouble(e -> effects.value(key(e.getValue().cast,target,Kind.TEMP_BUFF,"shield-poise-"+e.getKey())))
                .max().orElse(0);
    }
    void prune() {
        casts.values().removeIf(c -> !world.current(c.cast.life()) || !c.lifetime.isActiveAt(clock.monotonicNanos()));
        grants.entrySet().removeIf(e -> !casts.containsKey(e.getValue().cast.id()));
        absorbedEvents.keySet().retainAll(grants.keySet());
    }
    void close() { casts.clear(); grants.clear(); absorbedEvents.clear(); }
    void clear(Life life) {
        casts.values().removeIf(c -> c.cast.life().equals(life));
        grants.entrySet().removeIf(e -> e.getValue().cast.life().equals(life) || life.equals(e.getValue().recipientLife));
        absorbedEvents.keySet().retainAll(grants.keySet());
    }

    public record BuffView(int resolveStacks, int graceStacks, long vowRemainingNanos, long veilRemainingNanos,
                           long wallRemainingNanos, long unbreakableRemainingNanos, long counterRemainingNanos) {}

    public BuffView peekBuffView(UUID player, SessionKey key, long now) {
        Life owner = player.equals(key.uuid()) ? world.lifeOf(player) : null;
        return owner != null && key.equals(owner.session()) ? peekBuffView(owner, now) : new BuffView(0, 0, 0, 0, 0, 0, 0);
    }

    BuffView peekBuffView(Life owner, long now) {
        var samples = effects.peekEffects(owner, now);
        var absent = new ActiveEffectRegistry.Sample(0, 0);
        return new BuffView((int) samples.getOrDefault("resolve", absent).value(),
                (int) samples.getOrDefault("grace", absent).value(), samples.getOrDefault("vow-def", absent).remainingNanos(),
                samples.getOrDefault("veil", absent).remainingNanos(), samples.getOrDefault("wall", absent).remainingNanos(),
                samples.getOrDefault("unbreakable", absent).remainingNanos(), samples.getOrDefault("counter", absent).remainingNanos());
    }
}
