package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.listeners.PartyManager.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.GuardianSignup.Step.*;

class ValtheraGuardianSignupTest {
    @Test void aClosedEndlessPadCannotSilentlyEnrollInNormalMode(){
        assertEquals(GuardianSignup.Mode.CLOSED,GuardianSignup.mode(true,false));
        assertEquals(GuardianSignup.Mode.ENDLESS,GuardianSignup.mode(true,true));
        for(boolean active:List.of(true,false))
            assertEquals(GuardianSignup.Mode.NORMAL,GuardianSignup.mode(false,active));
    }
    final PartyManager manager=new PartyManager();
    final Seat a=seat(),b=seat(),c=seat();
    static Seat seat(){return new Seat(new SessionKey(UUID.randomUUID(),1),1);}
    void add(Seat s){
        assertEquals(Result.OK,manager.invite(a,s,0));
        assertEquals(Result.OK,manager.answer(s,a,1,true));
    }
    Roster group(){
        assertEquals(Result.OK,manager.create(a));
        add(b);add(c);
        return manager.roster(a);
    }
    @Test void oneReminderAndNoImplicitSignup(){
        var team=group();
        for(int tick=199;tick>0;tick--)
            assertEquals(tick==100?REMIND:WAIT,GuardianSignup.poll(manager,team,List.of(c,a),tick));
        assertEquals(INCOMPLETE,GuardianSignup.poll(manager,team,List.of(c,a),0));
        assertFalse(manager.complete(team,List.of(c,a)));
    }
    @Test void completeRosterStillWaitsForDeadline(){
        var team=group();
        for(int tick=199;tick>0;tick--)
            assertEquals(WAIT,GuardianSignup.poll(manager,team,List.of(b,c,a),tick));
        assertEquals(VERIFY,GuardianSignup.poll(manager,team,List.of(b,c,a),0));
    }
    @Test void rosterReplacementEvenWithSameNamesReleasesArena(){
        var team=group();
        manager.leave(c);
        assertEquals(CHANGED,GuardianSignup.poll(manager,team,List.of(a,b),195));
        add(c);
        assertEquals(CHANGED,GuardianSignup.poll(manager,team,List.of(a,b,c),194));
    }
    @Test void noReminderForForeignOrStaleSeats(){
        var team=group();
        for(var other:List.of(a,seat(),new Seat(b.session(),2),new Seat(new SessionKey(b.id(),2),1)))
            assertEquals(CHANGED,GuardianSignup.poll(manager,team,List.of(a,other),100));
    }
    @Test void publicWaitAndJoiningPartyDuringQueue(){
        assertEquals(WAIT,GuardianSignup.poll(manager,null,List.of(a,b),100));
        assertEquals(VERIFY,GuardianSignup.poll(manager,null,List.of(a,b),0));
        manager.create(b);
        assertEquals(CHANGED,GuardianSignup.poll(manager,null,List.of(a,b),193));
    }
    @Test void privateStatusIsAnonymousAndRejectsReconnections(){
        var team=group();
        var signed=List.of(a,c);
        var mine=GuardianSignup.notice(manager,a,team,signed,81,false,false,false);
        assertTrue(mine.getFirst().contains("2/3 · Còn 5 giây"));
        assertTrue(mine.getLast().contains("Đã đăng ký"));
        var pending=GuardianSignup.notice(manager,b,team,signed,1,true,false,false);
        assertTrue(pending.getFirst().contains("Còn 1 giây"));
        assertTrue(pending.getLast().contains("hắc diện thạch khóc"));
        for(var foreign:List.of(seat(),new Seat(new SessionKey(a.id(),2),1),new Seat(a.session(),2))){
            assertEquals(List.of("Sân đang dành cho đội khác"),GuardianSignup.notice(manager,foreign,team,signed,100,true,false,false));
        }
    }
    @Test void registrationRequiresTopSurfaceAtFeet(){
        var slab=new org.bukkit.util.BoundingBox(0,0,.25,1,.5,1);
        assertTrue(GuardianSignup.standingOn(slab,.5,.5,.75));
        assertFalse(GuardianSignup.standingOn(slab,.5,1,.75));
        assertFalse(GuardianSignup.standingOn(slab,.5,.3,.75));
        assertFalse(GuardianSignup.standingOn(slab,.5,.5,.2));
        assertFalse(GuardianSignup.standingOn(slab,1,.5,.75));
        assertFalse(GuardianSignup.standingOn(slab,.5,Double.NaN,.75));
    }
    @Test void fullHotbarAlternativeIsVisibleOnlyWhileEligibleToSign(){
        var team=group();
        var signed=List.of(a,b);
        for(var viewer:List.of(a,b,c,seat())){
            var notice=GuardianSignup.notice(manager,viewer,team,signed,80,false,false,false);
            assertEquals(viewer.equals(c),notice.stream().anyMatch(line->line.contains("/ashen hunt join")));
        }
        assertTrue(GuardianSignup.notice(manager,c,team,List.of(),0,false,false,false).stream()
                .anyMatch(line->line.contains("/ashen hunt join")));
        assertFalse(GuardianSignup.notice(manager,c,team,signed,0,false,true,false).toString().contains("/ashen hunt join"));
    }
    @Test void noSignupPromptWhenBusyOrFull(){
        var signed=List.of(a,b,c,seat(),seat());
        var outsider=seat();
        assertEquals("Nhóm đã đủ người",GuardianSignup.notice(manager,outsider,null,signed,150,false,false,false).getLast());
        var fighting=GuardianSignup.notice(manager,a,null,signed,200,false,true,true);
        assertEquals(1,fighting.size());
        assertTrue(fighting.getFirst().contains("giao chiến"));
        assertTrue(GuardianSignup.notice(manager,b,null,signed,100,false,true,false).getFirst().contains("Đã chốt"));
        var empty=GuardianSignup.notice(manager,b,null,List.of(),0,false,false,false);
        assertTrue(empty.get(1).contains("8 hoặc 9"));
        assertTrue(empty.get(1).contains("nhấp phải"));
        assertTrue(empty.get(2).contains("/ashen hunt join"));
        assertTrue(empty.getLast().contains("khối nền thường"));
    }
}
