package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.combat.CombatClock;
import java.util.List;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;

/** One binding per spawn, never shared across players or encounters. */
public final class Warbear {
    public static final String ID="valthera_armored_warbear";
    public static final String MAUL="ironclad_earth_maul", TRAMPLE="siege_barding_trample",
            ROAR="fortress_war_roar", SHATTER="barding_shatter_stagger";
    private final CombatClock clock;
    private CombatClock.Deadline exposed, fortified;
    private int plates=3;
    private boolean charging;

    public Warbear(CombatClock clock) { this.clock=clock; }
    public static ValtheraBehaviour profile() {
        return new ValtheraBehaviour(.20,.35,18,40,250,"maul",List.of(
                new Move(MAUL,"Ironclad Earth-Maul",10,5,11,150,2.15,new Area(Shape.ARC,4.5,130,1),""),
                new Move(TRAMPLE,"Siege Barding Trample",9,8,11,210,2.35,new Area(Shape.LINE,9.5,2.8,1),""),
                new Move(ROAR,"Fortress War-Roar",8,11,9,320,1.6,new Area(Shape.CIRCLE,6.5,360,1),""),
                new Move("attack","maul",8,3,13,28,1,new Area(Shape.ARC,3,100,1),"")));
    }
    public int plates() { return plates; }
    public boolean stunned() { return exposed!=null && exposed.isActiveAt(clock.monotonicNanos()); }
    public double speed() { return plates==0?1.15:1; }
    public double armor() { return fortified!=null && fortified.isActiveAt(clock.monotonicNanos())?1.2:1; }
    public double incoming(boolean physical,boolean critical) {
        double factor=physical && plates>0?.75:1;
        if (plates==0 && critical) factor*=1.25;
        return stunned()?factor*1.5:factor;
    }
    public void roar() { if(!stunned()) fortified=clock.deadlineAfter(6_000_000_000L); }
    public void launch() { charging=!stunned(); }
    public void cancel() { charging=false; }
    public boolean shatter() {
        if (!charging) return false;
        charging=false;
        if (plates>0) plates--;
        exposed=clock.deadlineAfter(1_650_000_000L);
        return true;
    }
}
