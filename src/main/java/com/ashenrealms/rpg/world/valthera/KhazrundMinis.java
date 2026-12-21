package com.ashenrealms.rpg.world.valthera;

import java.util.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.*;
import static com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Shape.*;

final class KhazrundMinis {
    private KhazrundMinis(){}
    private static Move cast(String clip,int duration,int windup,int active,int cooldown,
                             Shape shape,double range,double width,int hits,double damage,String status){
        return new Move(clip,clip.replace('_',' '),windup,active,duration-windup-active,cooldown,
            damage,new Area(shape,range,width,hits),status);
    }
    static ValtheraBehaviour profile(Valthera.Mob mob){
        var moves=new ArrayList<Move>();
        switch(mob.id()){
            case "khazdrumm_clockwork_sovereign" -> {
                moves.add(cast("quad_blade_verdict",38,12,18,140,ARC,5,135,4,2,""));
                moves.add(cast("zodiac_gear_tempest",42,19,10,165,CIRCLE,7,0,2,1.6,""));
                moves.add(cast("piston_hook_pull",36,16,4,155,BOLT,15,1.3,1,1.1,"Piston Pull"));
                moves.add(cast("imperial_chronos_decree",52,30,5,230,CIRCLE,10,0,1,1.3,"Slow I (2.5s)"));
            }
            case "khazdrumm_crystal_wyrm" -> {
                moves.add(cast("amethyst_fang_sweep",40,17,5,125,ARC,6,155,1,1.5,"Bleed (3s)"));
                moves.add(cast("geode_chasm_quake",42,21,5,160,CIRCLE,7,0,1,1.4,"Knockup"));
                moves.add(cast("prism_spire_eruption",46,22,6,185,STRIP,13,3,1,1.55,"Root (1.2s)"));
                moves.add(cast("crystal_resonance_aegis",44,21,5,200,CIRCLE,8,0,1,1.1,"Heavy Knockback"));
            }
            case "khazdrumm_forge_scorpion" -> {
                moves.add(cast("siege_pincer_crush",36,16,4,120,ARC,4,90,1,1.45,"Poise Crush"));
                moves.add(cast("molten_stinger_impale",40,18,4,145,STRIP,9,1.8,1,1.55,"Armor Break (-10% DEF, 4s)"));
                moves.add(cast("blackforge_tail_sweep",42,20,5,190,ARC,6,170,1,1.35,"Knockback"));
                moves.add(cast("boiler_carapace_vent",38,17,8,210,CIRCLE,6,0,2,1.6,""));
            }
            case "khazdrumm_furnace_behemoth" -> {
                moves.add(cast("molten_crucible_quake",42,21,4,142,CIRCLE,6,0,1,1.6,"Knockup"));
                moves.add(cast("furnace_spider_trample",40,14,15,180,LINE,11,3,1,1.7,"Knockback + 0.6s Stagger"));
                moves.add(cast("smokestack_cinder_roar",46,23,5,230,ARC,10,135,1,1.1,"Weaken (-10% ATK, 4s)"));
                moves.add(cast("slag_core_overheat",50,26,12,235,CIRCLE,8,0,3,2.1,""));
            }
            default -> throw new IllegalArgumentException(mob.id());
        }
        int basic=mob.id().equals("khazdrumm_crystal_wyrm")?24:14;
        moves.add(cast("attack",basic,basic/2,2,28,ARC,3,100,1,1,""));
        return new ValtheraBehaviour(mob.speed(),mob.speed()*1.3,24,42,mob.poise(),"melee",moves);
    }
}
