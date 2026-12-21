package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import java.util.*;
import org.junit.jupiter.api.Test;
import com.ashenrealms.rpg.listeners.GuardianBoundary.Event;
import static com.ashenrealms.rpg.listeners.GuardianBoundary.Phase.*;
import static org.junit.jupiter.api.Assertions.*;

class GuardianBoundaryTest {
    final UUID id=UUID.randomUUID(),world=UUID.randomUUID();
    final Member seat=new Member(new Life(new SessionKey(id,1),1,world),1,30);
    final GuardianBoundary notices=new GuardianBoundary();
    @Test void privateEdgesAndReentryAfterLevelUp(){
        var up=new Member(seat.life(),1,31);
        var other=new Member(new Life(new SessionKey(UUID.randomUUID(),1),1,world),1,30);
        assertNull(notices.observe(seat,seat,true,ACTIVE,0));
        assertEquals(Event.EXIT,notices.observe(seat,seat,false,ACTIVE,1));
        for(int t=2;t<100;t++)assertNull(notices.observe(seat,seat,t%3==0,ACTIVE,t));
        assertNull(notices.observe(other,other,true,ACTIVE,100));
        assertNull(notices.observe(seat,up,true,ACTIVE,101));
        notices.interrupt(seat);
        for(int t=110;t<130;t++)assertNull(notices.observe(seat,up,true,ACTIVE,t));
        assertEquals(Event.BACK,notices.observe(seat,up,true,ACTIVE,130));
        assertFalse(notices.watching());
        assertEquals(Event.EXIT,notices.observe(seat,up,false,ACTIVE,131));
        notices.clear();
        assertFalse(notices.watching());
        assertNull(notices.observe(seat,up,true,ACTIVE,160));
    }
    @Test void noNoticesForChangedIdentity(){
        for(var current:List.of(new Member(seat.life(),2,30),
                new Member(new Life(new SessionKey(id,2),1,world),1,30),
                new Member(new Life(new SessionKey(id,1),2,world),1,30),
                new Member(new Life(new SessionKey(id,1),1,UUID.randomUUID()),1,30))){
            for(var phase:GuardianBoundary.Phase.values())assertNull(notices.observe(seat,current,false,phase,1));
        }
        assertFalse(notices.watching());
    }
    @Test void distinguishesTerminationFromVictory(){
        assertEquals(Event.EMPTY,notices.observe(seat,seat,false,EMPTY,1));
        assertEquals(Event.MISSED,notices.observe(seat,seat,false,FINISH,2));
        assertNull(notices.observe(seat,seat,true,FINISH,2));
        assertNull(notices.observe(seat,null,false,EMPTY,3));
    }
}
