package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.skills.SkillPorts.*;
import com.ashenrealms.rpg.stats.*;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static org.junit.jupiter.api.Assertions.*;

final class PlayerControlDeadlineTest extends PaperBridgeHarness {
    double mark(String name){return bridge.casts().executor().effects().strongest(defender.id(),"control-"+name);}
    @ParameterizedTest
    @CsvSource({"STUN,stay","STUN,quit","STUN,wave","ROOT,stay","ROOT,quit","ROOT,wave",
                "STAGGER,stay","STAGGER,quit","STAGGER,wave"})
    void compare(String type,String action) {
        targetPlayer(defender);
        if(type.equals("STAGGER")){
            cast(caster,"counter_stance");
            var attack=new CombatHits.Attack(DamageType.PHYSICAL,new DamageInput.Power(12,0,1),
                DamageInput.Critical.disabled(),0,15,1,false,false,null);
            pipeline.hit(caster.session(),defender.session(),CombatHits.Cause.DIRECT,
                new CombatHits.Policy(true,false,true,true,true),false,attack,0);
            assertTrue(events.stream().anyMatch(h->h.parried()));
        } else cast(caster,type.equals("STUN")?"shield_bash":"frost_nova");
        assertTrue(mark(type)>0);
        long at=now;
        long duration=switch(type){case "STUN"->1200000000L;case "ROOT"->1250000000L;default->1000000000L;};
        ticks(.1);
        if(action.equals("quit")){
            bridge.clearSession(caster);life.quit(caster.session());
            assertTrue(sessions.endSession(caster.id(),caster.session().sessionEpoch()));
        } else if(action.equals("wave")){
            aim();double mp=value(defender,MP);
            cast(defender,"purifying_wave");
            assertEquals(mp-22,value(defender,MP),1e-8);
            assertTrue(bridge.casts().executor().effects().strongest(defender.id(),"cleanse-immunity")>0);
        }
        var status=life.peekStatus(defender.session(),now);
        assertFalse(life.staggered(defender.session()));
        boolean marked=mark(type)>0;
        double sta=value(defender,STA);
        boolean dodged=life.dodge(defender.session(),false,10);
        assertEquals(sta-(dodged?25:0),value(defender,STA),1e-8);
        boolean cleared=action.equals("wave");
        assertEquals(!cleared,marked);
        assertEquals(cleared,dodged);
        long left=cleared?0:duration-100000000L;
        assertEquals(type.equals("ROOT")?left:0,status.rootRemainingNanos());
        assertEquals(type.equals("ROOT")?0:left,status.stunRemainingNanos());
        assertEquals(type.equals("STUN")&&!cleared,bridge.stunned(defender.id()));
        boolean atEnd=false;
        if(!dodged){
            now=at+duration-1;
            assertFalse(life.dodge(defender.session(),false,10));
            now++;
            atEnd=life.dodge(defender.session(),false,10);
            assertTrue(atEnd);
            assertEquals(0,mark(type));
        }
        System.out.printf("DW type=%s action=%s marked=%s stun=%d root=%d dodge=%s atEnd=%s%n",
            type,action,marked,status.stunRemainingNanos(),status.rootRemainingNanos(),dodged,atEnd);
    }
    long overhead;
    @Override public void effect(Cast c,java.util.UUID id,Effect effect,double amount,double seconds) {
        super.effect(c,id,effect,amount,seconds);
        if(effect==Effect.ROOT)now+=overhead;
    }
    void root(){
        targetPlayer(defender);
        cast(caster,"frost_nova");
        aim();
    }
    long rootLeft(){return life.peekStatus(defender.session(),now).rootRemainingNanos();}
    long hardLeft(){return life.peekStatus(defender.session(),now).stunRemainingNanos();}
    @Test void wrapAndPresentationDelayDoNotExtendRoot(){
        now=Long.MAX_VALUE-700000000L;
        overhead=7000000L;
        root();
        assertEquals(1243000000L,rootLeft());
        now+=rootLeft()-1;
        assertTrue(mark("ROOT")>0);
        now++;
        assertEquals(0,mark("ROOT"));
        assertEquals(0,rootLeft());
        assertTrue(life.dodge(defender.session(),false,0));
    }
    @Test void fifoLeavesLaterBashWithReducedDuration(){ mixed(false); }
    @Test void mixedWithPoiseRefilled(){ mixed(true); }
    void mixed(boolean refill){
        root();
        if(refill) resources.restore(defender.id(),POISE,20);
        double before=value(defender,POISE);
        targetPlayer(defender);
        cast(player(),"shield_bash");
        aim();
        assertEquals(600000000L,hardLeft());
        cast(defender,"purifying_wave");
        assertEquals(0,mark("ROOT"));
        assertEquals(0,rootLeft());
        assertTrue(mark("STUN")>0);
        assertTrue(hardLeft()>0);
        assertFalse(life.dodge(defender.session(),false,0));
        now+=hardLeft();
        var status=life.peekStatus(defender.session(),now);
        System.out.println("DX refill="+refill+" beforeBash="+before+" poise="+value(defender,POISE)+" status="+status);
        assertEquals(0,hardLeft());
        assertEquals(0,mark("STUN"));
        if(!refill){
            assertEquals(0,value(defender,POISE));
            assertEquals(400000000L,status.staggerRemainingNanos());
            assertFalse(life.dodge(defender.session(),false,0));
            now+=status.staggerRemainingNanos();
        } else assertFalse(life.staggered(defender.session()));
        assertTrue(life.dodge(defender.session(),false,0));
    }
    @Test void fifoKeepsSecondCasterRootWithoutHardControl(){
        root();
        targetPlayer(defender);
        cast(player(),"frost_nova");
        aim();
        cast(defender,"purifying_wave");
        assertTrue(mark("ROOT")>0);
        assertTrue(rootLeft()>0&&rootLeft()<=625000000L);
        assertEquals(0,hardLeft());
        assertFalse(life.dodge(defender.session(),false,0));
        now+=rootLeft();
        assertTrue(life.dodge(defender.session(),false,0));
    }
    @Test void independentRootSurvivesRemovalOfLongerSkillRoot(){
        root();
        var input=new CcInput(CcInput.Kind.ROOT,2000000000L,false,0,0);
        assertEquals(1000000000L,life.applyControl(defender.session(),input).effectiveDuration());
        cast(defender,"purifying_wave");
        assertEquals(0,mark("ROOT"));
        assertTrue(rootLeft()>0&&rootLeft()<=1000000000L);
        assertFalse(life.dodge(defender.session(),false,0));
        now+=rootLeft();
        assertTrue(life.dodge(defender.session(),false,0));
    }
    @Test void targetRetiresBeforeSource(){
        root();
        bridge.clearSession(defender);
        life.quit(defender.session());
        assertEquals(0,mark("ROOT"));
        assertNull(bridge.casts().executor().effects().remainingRoot(defender));
        assertEquals(0,rootLeft());
    }
}
