package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;

public final class MobCombatSink {
    public record Loss(double hp,double poise,StaggerResult stagger,boolean interrupted) {}
    private final NonPlayerCombatRegistry registry;
    private final CombatClock clock;
    public MobCombatSink(NonPlayerCombatRegistry registry,CombatClock clock) { this.registry=registry; this.clock=clock; }

    public Loss apply(NonPlayerTarget target,double damage,double poise,boolean interrupt) {
        return apply(target,damage,poise,interrupt,true,false);
    }
    public Loss apply(NonPlayerTarget target,double damage,double poise,boolean interrupt,boolean physical,boolean crit) {
        return apply(target,damage,poise,interrupt,physical,crit,false);
    }
    public Loss apply(NonPlayerTarget target,double damage,double poise,boolean interrupt,boolean physical,boolean crit,boolean chest) {
        return apply(target,damage,poise,interrupt,physical,crit,chest,null,false,false,false);
    }
    public Loss apply(NonPlayerTarget target,double damage,double poise,boolean interrupt,boolean physical,boolean crit,
                      boolean chest,java.util.UUID attacker,boolean front,boolean basic,boolean direct) {
        if (!Double.isFinite(damage) || !Double.isFinite(poise) || damage<0 || poise<0)
            throw new IllegalArgumentException("Invalid impact");
        var p=registry.pool(target);
        if (p==null || p.hp<=0) return new Loss(0,0,StaggerResult.NONE,false);
        if (p.bear!=null) damage*=p.bear.incoming(physical,crit);
        boolean weak=chest && p.colossus!=null && p.colossus.hot();
        if (p.colossus!=null) damage*=weak?1.75:physical?.85:1;
        if (damage>0 && p.guardian!=null) damage*=p.guardian.incoming(attacker,front,basic,direct);
        if (p.breaks.bossBreak && p.breaks.stagger!=null) damage*=p.guardian==null?1.15:1.5;
        double hp=Math.min(p.hp,p.colossus==null?damage:p.colossus.absorb(damage));
        if(p.raid!=null){
            var raid=p.raid;
            var live=raid.live().get();
            var actor=live.stream().filter(m->m.owner().equals(attacker)).findFirst().orElse(null);
            if(actor==null || !raid.trial().roster().contains(actor))return new Loss(0,0,StaggerResult.NONE,false);
            hp=raid.trial().strike(target.id(),actor,hp,raid.tick().getAsLong(),live);
            if(hp<=0)return new Loss(0,0,StaggerResult.NONE,false);
            p.hp=raid.trial().hp();
        }else p.hp-=hp;
        if(hp>0 || poise>0)p.pursuit.interrupt();
        var loss=poise(p,weak?poise*2:poise,weak);
        boolean interrupted=loss.interrupted || p.casting && (loss.stagger.castInterrupted() || (interrupt && target.kind()!=TargetKind.BOSS));
        if (interrupted || p.hp==0) p.casting=false;
        return new Loss(hp,loss.poise,loss.stagger,interrupted);
    }
    private Loss poise(NonPlayerCombatRegistry.Pool p,double amount,boolean weak) {
        double before=p.poise, applied=Math.min(before,amount);
        p.poise-=applied;
        p.breaks.pendingHit=new PoiseInput(amount,1,false,false,p.target.kind(),p.casting);
        var loss=new AppliedLoss(AppliedLoss.Status.APPLIED,before,applied,p.poise,before>0 && p.poise==0);
        boolean interrupted=p.colossus!=null && p.colossus.bellLoss(applied);
        var stagger=PoiseManager.finish(p.breaks,loss,clock.monotonicNanos(),weak,p.guardian!=null);
        if (stagger.started() && p.guardian!=null) {
            p.guardian.stagger();
            interrupted=true;
        }
        return new Loss(0,applied,stagger,interrupted);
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
        if (p.guardian!=null && actual.kind()==CcInput.Kind.HARD_CC && result.convertedPoiseDamage()>0)
            p.guardian.breakGuard();
        if (p.hound!=null && actual.kind()==CcInput.Kind.HARD_CC && result.convertedPoiseDamage()>0)
            p.hound.hardControl();
        if (p.executioner!=null && actual.kind()==CcInput.Kind.HARD_CC && result.convertedPoiseDamage()>0)
            p.executioner.hardControl();
        if (result.effectiveDuration()>0) {
            if (actual.kind()==CcInput.Kind.HARD_CC) p.stunned=extend(p.stunned,result.effectiveDuration());
            if (actual.kind()==CcInput.Kind.ROOT) p.rooted=extend(p.rooted,result.effectiveDuration());
        }
        if (result.convertedPoiseDamage()>0 && poise(p,result.convertedPoiseDamage(),false).stagger.castInterrupted()) p.casting=false;
        return result;
    }
}
