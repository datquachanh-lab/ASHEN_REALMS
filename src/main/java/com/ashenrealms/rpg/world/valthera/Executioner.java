package com.ashenrealms.rpg.world.valthera;

import java.util.List;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;

/** Per spawn. The banner stays anchored at the shout, never at the moving target. */
public final class Executioner {
    public static final String ID="valthera_crimson_executioner";
    public static final String VERDICT="guillotine_verdict", TEMPEST="crimson_tempest",
            HOOK="shield_hook_drag", BANNER="dreadlord_banner_decree";
    private boolean called, chanting, raised, disrupted;
    private long expires, exposedUntil;
    private double x,y,z;

    public static ValtheraBehaviour profile() {
        return new ValtheraBehaviour(.21,.34,18,40,220,"cleave",List.of(
                new Move(BANNER,"Dreadlord Banner Decree",9,10,10,440,1.65,new Area(Shape.CIRCLE,7,360,1),"Slow I (2s)"),
                new Move(VERDICT,"Guillotine Verdict",10,4,9,160,2.25,new Area(Shape.STRIP,5,2,1),""),
                new Move(TEMPEST,"Crimson Tempest",8,16,9,230,2.45,new Area(Shape.CIRCLE,4.5,360,3),"Bleed II (4s)"),
                new Move(HOOK,"Shield-Hook & Cleave",6,8,10,180,1.9,new Area(Shape.ARC,3.8,120,2),"Bleed (3s)"),
                new Move("attack","cleave",7,3,12,26,1,new Area(Shape.ARC,2.8,100,1),"")));
    }

    public Move choose(Brain brain,long tick,double distance,double fraction) {
        if (exposed(tick) || chanting) return null;
        boolean trigger=!called && fraction>0 && fraction<=.55;
        Move move=brain.begin(tick,distance,false,m->!BANNER.equals(m.clip()) || trigger,active(tick)?1.2:1);
        if (move!=null && BANNER.equals(move.clip())) { called=true; chanting=true; }
        return move;
    }
    public void hardControl() { if (chanting) disrupted=true; }
    public boolean disrupted() { return disrupted; }
    public void raise(long tick,double x,double y,double z) {
        if (!chanting || disrupted) return;
        chanting=false;
        raised=true;
        expires=tick+240;
        this.x=x; this.y=y; this.z=z;
    }
    public boolean interrupt(long tick) {
        if (!chanting) return false;
        disrupted=false;
        chanting=false;
        exposedUntil=tick+24;
        return true;
    }
    public boolean advance(long tick,double px,double py,double pz) {
        if (!raised) return false;
        if (tick>=expires) { raised=false; return false; }
        if (Math.hypot(px-x,pz-z)<=7 && Math.abs(py-y)<=2.5) return false;
        raised=false;
        exposedUntil=tick+24;
        return true;
    }
    public boolean active(long tick) { return raised && tick<expires; }
    public boolean exposed(long tick) { return tick<exposedUntil; }
    public double x() { return x; }
    public double y() { return y; }
    public double z() { return z; }
    public static boolean covers(Move move,double forward,double lateral,int hit) {
        return move.area().covers(forward,lateral,hit) &&
                (!HOOK.equals(move.clip()) || hit!=0 || Math.hypot(forward,lateral)<=3);
    }
}
