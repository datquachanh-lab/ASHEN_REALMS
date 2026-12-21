package com.ashenrealms.rpg.world;

import java.util.List;
import com.ashenrealms.rpg.character.CharacterData;

/** The M4 map contract. Registered geography does not grant progression or load any world. */
public final class TowerPortal {
    private TowerPortal(){}
    public static final String HUB="world_nexus";
    public static final String FINALE="world_eternal_nexus";
    public static final List<String> FLOORS=List.of("floor_01_valthera","floor_02_sylvaris","floor_03_khaz_drumm",
            "floor_04_drakgor","floor_05_noctharis","floor_06_draconis","floor_07_aetherion");
    public record Arch(String world,int x,int y,int z) {
        public boolean inside(String from,int bx,int by,int bz){
            return world.equals(from) && bx>=x-1 && bx<=x+1 && by==y && bz>=z-1 && bz<=z+1;
        }
    }
    public static Arch entrance(int floor){
        if(floor<1 || floor>FLOORS.size())throw new IllegalArgumentException("Floor");
        return new Arch(HUB,(floor-4)*12,100,50);
    }
    public static final Arch HOME=new Arch(HUB,0,100,44);
    public static final Arch RETURN=new Arch(FLOORS.getFirst(),95,66,212);
    public static final Arch CANOPY=new Arch(FLOORS.get(1),0,70,0);
    public static final Arch CANOPY_RETURN=new Arch(FLOORS.get(1),0,70,84);
    public static final Arch IRONHEARTH=new Arch(FLOORS.get(2),0,62,0);
    public static final Arch IRONHEARTH_RETURN=new Arch(FLOORS.get(2),0,62,84);
    public static final Arch SUNFANG=new Arch(FLOORS.get(3),0,66,0);
    public static final Arch SUNFANG_RETURN=new Arch(FLOORS.get(3),0,66,84);
    public enum Route {
        DAWNWATCH(entrance(1),null),
        DAWNWATCH_HOME(RETURN,HOME),
        SYLVARIS(entrance(2),CANOPY),
        SYLVARIS_HOME(CANOPY_RETURN,HOME),
        KHAZRUND(entrance(3),IRONHEARTH),
        KHAZRUND_HOME(IRONHEARTH_RETURN,HOME),
        DRAKGOR(entrance(4),SUNFANG),
        DRAKGOR_HOME(SUNFANG_RETURN,HOME),
        NOCTHARIS(entrance(5),new Arch(FLOORS.get(4),0,70,0)),
        NOCTHARIS_HOME(new Arch(FLOORS.get(4),0,70,84),HOME),
        DRACONIS(entrance(6),new Arch(FLOORS.get(5),0,80,0)),
        DRACONIS_HOME(new Arch(FLOORS.get(5),0,80,84),HOME),
        AETHERION(entrance(7),new Arch(FLOORS.get(6),0,108,0)),
        AETHERION_HOME(new Arch(FLOORS.get(6),0,108,84),HOME),
        ETERNAL(new Arch(HUB,0,100,-50),new Arch(FINALE,0,100,0)),
        ETERNAL_HOME(new Arch(FINALE,0,100,24),HOME);

        // The outer class supplies the coordinates used by the enum constructors.
        // Cache values only after all enum constants have been initialized.
        private static final Route[] ALL=values();
        public final Arch origin;
        private final Arch fixed;
        Route(Arch origin,Arch fixed){this.origin=origin;this.fixed=fixed;}
        public Arch destination(Arch dawnwatch){
            if(fixed!=null)return fixed;
            if(!RETURN.world.equals(dawnwatch.world) || RETURN.inside(dawnwatch.world,dawnwatch.x,dawnwatch.y,dawnwatch.z))
                throw new IllegalArgumentException("Invalid Dawnwatch destination");
            return dawnwatch;
        }
        public boolean enabled(boolean sylvaris){
            return enabled(sylvaris,false);
        }
        public boolean enabled(boolean sylvaris,boolean khazrund){
            return enabled(sylvaris,khazrund,false);
        }
        public int destinationFloor(){
            if(this==ETERNAL)return -1;
            return fixed==null?1:FLOORS.indexOf(fixed.world)+1;
        }
        public boolean enabled(boolean sylvaris,boolean khazrund,boolean drakgor,boolean... upper){
            if(this==ETERNAL)return upper.length>=4 && upper[3] && AETHERION.enabled(sylvaris,khazrund,drakgor,upper);
            int dest=destinationFloor();
            if(dest<2)return true;
            if(!sylvaris || dest>=3 && !khazrund || dest>=4 && !drakgor)return false;
            for(int i=0;i<dest-4;i++)if(i>=upper.length || !upper[i])return false;
            return true;
        }
    }
    public static Route returnFor(String world){
        if(world==null || !gated(world))return null;
        for(var r:Route.ALL)if(r.origin.world().equals(world) && r.destinationFloor()==0)return r;
        return null;
    }
    public static Route entryFor(String world){
        if(FINALE.equals(world))return Route.ETERNAL;
        if(world==null)return null;
        int floor=FLOORS.indexOf(world)+1;
        if(floor==0)return null;
        for(var r:Route.ALL)if(r.destinationFloor()==floor)return r;
        throw new IllegalStateException("Missing entry for "+world);
    }
    public static Arch upperTown(String world){
        if(FINALE.equals(world))return null;
        for(var route:Route.ALL)
            if(route.fixed!=null && route.origin.world.equals(HUB) && route.fixed.world.equals(world))return route.fixed;
        return null;
    }
    /** Live display only. Both Nexus worlds have no floor number. */
    public record Place(String label,String compact,String floorNumber){}
    private static final List<String> NAMES=List.of("Valthera","Sylvaris","Khazrund","Drak’Gor","Noctharis","Draconis","Aetherion");
    public static String floorName(int floor) {
        return NAMES.get(floor - 1);
    }
    public static Place place(String world){
        if(world==null)return null;
        if(HUB.equals(world))return new Place("Nexus","Nexus","");
        if(FINALE.equals(world))return new Place("Eternal Nexus","E. Nexus","");
        int i=FLOORS.indexOf(world);
        if(i<0)return null;
        String number=Integer.toString(i+1);
        return new Place("Tầng "+number+" · "+NAMES.get(i),number,number);
    }
    /** Display only. Never use this projection as an unlock, save or equipment input. */
    public static CharacterData profileSnapshot(CharacterData source,String world){
        var snapshot=source.copy();
        int floor=world==null?0:FLOORS.indexOf(world)+1;
        if(floor>0)snapshot.setCurrentFloor(floor);
        return snapshot;
    }
    public static Route route(String world,int x,int y,int z){
        for(var route:Route.ALL)if(route.origin.inside(world,x,y,z))return route;
        return null;
    }
    public static boolean gated(String world){
        return FINALE.equals(world) || FLOORS.contains(world);
    }
    public static boolean protectedCrossing(String from,String to){
        return !from.equals(to) && (gated(from) || gated(to));
    }
}
