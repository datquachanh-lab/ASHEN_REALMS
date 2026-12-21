package com.ashenrealms.rpg.world.valthera;

import java.util.List;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Shape.*;

/** The eight clips run on the server tick clock. Phase entry cancels the old attack. */
public final class ForestWarden {
    private static Move cast(String clip,int ticks,int delay,int span,double damage,Shape shape,double range,
                             double width,int hits,String status){
        return new Move(clip,clip.replace('_',' '),delay,span,ticks-delay-span,ticks,damage,
                new Area(shape,range,width,hits),status);
    }
    public static final List<Move> MOVES=List.of(
        cast("p1_sylphara_bough_combo",44,11,24,2.4,ARC,6,130,3,""),
        cast("p1_greatleaf_aegis_slam",40,22,4,1.55,CIRCLE,7,0,1,"Slow I (2s)"),
        cast("p1_thorn_counter_thrust",38,16,4,1.6,STRIP,13,3,1,"Bleed (3s)"),
        cast("p2_verdant_seed_awakening",56,34,4,1.45,CIRCLE,9,0,1,"Weaken (-10% ATK, 4s)"),
        cast("p2_emerald_canopy_cyclone",44,15,21,2.25,CIRCLE,8,0,3,""),
        cast("p2_spirit_root_pillars",46,28,4,1.35,CIRCLE,3,0,1,"Root (1.2s)"),
        cast("p3_wrath_of_sylvaris",60,35,6,2.1,ARC,18,115,1,"Armor Break (-10% DEF, 4s)"),
        cast("p3_overgrowth_breaker_combo",52,14,30,2.7,ARC,8,155,3,""));
    public static final List<Move> IRON=List.of(
        cast("p1_mountainbreaker_combo",46,12,24,2.4,ARC,7,120,3,""),
        cast("p1_crucible_aegis_slam",44,24,4,1.55,CIRCLE,8,0,1,"Stagger (0.5s)"),
        cast("p1_hydraulic_counter_beam",42,21,5,1.6,STRIP,16,2.5,1,"Armor Break (-10% DEF, 4s)"),
        cast("p2_tidal_reactor_overdrive",56,34,4,1.45,CIRCLE,10,0,1,"Weaken (-10% ATK, 4s)"),
        cast("p2_runic_gear_cyclone",46,15,21,2.25,CIRCLE,8,0,3,""),
        cast("p2_cathedral_magma_pillars",48,30,4,1.35,CIRCLE,3,0,1,"Slow I (2s)"),
        cast("p3_cataclysm_of_khazdrumm",64,38,6,2.1,CIRCLE,12,0,1,"Poise Crush"),
        cast("p3_iron_titan_annihilation",54,16,30,2.7,ARC,9,145,3,""));
    private final List<Move> attacks;
    public ForestWarden(){attacks=MOVES;}
    public ForestWarden(UpperHunts region){
        attacks=region instanceof Frontier f?f.style(f.guardian().id()).moves().subList(0,8):region instanceof Khazrund?IRON:MOVES;
        for(int i=0;i<8;i++)if(!attacks.get(i).clip().startsWith(i<3?"p1_":i<6?"p2_":"p3_"))
            throw new IllegalArgumentException("Invalid guardian phase");
    }
    private int phase=1,index,elapsed;
    private boolean awaken;
    private Move current;
    public int phase(){return phase;}
    public Move current(){return current;}
    public int elapsed(){return elapsed;}
    public static boolean pillars(Move move){return move==MOVES.get(5) || move==IRON.get(5);}
    public static boolean awakening(Move move){return move==MOVES.get(3) || move==IRON.get(3)
            || switch(move.clip()){
                case "p2_sun_heart_awakening","p2_rose_window_shatter","p2_elemental_heart_supernova","p2_armillary_heaven_fall" -> true;
                default -> false;
            };}
    public Move next(){
        if(awaken)return attacks.get(3);
        return attacks.get(switch(phase){
            case 1 -> index%3;
            case 2 -> switch(index%3){case 0->5;case 1->4;default->2;};
            default -> switch(index%4){case 0->6;case 1->7;case 2->5;default->4;};
        });
    }
    public Move start(double distance){
        if(current!=null || distance<0 || !Double.isFinite(distance))return null;
        var move=next();
        if(!awaken && distance>(pillars(move)?32:move.area().range()))return null;
        if(awaken)awaken=false;else index++;
        elapsed=0;
        current=move;
        return move;
    }
    public int advance(double fraction,boolean interrupted){
        if(!Double.isFinite(fraction) || fraction<=0 || fraction>1)throw new IllegalArgumentException("Invalid Warden health");
        int target=fraction<=.30?3:fraction<=.65?2:1;
        if(target>phase){
            if(phase==1)awaken=true;
            phase=target;
            index=0;
            current=null;
        }
        if(interrupted){current=null;return -1;}
        if(current==null)return -1;
        if(++elapsed>=current.duration()){current=null;return -1;}
        for(int i=0;i<current.area().hits();i++)if(current.impact(i)==elapsed)return i;
        return -1;
    }
}
