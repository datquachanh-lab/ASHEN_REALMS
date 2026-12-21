package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.Valthera.Giver;
import java.util.List;

/** Live services from m4_npcs_cities. Keep the archive lectern at (0,100,-32) accessible. */
enum NexusDesk {
    GUIDE("guide","Keeper of the Mark",0,-10),
    FORGE("blacksmith","Grand Blacksmith Orin",22,-8),
    MARKET("auctioneer","Auctioneer Valen",-22,-8),
    GUILD("guild_registrar","Guild Registrar Mara",-18,18),
    ENVOY("faction_envoy","Council Envoy",0,24),
    ARCHIVE("relic_keeper","Chronicle Archivist",0,-30),
    TRAVEL("portal_master","Tower Wayfarer",0,38);

    final Giver npc;
    NexusDesk(String suffix,String name,int x,int z){
        npc=new Giver("npc_nexus_"+suffix,name,x,100,z);
    }
    static final List<Giver> ALL=java.util.Arrays.stream(values()).map(d->d.npc).toList();

    static NexusDesk find(String world,Giver npc){
        if(TowerPortal.HUB.equals(world))
            for(var desk:values())if(desk.npc.equals(npc))return desk;
        return null;
    }
    static boolean floorForge(String world,Giver npc){
        int n=TowerPortal.FLOORS.indexOf(world)+1;
        return n>0 && npc.id().equals("npc_world_0"+n+"_blacksmith");
    }
    static String guide(boolean trained,boolean hasClass,String training){
        if(!trained)return training!=null && !training.isBlank()?training:"Gõ /ashen profile để xem bước hướng dẫn tiếp theo.";
        if(!hasClass)return "Chọn lớp bằng /ashen class trước khi lên đường.";
        return "Gặp Tower Wayfarer ở (0, 100, 38) để tìm cổng. Orin mở Lò Rèn tại (22, 100, −8).";
    }
}
