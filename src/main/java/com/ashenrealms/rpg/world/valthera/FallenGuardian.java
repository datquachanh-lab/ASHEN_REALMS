package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;

/** World-thread fight timeline. Tick 0 is the activation of a single keyed encounter. */
public final class FallenGuardian {
    public static final String SOLARIS="p1_solaris_combo", SLAM="p1_aegis_fortress_slam",
            COUNTER="p1_aegis_counter_thrust", AWAKEN="p2_solar_heart_awakening",
            CYCLONE="p2_sovereign_sun_cyclone", PILLARS="p2_radiant_pillars",
            JUDGMENT="p3_judgment_of_valthera", ECLIPSE="p3_eclipse_breaker_combo";
    private static Move move(String clip,int windup,int active,int recovery,int cooldown,double multiplier,
                             Shape shape,double radius,double width,int hits) {
        return new Move(clip,clip,windup,active,recovery,cooldown,multiplier,new Area(shape,radius,width,hits),"");
    }
    public static ValtheraBehaviour profile() {
        return new ValtheraBehaviour(.20,.33,45,92,420,"attack",List.of(
            move(AWAKEN,17,9,10,19980,2.5,Shape.CIRCLE,9.5,360,1),
            move(COUNTER,8,4,10,120,2.1,Shape.STRIP,6.5,1.8,1),
            move(JUDGMENT,19,8,30,400,3.5,Shape.STRIP,11.5,3.5,1),
            move(ECLIPSE,6,18,24,220,2.95,Shape.ARC,6.5,160,3),
            move(CYCLONE,9,18,10,260,2.75,Shape.CIRCLE,5.5,360,3),
            move(PILLARS,10,10,9,280,2.3,Shape.CIRCLE,32,360,1),
            move(SOLARIS,7,15,20,140,2.35,Shape.ARC,6,150,2),
            move(SLAM,9,5,11,190,2.2,Shape.ARC,6.5,110,1),
            move("attack",7,4,14,25,1,Shape.ARC,3.5,110,1)));
    }
    private final int size;
    private final Map<String,Long> due=new HashMap<>();
    private long tick=-1,guardAt=360,guardEnd,freeAt;
    private int phase=1,charge;
    private UUID first,retaliate;
    private boolean awakened,staggered,adds;
    private Move casting;
    private long started;
    private int landed;
    public FallenGuardian(int size) {
        if(size<1 || size>5) throw new IllegalArgumentException("Invalid trial size");
        this.size=size;
    }
    public int phase(){return phase;}
    public int charge(){return charge;}
    public boolean enraged(){return tick>=9600;}
    public boolean guarding(){return phase<3 && !staggered && tick>=0 && tick<guardEnd;}
    public UUID counterTarget(){return retaliate;}
    public boolean summoning(){return adds;}
    public void summoned(){adds=false;}
    public int seals(){return size<3?1:size==5?3:2;}
    public int pillars(){return size<3?3:size==5?5:4;}
    public void solarHit(){if(phase>=2 && !staggered)charge=Math.min(3,charge+1);}
    public void breakGuard(){guardEnd=0;first=null;retaliate=null;}
    public void stagger(){
        staggered=true;
        breakGuard();
        charge=0;
        interrupt();
    }
    public double incoming(UUID attacker,boolean frontal,boolean basic,boolean direct) {
        if(!direct || !guarding())return 1;
        if(!frontal){first=null;return 1;}
        if(!basic || attacker==null) first=null;
        else if(attacker.equals(first) && due.getOrDefault(COUNTER,0L)<=tick) {
            breakGuard();
            retaliate=attacker;
            interrupt();
            freeAt=tick;
        } else first=attacker;
        return .4;
    }
    public void advance(long now,double fraction,boolean broken) {
        if(now<0 || now<tick || !Double.isFinite(fraction) || fraction<0 || fraction>1)
            throw new IllegalArgumentException("Invalid Guardian clock or health");
        tick=now;
        if(broken){stagger();return;}
        staggered=false;
        if(guardEnd<=now)first=null;
        if(phase==1 && fraction<=.65) {
            phase=2;
            breakGuard();
            interrupt();
            freeAt=now;
        }
        if(phase==2 && awakened && fraction<.30) {
            phase=3;
            breakGuard();
            due.replaceAll((clip,at)->at>now?now+(long)Math.ceil((at-now)*.8):at);
        }
        if(phase<3 && now>=guardAt && casting==null && (phase==1 || awakened) && now>=freeAt && retaliate==null) {
            guardEnd=now+50;
            guardAt=now+360;
            first=null;
        }
    }
    public Move current(){return casting;}
    public long elapsed(){return tick-started;}
    public boolean waiting(){return staggered || guarding() || tick<freeAt;}
    public void interrupt(){casting=null;landed=0;}
    private static final List<Move> MOVES=profile().moves();
    public Move begin(double distance) {
        if(tick<0 || waiting() || casting!=null || !Double.isFinite(distance) || distance<0)return null;
        for(var move:MOVES) {
            String clip=move.clip();
            if(phase==2 && !awakened) {
                if(!AWAKEN.equals(clip))continue;
            } else if(AWAKEN.equals(clip))continue;
            else if(COUNTER.equals(clip)) {
                if(retaliate==null)continue;
                retaliate=null;
            } else if(distance>move.area().range() || (clip.startsWith("p3_") && phase<3)
                    || (clip.startsWith("p2_") && phase<2))continue;
            if(tick<due.getOrDefault(clip,0L))continue;
            casting=move;
            started=tick;
            landed=0;
            freeAt=tick+move.duration();
            if (!AWAKEN.equals(clip))due.put(clip,tick+(phase==3?(int)Math.ceil(move.cooldown()*.8):move.cooldown()));
            return move;
        }
        return null;
    }
    /** Fires only at the actual impact tick. No replay of skipped impacts. */
    public int impact(){
        if(casting==null || staggered)return -1;
        if(elapsed()>=casting.windup()+casting.active()){interrupt();return -1;}
        int count=casting.area().hits();
        while(landed<count && casting.impact(landed)<elapsed())landed++;
        if(landed==count || casting.impact(landed)!=elapsed())return -1;
        if(AWAKEN.equals(casting.clip()) && !awakened) {awakened=true;adds=size>=3;}
        return landed++;
    }
    public double multiplier(Move move){
        return move.damage()/move.area().hits()*(JUDGMENT.equals(move.clip())?1+charge*.10:1)*(enraged()?1.25:1);
    }
    public static boolean covers(Move move,int hit,double f,double s) {
        if(hit<0 || hit>=move.area().hits() || !Double.isFinite(f) || !Double.isFinite(s))return false;
        double d=Math.hypot(f,s);
        return switch(move.clip()){
            case SOLARIS -> hit==0?d<=5.5 && f>=d*Math.cos(Math.toRadians(75)):f>=0 && f<=6 && Math.abs(s)<=1.25;
            case SLAM -> move.area().covers(f,s,hit) && (d<=5.5 || Math.abs(s)<=1.8);
            case ECLIPSE -> hit==2?f>=0 && d<=6.5 && Math.abs(s)<=2.25:
                    d<=5.5 && (f*.8660254+s*(hit==0?.5:-.5))>=d*Math.cos(Math.toRadians(80));
            case JUDGMENT -> move.area().covers(f,s,hit) || Math.abs(s)<=4.5
                    && (Math.abs(f-3)<=.6 || Math.abs(f-6)<=.6 || Math.abs(f-9)<=.6);
            case PILLARS -> false;
            default -> move.area().covers(f,s,hit);
        };
    }
}
