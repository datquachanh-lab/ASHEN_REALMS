package com.ashenrealms.rpg.combat;

import java.util.*;
import com.ashenrealms.rpg.world.valthera.Warbear;
import com.ashenrealms.rpg.world.valthera.Executioner;
import com.ashenrealms.rpg.world.valthera.Colossus;
import com.ashenrealms.rpg.world.valthera.Warhound;
import com.ashenrealms.rpg.world.valthera.FallenGuardian;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;

/** Each spawn owns its pools, DR window and stagger deadlines. No player state is allocated. */
public final class NonPlayerCombatRegistry {
    static final class Pool {
        final NonPlayerTarget target;
        final double maxHp,maxPoise,armor,resistance;
        final CcDrTracker.State cc=new CcDrTracker.State();
        final PoiseManager.State breaks=new PoiseManager.State();
        final PursuitRecovery pursuit=new PursuitRecovery();
        double hp,poise;
        boolean casting;
        CombatClock.Deadline stunned,rooted,ward;
        Warbear bear;
        Executioner executioner;
        Colossus colossus;
        Warhound hound;
        FallenGuardian guardian;
        Raid raid;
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
    private Pool unboundBoss(NonPlayerTarget target) {
        Pool p=pool(target);
        if (p==null || p.hp<=0 || target.kind()!=TargetKind.BOSS || p.bear!=null || p.executioner!=null || p.colossus!=null || p.hound!=null || p.guardian!=null || p.raid!=null)
            throw new IllegalStateException("Invalid boss binding");
        return p;
    }
    record Raid(com.ashenrealms.rpg.world.valthera.AetherionTrial trial,
                java.util.function.Supplier<Collection<com.ashenrealms.rpg.world.valthera.GuardianTrial.Member>> live,
                java.util.function.LongSupplier tick) {}
    public void bindAetherion(NonPlayerTarget target,com.ashenrealms.rpg.world.valthera.AetherionTrial trial,
            java.util.function.Supplier<Collection<com.ashenrealms.rpg.world.valthera.GuardianTrial.Member>> live,
            java.util.function.LongSupplier tick){
        var p=unboundBoss(target);
        if(!trial.bound(target.id()) || p.hp!=p.maxHp || p.hp!=trial.hp()
                || trial.roster().stream().anyMatch(m->!m.life().world().toString().equals(target.worldId())))
            throw new IllegalArgumentException("Invalid raid binding");
        p.raid=new Raid(trial,Objects.requireNonNull(live),Objects.requireNonNull(tick));
    }
    public FallenGuardian bindGuardian(NonPlayerTarget target,int size) {
        var p=unboundBoss(target);
        if (p.maxPoise!=420) throw new IllegalStateException("Invalid Guardian Poise");
        return p.guardian=new FallenGuardian(size);
    }
    public void breakAegis(NonPlayerTarget target) {
        Pool p=pool(target);
        if (p!=null && p.guardian!=null) p.guardian.breakGuard();
    }
    public boolean guarding(NonPlayerTarget target) {
        var p=pool(target);
        return p!=null && p.guardian!=null && p.guardian.guarding();
    }
    public Warbear bindWarbear(NonPlayerTarget target) {
        return unboundBoss(target).bear=new Warbear(clock);
    }
    public Warhound bindWarhound(NonPlayerTarget target) {
        return unboundBoss(target).hound=new Warhound(clock);
    }
    public Executioner bindExecutioner(NonPlayerTarget target) {
        return unboundBoss(target).executioner=new Executioner();
    }
    public Colossus bindColossus(NonPlayerTarget target) {
        Pool p=unboundBoss(target);
        return p.colossus=new Colossus(p.maxHp);
    }
    public boolean coreOpen(NonPlayerTarget target) {
        Pool p=pool(target);
        return p!=null && p.hp>0 && p.colossus!=null && p.colossus.hot();
    }
    public void casting(NonPlayerTarget target,boolean casting) {
        Pool p=pool(target); if (p!=null && p.hp>0) p.casting=casting;
    }
    /** Valthera War-Banner refreshes one temporary defense bonus on this spawn. */
    public void warBanner(NonPlayerTarget target) {
        Pool p=pool(target);
        if (p!=null && p.hp>0) p.ward=clock.deadlineAfter(6_000_000_000L);
    }
    public Optional<Snapshot> snapshot(NonPlayerTarget target) {
        Pool p=pool(target); if (p==null) return Optional.empty();
        double armor=p.ward!=null && p.ward.isActiveAt(clock.monotonicNanos()) ? p.armor*1.15 : p.armor;
        if (p.bear!=null) armor=Math.max(armor,p.armor*p.bear.armor());
        if (p.hound!=null && p.hound.exposed()) armor=0;
        return Optional.of(new Snapshot(p.hp,p.maxHp,p.poise,p.maxPoise,armor,p.resistance,p.hp>0,p.breaks.stagger!=null,
                p.breaks.stagger!=null && p.breaks.bossBreak?(p.guardian==null?.15:.5):0,CcDrTracker.slow(p.cc,clock.monotonicNanos()),
                (p.bear!=null && p.bear.stunned()) || (p.stunned!=null && p.stunned.isActiveAt(clock.monotonicNanos())),p.rooted!=null && p.rooted.isActiveAt(clock.monotonicNanos())));
    }
}
