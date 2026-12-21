package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;

/** One grounded seal. Surviving or standing still is not a disarm. */
public final class SolarSeal {
    public static final double CORE=.85, RADIUS=2.5;
    public static final int HOLD=10;
    private final long end;
    private final Map<Life,Integer> streaks=new HashMap<>();
    private long last=Long.MIN_VALUE;
    private boolean broken;
    public SolarSeal(long end) {this.end=end;}
    public static boolean inCore(double dx,double dy,double dz) {
        return Math.abs(dy)<=.55 && Math.hypot(dx,dz)<=CORE;
    }
    public static boolean inBlast(double dx,double dy,double dz) {
        return Math.abs(dy)<=3 && Math.hypot(dx,dz)<=RADIUS;
    }
    /** Exactly one sample per world tick. A new life or missed sample starts from zero. */
    public Optional<Life> hold(long tick,Set<Life> participants) {
        if (broken || tick>=end || tick<=last)return Optional.empty();
        if (tick-last!=1)streaks.clear();
        last=tick;
        streaks.keySet().retainAll(participants);
        for (var life:participants)if(streaks.merge(life,1,Integer::sum)>=HOLD){
            broken=true;
            streaks.clear();
            return Optional.of(life);
        }
        return Optional.empty();
    }
    public boolean explodes(long tick){return !broken && tick>=end;}
}
