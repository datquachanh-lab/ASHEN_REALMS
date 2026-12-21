package com.ashenrealms.rpg.world.valthera;

import java.util.List;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;

/** One bell attempt per spawn. Resolve on the encounter clock even when the focus leaves. */
public final class Colossus {
    public static final String ID="valthera_wardstone_colossus", SWEEP="obelisk_ruin_sweep",
            QUAKE="cathedral_bell_quake", CRASH="furnace_brazier_crash", AEGIS="wardstone_aegis_resonance";
    private final double capacity;
    private long tick, due=-1, hotUntil, shieldUntil;
    private boolean attempted, disrupted;
    private double progress, remaining;

    public Colossus(double maxHp) {
        if (!(maxHp>0) || !Double.isFinite(maxHp)) throw new IllegalArgumentException("HP");
        capacity=maxHp*.12;
    }
    public static ValtheraBehaviour profile() {
        return new ValtheraBehaviour(.16,.25,18,40,260,"siege",List.of(
            new Move(AEGIS,"Wardstone Aegis Resonance",19,6,9,480,1.4,new Area(Shape.CIRCLE,6,360,1),"Knockback"),
            new Move(SWEEP,"Obelisk Ruin Sweep",10,5,9,150,1.95,new Area(Shape.ARC,5.5,180,1),"Heavy Knockback"),
            new Move(QUAKE,"Cathedral Bell-Quake",11,8,10,240,2.35,new Area(Shape.CIRCLE,7,360,2),""),
            new Move(CRASH,"Furnace Brazier Crash",12,6,13,280,2.6,new Area(Shape.STRIP,8.5,2.5,1),""),
            new Move("attack","siege",9,4,13,30,1,new Area(Shape.ARC,3,110,1),"")));
    }
    public Move choose(Brain brain, double distance,double hpFraction) {
        boolean trigger=!attempted && hpFraction>0 && hpFraction<=.5;
        Move m=brain.begin(tick,distance,false,move->!AEGIS.equals(move.clip()) || trigger,1);
        if (m!=null && AEGIS.equals(m.clip())) {
            attempted=true;
            due=tick+m.windup();
        }
        return m;
    }
    /** True only once when the threshold cancelled this particular cast. */
    public boolean advance(long now) {
        if(now<tick) throw new IllegalArgumentException("Tick regression");
        tick=now;
        if (due>=0 && tick>=due) {
            shieldUntil=due+200;
            remaining=capacity;
            due=-1;
        }
        if (tick>=shieldUntil) remaining=0;
        boolean interrupt=disrupted;
        disrupted=false;
        return interrupt;
    }
    public boolean bellLoss(double applied) {
        if (due<0 || !(applied>0) || !Double.isFinite(applied)) return false;
        progress+=applied;
        if (progress<120) return false;
        due=-1;
        disrupted=true;
        return true;
    }
    public boolean ringing() { return due>=0; }
    public void overheat() { hotUntil=tick+44; }
    public boolean hot() { return tick<hotUntil; }
    public double shield() { return remaining; }
    public double absorb(double incoming) {
        if(incoming<0 || !Double.isFinite(incoming)) throw new IllegalArgumentException("Damage");
        double blocked=Math.min(remaining,incoming);
        remaining-=blocked;
        return incoming-blocked;
    }
    public static boolean covers(Move move,double forward,double side,int hit) {
        return move.area().covers(forward,side,hit) && (!QUAKE.equals(move.clip())
            || (hit==0)==(Math.hypot(forward,side)<=3.5));
    }
}
