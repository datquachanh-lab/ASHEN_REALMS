package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;

/** Snapshot the same desk coordinates that Core uses for its seven services. */
public final class Nexus110 {
    public static void main(String[] args) throws Exception {
        MapRoutes99.main(args);
        for(var desk:NexusDesk.values()){
            if(desk==NexusDesk.FORGE)continue;
            var p=desk.npc;
            System.out.println(p.id()+" service "+TowerPortal.HUB+" "+p.x()+" "+p.y()+" "+p.z());
        }
    }
}
