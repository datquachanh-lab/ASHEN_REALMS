package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import org.junit.jupiter.api.Test;
import java.util.HashSet;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraPortalTest {
    @Test void profileFollowsWorldWithoutChangingGameplayOrGrantingAccess(){
        var data=com.ashenrealms.rpg.character.CharacterData.createNew(java.util.UUID.randomUUID(),"QA",
                com.ashenrealms.rpg.race.Race.HUMAN,1,1000);
        for(int i=1;i<=7;i++){
            var display=TowerPortal.profileSnapshot(data,TowerPortal.FLOORS.get(i-1));
            assertNotSame(data,display);
            assertEquals(i,display.getCurrentFloor());
            assertEquals(data.getUuid(),display.getUuid());
            assertEquals(data.generation(),display.generation());
            assertEquals(1,data.getCurrentFloor());
        }
        assertEquals(1,TowerPortal.profileSnapshot(data,TowerPortal.HUB).getCurrentFloor());
        assertEquals(1,TowerPortal.profileSnapshot(data,"floor_03_other").getCurrentFloor());
    }
    @Test void routesAreDirectionalAndNoArrivalTriggersASecondJump(){
        var stone=new TowerPortal.Arch("floor_01_valthera",95,66,175);
        for(var route:TowerPortal.Route.values()){
            var start=route.origin;
            var end=route.destination(stone);
            assertNotEquals(start.world(),end.world());
            assertNull(TowerPortal.route(end.world(),end.x(),end.y(),end.z()));
            for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++)
                assertEquals(route,TowerPortal.route(start.world(),start.x()+dx,start.y(),start.z()+dz));
        }
        assertThrows(IllegalArgumentException.class,()->TowerPortal.Route.DAWNWATCH.destination(TowerPortal.RETURN));
        assertFalse(TowerPortal.Route.SYLVARIS.enabled(false));
        assertTrue(TowerPortal.Route.SYLVARIS_HOME.enabled(false));
        assertTrue(TowerPortal.Route.SYLVARIS.enabled(true));
        assertEquals(TowerPortal.Route.SYLVARIS,TowerPortal.route("world_nexus",-24,100,50));
        assertEquals(TowerPortal.Route.SYLVARIS_HOME,TowerPortal.route("floor_02_sylvaris",0,70,84));
        assertNull(TowerPortal.route("floor_01_valthera",0,70,84));
        assertEquals(TowerPortal.Route.KHAZRUND,TowerPortal.route("world_nexus",-12,100,50));
        assertEquals(TowerPortal.Route.KHAZRUND_HOME,TowerPortal.route("floor_03_khaz_drumm",0,62,84));
        assertEquals(TowerPortal.IRONHEARTH,TowerPortal.Route.KHAZRUND.destination(stone));
        assertEquals(TowerPortal.HOME,TowerPortal.Route.KHAZRUND_HOME.destination(stone));
        for(boolean syl:new boolean[]{false,true})for(boolean khaz:new boolean[]{false,true}){
            assertEquals(syl && khaz,TowerPortal.Route.KHAZRUND.enabled(syl,khaz));
            assertTrue(TowerPortal.Route.KHAZRUND_HOME.enabled(syl,khaz));
        }
        assertFalse(TowerPortal.Route.KHAZRUND.enabled(true));
        assertNull(TowerPortal.route("floor_02_sylvaris",0,62,84));
        for(int n=5;n<=7;n++){
            var arch=TowerPortal.entrance(n);
            var route=TowerPortal.route(arch.world(),arch.x(),arch.y(),arch.z());
            assertNotNull(route);
            assertEquals(n,route.destinationFloor());
            assertFalse(route.enabled(true,true,true));
            var town=TowerPortal.upperTown(TowerPortal.FLOORS.get(n-1));
            assertEquals(town,route.destination(stone));
            assertEquals(new int[]{70,80,108}[n-5],town.y());
            var back=TowerPortal.route(town.world(),0,town.y(),84);
            assertTrue(back.enabled(false));
            assertEquals(TowerPortal.HOME,back.destination(stone));
            for(int mask=0;mask<64;mask++){
                int required=(1<<(n-1))-1;
                assertEquals((mask&required)==required,route.enabled((mask&1)!=0,(mask&2)!=0,(mask&4)!=0,
                        (mask&8)!=0,(mask&16)!=0,(mask&32)!=0));
            }
        }
    }
    @Test void sunfangRequiresEveryPriorGateAndReservesAnExit(){
        assertEquals(TowerPortal.Route.DRAKGOR,TowerPortal.route("world_nexus",0,100,50));
        assertEquals(TowerPortal.Route.DRAKGOR_HOME,TowerPortal.route("floor_04_drakgor",0,66,84));
        assertEquals(TowerPortal.SUNFANG,TowerPortal.upperTown("floor_04_drakgor"));
        assertNull(TowerPortal.upperTown("floor_04_drakthar"));
        assertNull(TowerPortal.upperTown("world_nexus"));
        for(int mask=0;mask<8;mask++){
            boolean a=(mask&1)!=0,b=(mask&2)!=0,c=(mask&4)!=0;
            assertEquals(mask==7,TowerPortal.Route.DRAKGOR.enabled(a,b,c));
            assertTrue(TowerPortal.Route.DRAKGOR_HOME.enabled(a,b,c));
        }
        assertFalse(TowerPortal.Route.DRAKGOR.enabled(true,true));
    }
    @Test void activeTowerUsesOnlyCanonicalNamesUnlessExplicitlyConfigured(){
        for(var name:TowerPortal.FLOORS){
            assertTrue(PaperCombat.managedWorld(name,java.util.List.of(),true));
            assertFalse(PaperCombat.managedWorld(name,java.util.List.of("test"),true));
        }
        for(var old:java.util.List.of("floor_04_drakthar","floor_05_fenrir","floor_06_noctharis","floor_07_aurelion")){
            assertTrue(PaperCombat.managedWorld(old,java.util.List.of(),false));
            assertFalse(PaperCombat.managedWorld(old,java.util.List.of(),true));
            assertTrue(PaperCombat.managedWorld(old,java.util.List.of(old),true));
        }
    }
    @Test void worldsAreIndependentAndEnterOnlyThroughTheirOwnArch(){
        assertEquals(7,new HashSet<>(TowerPortal.FLOORS).size());
        assertEquals("floor_05_noctharis",TowerPortal.FLOORS.get(4));
        assertEquals("floor_06_draconis",TowerPortal.FLOORS.get(5));
        for(int n=1;n<=7;n++){
            String world=TowerPortal.FLOORS.get(n-1);
            var arch=TowerPortal.entrance(n);
            assertFalse(arch.inside(world,arch.x(),100,50));
            assertFalse(arch.inside(TowerPortal.HUB,0,100,44));
            assertTrue(arch.inside(TowerPortal.HUB,arch.x()+1,100,49));
            assertFalse(arch.inside(TowerPortal.HUB,arch.x(),101,50));
            assertFalse(arch.inside(TowerPortal.HUB,arch.x()-2,100,50));
            for(int m=1;m<=7;m++){
                assertEquals(n==m,arch.inside(TowerPortal.HUB,TowerPortal.entrance(m).x(),100,50));
                assertEquals(n!=m,TowerPortal.protectedCrossing(world,TowerPortal.FLOORS.get(m-1)));
            }
            assertTrue(TowerPortal.protectedCrossing(world,TowerPortal.HUB));
            assertTrue(TowerPortal.protectedCrossing("world_nether",world));
        }
        assertFalse(TowerPortal.protectedCrossing("other","other_nether"));
        assertThrows(IllegalArgumentException.class,()->TowerPortal.entrance(8));
    }
    @Test void finaleHasItsOwnSwitchAndNoFloorIndex(){
        var gate=TowerPortal.Route.ETERNAL;
        assertEquals(gate,TowerPortal.route("world_nexus",0,100,-50));
        assertEquals(-1,gate.destinationFloor());
        assertTrue(gate.enabled(true,true,true,true,true,true,true));
        assertFalse(gate.enabled(true,true,true,true,true,true));
        assertFalse(gate.enabled(true,true,true,true,false,true,true));
        assertFalse(gate.enabled(true,true,true,true,true,true,false));
        assertTrue(TowerPortal.Route.ETERNAL_HOME.enabled(false));
        assertTrue(TowerPortal.protectedCrossing(TowerPortal.HUB,TowerPortal.FINALE));
        assertTrue(TowerPortal.protectedCrossing(TowerPortal.FINALE,"world_nether"));
        assertFalse(TowerPortal.protectedCrossing(TowerPortal.FINALE,TowerPortal.FINALE));
        assertFalse(TowerPortal.FLOORS.contains(TowerPortal.FINALE));
        assertNull(TowerPortal.upperTown(TowerPortal.FINALE));
    }
    @Test void dawnwatchArrivalIsOutsideReturnTrigger(){
        var w=TowerPortal.FLOORS.getFirst();
        assertFalse(TowerPortal.RETURN.inside(w,95,66,175));
        assertTrue(TowerPortal.RETURN.inside(w,95,66,212));
        assertFalse(TowerPortal.RETURN.inside(TowerPortal.HUB,95,66,212));
    }
}
