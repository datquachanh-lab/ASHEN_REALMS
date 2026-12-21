package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import org.junit.jupiter.api.Test;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

class PassageHintTest {
    final Life life=new Life(new SessionKey(UUID.randomUUID(),1),1,UUID.randomUUID());
    final TrainingGate gate=new TrainingGate();

    private CombatLife.Status status(boolean alive,boolean pending,long tag,long root,long stun){
        return new CombatLife.Status(alive,pending,0,0,stun,root,0,0,0,tag,0,0,0,0);
    }

    @Test void combatRoundsUpOnlyWhileLocked(){
        assertNull(PassageHint.combat(status(true,false,0,0,0)));
        assertTrue(PassageHint.combat(status(true,false,1,0,0)).contains("1 giây"));
        assertTrue(PassageHint.combat(status(true,false,2_000_000_000L,0,0)).contains("2 giây"));
        assertTrue(PassageHint.combat(status(true,false,2_000_000_001L,0,0)).contains("3 giây"));
        assertEquals(PassageHint.SESSION,PassageHint.combat(status(true,false,-1,0,0)));
    }

    @Test void deathAndControlRemainClosed(){
        assertEquals(PassageHint.DEAD,PassageHint.combat(status(false,false,0,0,0)));
        assertEquals(PassageHint.DEAD,PassageHint.combat(status(true,true,50,0,0)));
        assertEquals(PassageHint.CONTROL,PassageHint.combat(status(true,false,0,1,0)));
        assertEquals(PassageHint.CONTROL,PassageHint.combat(status(true,false,0,0,1)));
    }

    @Test void noClassPromptForStaleOrTrainedClass(){
        var data=CharacterData.createNew(life.id(),"Traveler",Race.HUMAN,1,123).withIdentity(1,CharacterGender.MALE);
        assertTrue(PassageHint.profile(data,1).contains("/ashen profile"));
        data.setTutorialCompleted(true);
        assertTrue(PassageHint.profile(data,1).contains("/ashen class"));
        assertEquals(PassageHint.SESSION,PassageHint.profile(data,2));
        data.setPlayerClass(PlayerClass.VANGUARD);
        assertTrue(CharacterManager.dawnwatchEligible(data,1));
        assertFalse(PassageHint.profile(data,1).contains("/ashen class"));
    }

    @Test void expiredAccessAndLoadAreConsumedOnceForEveryRoute(){
        for(var route:TowerPortal.Route.values())for(boolean load:new boolean[]{false,true}){
            var ticket=gate.begin(life,1,10,route.origin);
            assertTrue(gate.owns(ticket));
            if(load)assertTrue(gate.beginLoad(ticket,11,true));
            assertNull(gate.expire(life,5_000_000_009L));
            assertSame(ticket,gate.expire(life,5_000_000_010L));
            assertNull(gate.expire(life,5_000_000_011L));
            assertFalse(gate.waiting());
            assertFalse(gate.finishLoad(ticket,5_000_000_012L));
            assertFalse(gate.finish(ticket,5_000_000_012L));
        }
    }

    @Test void leavingAndReturningSameTickDoesNotReassignCallback(){
        var origin=TowerPortal.entrance(2);
        var old=gate.begin(life,1,10,origin);
        gate.moved(life,origin.world(),origin.x()+2,origin.y(),origin.z());
        var current=gate.begin(life,1,10,origin);
        assertEquals(old,current);
        assertFalse(gate.owns(old));
        assertFalse(gate.beginLoad(old,12,true));
        assertTrue(gate.owns(current));
        assertTrue(gate.beginLoad(current,12,true));
        assertTrue(gate.finishLoad(current,14));
        assertNull(gate.expire(life,6_000_000_000L));
    }

    @Test void trainingCommandAndNewSessionAreIndependent(){
        var current=new Life(new SessionKey(life.id(),2),2,life.world());
        var command=gate.begin(life,1,0);
        var after=gate.begin(current,1,3);
        assertSame(command,gate.expire(life,5_000_000_000L));
        assertTrue(gate.waiting());
        assertTrue(gate.finish(after,5_000_000_001L));
    }
}
