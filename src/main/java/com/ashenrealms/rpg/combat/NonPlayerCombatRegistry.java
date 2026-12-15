package com.ashenrealms.rpg.combat;

import java.util.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;

/** Each spawn owns its pools, DR window and stagger deadlines. No player state is allocated. */
public final class NonPlayerCombatRegistry {
    static final class Pool {
        final NonPlayerTarget target;
        final double maxHp,maxPoise,armor,resistance;
        final CcDrTracker.State cc=new CcDrTracker.State();
        final PoiseManager.State breaks=new PoiseManager.State();
        double hp,poise;
        boolean casting;
        CombatClock.Deadline stunned,rooted;
        Pool(NonPlayerTarget target,double maxHp,double maxPoise,double armor,double resistance) {
            this.target=target; this.maxHp=hp=maxHp; this.maxPoise=poise=maxPoise;
            this.armor=armor; this.resistance=resistance;
        }
    }
    public record Snapshot(double hp,double maxHp,double poise,double maxPoise,double armor,double resistance,
                           boolean alive,boolean staggered,double vulnerability,double slow,boolean stunned,boolean rooted) {}
    private final Map<UUID,Pool> pools=new HashMap<>();
    private final Map<UUID,Long> lastGeneration=new HashMap<>();
    private final CombatClock clock;
    private final boolean globalSequence;
    private long highestSpawn = -1;

    public NonPlayerCombatRegistry(CombatClock clock) {
        this(clock, false);
    }

    private NonPlayerCombatRegistry(CombatClock clock, boolean globalSequence) {
        this.clock = clock;
        this.globalSequence = globalSequence;
    }

    /** For scenes that issue one strictly increasing generation across all entities. */
    public static NonPlayerCombatRegistry forGlobalSpawnSequence(CombatClock clock) {
        return new NonPlayerCombatRegistry(clock, true);
    }

    public void spawn(NonPlayerTarget target,double hp,double poise,double armor,double resistance) {
        if (!Double.isFinite(hp) || hp<=0 || !Double.isFinite(poise) || poise<=0
                || !Double.isFinite(armor) || armor<0 || !Double.isFinite(resistance) || resistance<0)
            throw new IllegalArgumentException("Invalid spawn stats");
        long previous = globalSequence ? highestSpawn : lastGeneration.getOrDefault(target.id(), -1L);
        if (target.generation() <= previous) throw new IllegalArgumentException("Stale spawn");
        if (globalSequence) highestSpawn = target.generation();
        else lastGeneration.put(target.id(), target.generation());
        pools.put(target.id(),new Pool(target,hp,poise,armor,resistance));
    }
    public void despawn(NonPlayerTarget target) {
        Pool p=pools.get(target.id()); if (p!=null && p.target.equals(target)) pools.remove(target.id());
    }
    Pool pool(NonPlayerTarget target) {
        Pool p=pools.get(target.id());
        if (p==null || !p.target.equals(target)) return null;
        p.breaks.advance(clock.monotonicNanos());
        if (p.breaks.refillsDue>0) { p.breaks.refillsDue=0; if (p.hp>0) p.poise=p.maxPoise; }
        return p;
    }
    public boolean alive(NonPlayerTarget target) { Pool p=pool(target); return p!=null && p.hp>0; }
    public void casting(NonPlayerTarget target,boolean casting) {
        Pool p=pool(target); if (p!=null && p.hp>0) p.casting=casting;
    }
    public Optional<Snapshot> snapshot(NonPlayerTarget target) {
        Pool p=pool(target); if (p==null) return Optional.empty();
        return Optional.of(new Snapshot(p.hp,p.maxHp,p.poise,p.maxPoise,p.armor,p.resistance,p.hp>0,p.breaks.stagger!=null,
                p.breaks.stagger!=null && p.breaks.bossBreak?.15:0,CcDrTracker.slow(p.cc,clock.monotonicNanos()),
                p.stunned!=null && p.stunned.isActiveAt(clock.monotonicNanos()),p.rooted!=null && p.rooted.isActiveAt(clock.monotonicNanos())));
    }
}
