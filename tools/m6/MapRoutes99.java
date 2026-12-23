package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerBestiary;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.Path;
import java.util.Locale;

public final class MapRoutes99 {
    static void smith(String world,Valthera.Giver npc) {
        System.out.println(npc.id()+" red_marker "+world+" "+npc.x()+" "+npc.y()+" "+npc.z());
    }
    public static void main(String[] args) throws Exception {
        Path dir=Path.of(args[0]);
        var book=TowerBestiary.load();
        var worlds=TowerPortal.FLOORS;
        for(var route:TowerPortal.Route.values()){
            var p=route.origin;
            System.out.println("gate_"+route.name().toLowerCase(Locale.ROOT)+" white_banner "
                    +p.world()+" "+p.x()+" "+p.y()+" "+p.z());
        }
        smith(TowerPortal.HUB,NexusDesk.FORGE.npc);
        for(int f=1;f<=worlds.size();f++){
            String world=worlds.get(f-1);
            UpperHunts floor=switch(f) {
                case 1 -> null;
                case 2 -> new Sylvaris(dir);
                case 3 -> new Khazrund(book,dir);
                default -> new Frontier(book,f,dir);
            };
            var npcs=floor==null?Valthera.load(dir.resolve("valthera-layout.yml")).residents():floor.givers();
            var smiths=npcs.stream().filter(g->NexusDesk.floorForge(world,g)).toList();
            if(smiths.size()!=1)throw new IllegalStateException(world);
            smith(world,smiths.getFirst());
            if(args.length==2 && args[1].equals("--residents"))
                for(var npc:npcs) if(!NexusDesk.floorForge(world,npc)) smith(world,npc);
        }
    }
}
