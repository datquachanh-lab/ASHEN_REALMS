package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Shape.*;

/** Timings are ticks. Damage is total across contacts. Clip names and durations match the native rigs. */
final class SylvarisMinis {
    private SylvarisMinis(){}
    private static Move cast(String clip,int duration,int windup,int active,int cooldown,
                             Shape shape,double range,double width,int hits,double damage,String status){
        return new Move(clip,clip.replace('_',' '),windup,active,duration-windup-active,cooldown,
            damage,new Area(shape,range,width,hits),status);
    }
    static ValtheraBehaviour profile(Valthera.Mob mob){
        var moves=new ArrayList<Move>();
        boolean ranged=false;
        switch(mob.id()){
            case "sylvaris_ancient_shellback" -> {
                moves.add(cast("shrine_shell_quake",42,21,4,142,CIRCLE,6,0,1,1.6,"Knockup"));
                moves.add(cast("leviathan_shell_charge",40,14,15,180,LINE,10,3,1,1.7,"Knockback + 0.6s Stagger"));
                moves.add(cast("sanctuary_bell_roar",46,23,5,230,CIRCLE,9,0,1,.85,"Weaken (-10% ATK, 4s)"));
                moves.add(cast("shell_bastion_stagger",48,24,4,200,ARC,5,160,1,1.35,"Poise Crush"));
            }
            case "sylvaris_archdruid_queen" -> {
                ranged=true;
                moves.add(cast("lunar_petal_verdict",36,16,3,125,BOLT,18,1.5,1,1.25,"Root (1.2s)"));
                moves.add(cast("monarch_wing_tempest",40,18,4,135,CIRCLE,6,0,1,1.15,"Knockback"));
                moves.add(cast("spirit_lantern_barrage",44,14,18,175,FAN,17,1.4,3,2.25,""));
                moves.add(cast("sylvan_eclipse_decree",52,30,5,240,ARC,12,90,1,1.7,"Slow I (2s)"));
            }
            case "sylvaris_heartwood_hydra" -> {
                moves.add(cast("briar_hydra_tri_snap",42,13,24,130,ARC,5,115,3,2.1,""));
                moves.add(cast("venom_spore_quake",38,18,4,150,CIRCLE,6,0,1,1.05,"Poison I (3s)"));
                moves.add(cast("sap_heart_eruption",48,24,6,180,STRIP,11,3,1,1.6,"Knockup"));
                moves.add(cast("root_aegis_bloom",40,20,4,210,CIRCLE,8,0,1,1.1,"Root (1.2s)"));
            }
            case "sylvaris_verdant_stag_lord" -> {
                moves.add(cast("crystal_antler_gore",36,16,3,130,ARC,4.5,80,1,1.45,"Bleed (3s)"));
                moves.add(cast("verdant_drift_cleave",38,18,4,145,ARC,6,170,1,1.3,"Knockback"));
                moves.add(cast("sylvan_crown_call",44,22,4,200,CIRCLE,8,0,1,1,"Slow I (2s)"));
                moves.add(cast("spirit_glade_dash",32,10,13,120,LINE,10,2.1,1,1.5,"Stagger (0.5s)"));
            }
            default -> throw new IllegalArgumentException(mob.id());
        }
        int basic=mob.id().equals("sylvaris_heartwood_hydra")?24:14;
        moves.add(cast("attack",basic,basic/2,2,28,ranged?BOLT:ARC,ranged?15:3,ranged?1:100,1,1,""));
        return new ValtheraBehaviour(mob.speed(),mob.speed()*1.3,24,42,mob.poise(),ranged?"h_ranged_shot":"melee",moves);
    }
}
