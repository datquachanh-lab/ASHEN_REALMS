package com.ashenrealms.rpg.gui;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.gui.NexusWalk.*;
import static com.ashenrealms.rpg.gui.TowerDirectory.Gate;
class NexusWalkTest {
    @Test void missedLastSampleDoesNotSendPlayersBackToPlaza(){
        for(var g:Gate.values()){
            var a=g.route.origin;
            int direction=Integer.signum(a.z());
            int front=a.z()-2*direction;
            assertNull(threshold(g.route,a.x(),a.y(),front-direction));
            assertEquals(-1,next(g,a.x(),front));
            for(int dx=-1;dx<=1;dx++){
                assertTrue(threshold(g.route,a.x()+dx,a.y(),front).contains(direction>0?"Nam":"Bắc"));
                assertEquals("",threshold(g.route,a.x()+dx,a.y(),front+direction));
            }
            assertNull(threshold(g.route,a.x(),a.y()+1,front));
            assertNull(threshold(g.route,a.x()+3,a.y(),front));
            assertTrue(threshold(g.route,a.x()+2,a.y(),front).contains("X "+a.x()));
        }
    }
    @Test void finaleExitAlsoStopsAtTheThreshold(){
        var route=com.ashenrealms.rpg.world.TowerPortal.Route.ETERNAL_HOME;
        assertTrue(threshold(route,0,100,22).contains("Nam"));
        assertEquals("",threshold(route,0,100,23));
    }
    @Test void dawnwatchStallLeavesRoomForBothShoulders(){
        var route=com.ashenrealms.rpg.world.TowerPortal.Route.DAWNWATCH;
        int here=key(-36,27), to=next(route,-36,27);
        assertEquals(key(-36,33),to);
        var bend=align(route,here,to,-35.820,27.700);
        assertNotNull(bend);
        assertEquals(27.700,bend.z());
        assertEquals(-35.5,bend.x());
        assertTrue(bend.x()-.3 > -36);
        assertNull(align(route,here,to,-35.5,27.7));
        assertNull(align(route,here,to,-35.18,27.7));
        assertNull(align(route,key(-36,17),next(route,-36,17),-35.82,17.925));
    }
    @Test void bendsAlwaysStayInCurrentCellAndAlignWithNextLeg(){
        var directions=new java.util.HashSet<String>();
        for(var g:Gate.values())for(int bx=-60;bx<=60;bx++)for(int bz=-60;bz<=60;bz++){
            int here=key(bx,bz),to=next(g,bx,bz);
            if(to<0 || to==here)continue;
            for(double edge:new double[]{.1,.9}){
                var bend=align(g.route,here,to,bx+edge,bz+edge);
                if(bend==null)continue;
                assertEquals(bx,(int)Math.floor(bend.x()));
                assertEquals(bz,(int)Math.floor(bend.z()));
                if(x(to)==bx){
                    assertEquals(bx+.5,bend.x());assertEquals(bz+edge,bend.z());
                    directions.add(z(to)>bz?"S":"N");
                }else{
                    assertEquals(bz+.5,bend.z());assertEquals(bx+edge,bend.x());
                    directions.add(x(to)>bx?"E":"W");
                }
            }
        }
        assertEquals(java.util.Set.of("E","W","N","S"),directions);
    }
    @Test void allGatesReachableFromTheSouthLanding(){
        for(var gate:Gate.values())verify(gate,0,12);
    }
    @Test void closingAGateAfterOpeningTheMenuSuppressesCoordinates(){
        var messages=new java.util.ArrayList<String>();
        var audience=new net.kyori.adventure.audience.Audience(){
            @Override public void sendMessage(net.kyori.adventure.text.Component c){
                messages.add(net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer.plainText().serialize(c));
            }
        };
        for(var gate:Gate.values()){
            assertTrue(TowerDirectory.point(audience,gate,r->r==gate.route));
            assertTrue(messages.getLast().contains(gate.coordinate()));
            assertFalse(TowerDirectory.point(audience,gate,r->false));
            assertEquals("Cổng chưa hoạt động.",messages.getLast());
        }
        assertEquals(16,messages.size());
    }
    @Test void hubSpawnReturnAndAllEightApproaches(){
        int n=0;
        for(var gate:Gate.values()){
            verify(gate,0,0);verify(gate,0,44);n+=2;
            for(var from:Gate.values()){
                var a=from.route.origin;
                verify(gate,a.x(),a.z()-3*Integer.signum(a.z()));n++;
                assertEquals(-1,next(gate,a.x(),a.z()));
            }
            assertEquals(-1,next(gate,Integer.MAX_VALUE,0));
            assertEquals(-1,next(gate,-61,-1));
        }
        assertEquals(80,n);
    }
    void verify(Gate gate,int x,int z){
        for(int t=0;t<500;t++){
            int dest=next(gate,x,z);
            if(dest<0)fail(gate+" unreachable at "+x+","+z);
            if(dest==key(x,z)){
                var a=gate.route.origin;
                assertEquals(a.x(),x);
                assertEquals(a.z()-3*Integer.signum(a.z()),z);
                return;
            }
            assertTrue(x(dest)==x || z(dest)==z);
            assertTrue(Math.abs(x(dest)-x)+Math.abs(z(dest)-z)<=6);
            x+=Integer.signum(x(dest)-x);
            z+=Integer.signum(z(dest)-z);
            for(var other:Gate.values()){
                var a=other.route.origin;
                assertTrue(Math.max(Math.abs(x-a.x()),Math.abs(z-a.z()))>2);
            }
        }
        fail("loop");
    }
    @Test void onlyAvailableGatesInMenuSnapshot(){
        var holder=new AshenGuiHolder(AshenGuiHolder.GuiType.TOWER);
        holder.available(Gate.DRACONIS);
        for(var g:Gate.values())assertEquals(g==Gate.DRACONIS,holder.offers(g));
    }
}
