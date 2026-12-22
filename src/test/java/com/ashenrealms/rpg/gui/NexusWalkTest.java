package com.ashenrealms.rpg.gui;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.gui.NexusWalk.*;
import static com.ashenrealms.rpg.gui.TowerDirectory.Gate;
class NexusWalkTest {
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
