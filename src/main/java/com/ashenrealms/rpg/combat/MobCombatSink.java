package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;

public final class MobCombatSink {
    public record Loss(double hp,double poise,StaggerResult stagger,boolean interrupted) {}
    private final NonPlayerCombatRegistry registry;
    private final CombatClock clock;
    public MobCombatSink(NonPlayerCombatRegistry registry,CombatClock clock) { this.registry=registry; this.clock=clock; }

    public Loss apply(NonPlayerTarget target,double damage,double poise,boolean interrupt) {
        if (!Double.isFinite(damage) || !Double.isFinite(poise) || damage<0 || poise<0)
            throw new IllegalArgumentException("Invalid impact");
        var p=registry.pool(target);
        if (p==null || p.hp<=0) return new Loss(0,0,StaggerResult.NONE,false);
        double hp=Math.min(p.hp,damage*(p.breaks.bossBreak && p.breaks.stagger!=null?1.15:1));
        p.hp-=hp;
        var loss=poise(p,poise);
        boolean interrupted=p.casting && (loss.stagger.castInterrupted() || (interrupt && target.kind()!=TargetKind.BOSS));
        if (interrupted || p.hp==0) p.casting=false;
        return new Loss(hp,loss.poise,loss.stagger,interrupted);
    }
    private Loss poise(NonPlayerCombatRegistry.Pool p,double amount) {
        double before=p.poise, applied=Math.min(before,amount);
        p.poise-=applied;
        p.breaks.pendingHit=new PoiseInput(amount,1,false,false,p.target.kind(),p.casting);
        var loss=new AppliedLoss(AppliedLoss.Status.APPLIED,before,applied,p.poise,before>0 && p.poise==0);
        return new Loss(0,applied,PoiseManager.finish(p.breaks,loss,clock.monotonicNanos()),false);
    }
    private CombatClock.Deadline extend(CombatClock.Deadline old,long duration) {
        long now=clock.monotonicNanos();
        if (old!=null && old.isActiveAt(now) && old.durationNanos()-(now-old.startedAt())>duration) return old;
        return clock.deadlineAfter(duration);
    }
    public CcResult control(NonPlayerTarget target,CcInput input) {
        var p=registry.pool(target);
        if (p==null || p.hp<=0) return new CcResult(0,false,0);
        var actual=new CcInput(input.kind(),input.baseNanos(),target.kind()==TargetKind.BOSS,input.slowRatio(),input.bossPoiseDamage());
        var result=CcDrTracker.apply(p.cc,actual,clock.monotonicNanos());
        if (result.effectiveDuration()>0) {
            if (actual.kind()==CcInput.Kind.HARD_CC) p.stunned=extend(p.stunned,result.effectiveDuration());
            if (actual.kind()==CcInput.Kind.ROOT) p.rooted=extend(p.rooted,result.effectiveDuration());
        }
        if (result.convertedPoiseDamage()>0 && poise(p,result.convertedPoiseDamage()).stagger.castInterrupted()) p.casting=false;
        return result;
    }
}
