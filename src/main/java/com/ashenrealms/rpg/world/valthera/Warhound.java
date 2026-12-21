package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.combat.CombatClock;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.List;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;

/** One Alpha per spawn. Bleed expires before the scent, cleansing it is a separate event. */
public final class Warhound {
    public static final String ID="valthera_gilded_warhound", JAW="gilded_jaw_rend",
            TAIL="tail_halberd_drift", HOWL="chain_snap_frenzy", FLANK="predator_stalk_dash";
    private final CombatClock clock;
    private Life prey;
    private CombatClock.Deadline scent, frenzy, exposed;
    private boolean howling, disrupted;
    public Warhound(CombatClock clock) { this.clock=clock; }
    public static ValtheraBehaviour profile() {
        return new ValtheraBehaviour(.26,.43,20,40,190,"rend",List.of(
                new Move(FLANK,"Predator Flank-Dash",5,7,8,160,1.25,new Area(Shape.LINE,5.5,1.4,1),""),
                new Move(JAW,"Gilded Jaw-Rend",6,6,8,130,2,new Area(Shape.LINE,7.5,1.6,1),""),
                new Move(TAIL,"Tail-Halberd Drift Slash",7,6,9,180,2.15,new Area(Shape.CIRCLE,3.8,360,1),""),
                new Move(HOWL,"Chain-Snap Alpha Frenzy",8,10,8,320,1.5,new Area(Shape.CIRCLE,7,360,1),""),
                new Move("attack","rend",5,3,10,20,1,new Area(Shape.ARC,2.5,100,1),"")));
    }
    private boolean active(CombatClock.Deadline d) { return d!=null && d.isActiveAt(clock.monotonicNanos()); }
    public Life prey() { return active(scent)?prey:null; }
    public boolean exposed() { return active(exposed); }
    public double power() { return active(frenzy)?1.25:1; }
    public double speed(Life focus) { return power()*(focus!=null && focus.equals(prey())?1.15:1); }
    public void mark(Life who) {
        if (exposed()) return;
        prey=who;
        scent=clock.deadlineAfter(6_000_000_000L);
    }
    public void cleansed(Life who) { if (who.equals(prey())) losePrey(); }
    public void losePrey() {
        if (exposed()) return;
        prey=null;
        scent=null;
        exposed=clock.deadlineAfter(1_200_000_000L);
        interrupt();
    }
    public void hardControl() { if (howling) disrupted=true; }
    public void interrupt() { howling=false; disrupted=false; }
    public boolean disrupted() { return disrupted; }
    public void howl() {
        if (howling && !disrupted && !exposed()) frenzy=clock.deadlineAfter(7_000_000_000L);
        interrupt();
    }
    public Move choose(Brain brain,long tick,double distance,String role) {
        if (exposed()) return null;
        boolean flank=switch(role) {case "ranger","arcanist","warden" -> true;default -> false;};
        Move m=brain.begin(tick,distance,false,move->!FLANK.equals(move.clip())
                || flank && distance>=1 && brain.ready(JAW,tick),1);
        howling=m!=null && HOWL.equals(m.clip());
        return m;
    }
}
