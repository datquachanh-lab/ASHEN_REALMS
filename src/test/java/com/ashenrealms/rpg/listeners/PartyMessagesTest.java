package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.listeners.PartyManager.Seat;
import com.ashenrealms.rpg.listeners.PartyMessages.Rally;
import com.ashenrealms.rpg.world.TowerPortal;
import org.junit.jupiter.api.Test;
import java.util.*;
import static com.ashenrealms.rpg.listeners.PartyManager.Result.OK;
import static org.junit.jupiter.api.Assertions.*;

class PartyMessagesTest {
    private final Seat a=ValtheraPartyTest.seat(),b=ValtheraPartyTest.seat(),c=ValtheraPartyTest.seat();
    private final PartyManager teams=new PartyManager();
    private void join(Seat s){
        assertEquals(OK,teams.invite(a,s,1));
        assertEquals(OK,teams.answer(s,a,2,true));
    }
    @Test void currentRosterOnly(){
        teams.create(a);join(b);join(c);
        var first=teams.roster(a);
        assertEquals(List.of(b,c),PartyMessages.audience(teams,a,first,x->x,x->true));
        assertEquals(List.of(c),PartyMessages.audience(teams,a,first,x->x,x->!x.equals(b)));
        assertTrue(PartyMessages.audience(teams,a,first,x->x.equals(c)?null:x,x->!x.equals(b)).isEmpty());
        assertTrue(PartyMessages.audience(teams,new Seat(a.session(),2),first,x->x,x->true).isEmpty());
        teams.leave(b);join(b);
        assertTrue(PartyMessages.audience(teams,a,first,x->x,x->true).isEmpty());
        teams.quit(a.session());
        assertEquals(List.of(b),PartyMessages.audience(teams,c,teams.roster(c),x->x,x->true));
        assertTrue(PartyMessages.audience(teams,a,teams.roster(c),x->x,x->true).isEmpty());
    }
    @Test void cooldownWrapAndNewSession(){
        var msg=new PartyMessages();
        int now=Integer.MAX_VALUE-9;
        assertTrue(msg.allow(a,now));
        assertFalse(msg.allow(a,now+19));
        assertTrue(msg.allow(b,now+19));
        assertTrue(msg.allow(a,now+20));
        var next=new Seat(new SessionKey(a.id(),2),1);
        assertTrue(msg.allow(next,now+20));
        msg.quit(a.session());
        assertFalse(msg.allow(next,now+21));
        msg.clear();
        assertTrue(msg.allow(next,now+21));
    }
    @Test void plainTextOnly(){
        assertTrue(PartyMessages.valid("Tập hợp ở cổng phía Bắc!"));
        assertTrue(PartyMessages.valid("a".repeat(160)));
        for(String bad:List.of(" ","a".repeat(161),"a\nB","a\tB","a§4B","a\u202eB","a\u2028B","a\u2029B"))
            assertFalse(PartyMessages.valid(bad));
    }
    @Test void sameWorldDirections(){
        var names=List.of("Đông","Đông Nam","Nam","Tây Nam","Tây","Tây Bắc","Bắc","Đông Bắc");
        int[][] offsets={{1,0},{1,1},{0,1},{-1,1},{-1,0},{-1,-1},{0,-1},{1,-1}};
        for(var world:TowerPortal.FLOORS){
            var point=new Rally(world,-11,60,-42);
            for(int i=0;i<8;i++){
                var result=point.describe(world,-11-offsets[i][0]*10,65,-42-offsets[i][1]*10);
                assertTrue(result.endsWith(names.get(i)+" ~"+(i%2==0?10:14)+" khối · Xuống 5 khối"));
            }
            assertTrue(point.describe(world,-11,59,-42).endsWith("Cùng cột · Lên 1 khối"));
            assertTrue(point.describe(world,-11,60,-42).endsWith("Ngay đây"));
        }
    }
    @Test void crossWorldOmitsCoordinates(){
        var point=new Rally(TowerPortal.FLOORS.get(6),123,99,-999);
        for(String world:List.of(TowerPortal.HUB,TowerPortal.FINALE,TowerPortal.FLOORS.getFirst()))
            assertEquals("Tập hợp · Tầng 7 · Aetherion · Khác thế giới",point.describe(world,5,70,4));
        assertNull(point.describe("other",0,0,0));
        assertNull(new Rally("other",1,2,3).describe(TowerPortal.HUB,0,0,0));
    }
}
