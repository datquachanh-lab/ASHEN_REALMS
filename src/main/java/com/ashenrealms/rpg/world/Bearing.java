package com.ashenrealms.rpg.world;

import java.util.List;

/** Horizontal compass direction in Minecraft (+X east, +Z south). */
public final class Bearing {
    private static final List<String> DIRECTIONS=List.of("Đông","Đông Nam","Nam","Tây Nam","Tây","Tây Bắc","Bắc","Đông Bắc");
    private Bearing(){}
    public static String describe(double dx,double dz){
        long blocks=Math.round(Math.hypot(dx,dz));
        if(blocks==0)return "Ngay đây";
        int sector=Math.floorMod((int)Math.round(Math.atan2(dz,dx)*4/Math.PI),8);
        return DIRECTIONS.get(sector)+" ~"+blocks+" khối";
    }
}
