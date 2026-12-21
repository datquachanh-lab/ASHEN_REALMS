package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.Valthera.Giver;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraNexusDeskTest {
    @Test void exactWorldAndIdentity(){
        assertEquals(7,NexusDesk.ALL.stream().distinct().count());
        assertEquals(new Giver("npc_nexus_auctioneer","Auctioneer Valen",-22,100,-8),NexusDesk.MARKET.npc);
        assertEquals(new Giver("npc_nexus_guild_registrar","Guild Registrar Mara",-18,100,18),NexusDesk.GUILD.npc);
        for(var npc:NexusDesk.ALL){
            assertEquals(npc,NexusDesk.find(TowerPortal.HUB,npc).npc);
            assertNull(NexusDesk.find(TowerPortal.FINALE,npc));
            assertNull(NexusDesk.find(TowerPortal.HUB,new Giver(npc.id(),npc.name(),npc.x()+1,npc.y(),npc.z())));
            assertFalse(npc.z()==-32 || npc.z()==-24);
            assertFalse(TowerPortal.HOME.inside(TowerPortal.HUB,npc.x(),npc.y(),npc.z()));
            for(String world:TowerPortal.FLOORS){
                assertNull(NexusDesk.find(world,npc));
                assertFalse(NexusDesk.floorForge(world,npc));
            }
        }
    }
    @Test void crossFloorServiceRejected(){
        for(int i=1;i<=7;i++){
            var smith=new Giver("npc_world_0"+i+"_blacksmith","Smith",0,0,0);
            for(int j=1;j<=7;j++)assertEquals(i==j,NexusDesk.floorForge(TowerPortal.FLOORS.get(j-1),smith));
            assertFalse(NexusDesk.floorForge(TowerPortal.HUB,smith));
            assertFalse(NexusDesk.floorForge(TowerPortal.FLOORS.get(i-1),new Giver("npc_world_0"+i+"_quest","",0,0,0)));
        }
    }
    @Test void guideNeverSkipsTraining(){
        assertEquals("next",NexusDesk.guide(false,true,"next"));
        assertTrue(NexusDesk.guide(false,false,null).contains("/ashen profile"));
        assertTrue(NexusDesk.guide(true,false,null).contains("/ashen class"));
        assertTrue(NexusDesk.guide(true,true,null).contains("Wayfarer"));
    }
}
