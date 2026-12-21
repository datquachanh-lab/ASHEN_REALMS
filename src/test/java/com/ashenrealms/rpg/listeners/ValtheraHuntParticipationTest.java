package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.listeners.HuntParticipation.Actor;
import static com.ashenrealms.rpg.listeners.PartyManager.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraHuntParticipationTest {
    final UUID world=new UUID(0,1);
    Seat seat(int n){return new Seat(new SessionKey(new UUID(1,n),1),1);}
    final Roster team=new Roster(1,List.of(seat(1),seat(2),seat(3),seat(4)));
    Actor member(int id){return new Actor(team,new Life(seat(id).session(),1,world),seat(id));}
    final Actor killer=member(1), attacker=member(2), healer=member(3), idle=member(4);
    final List<Actor> present=List.of(killer,attacker,healer,idle);
    final HuntParticipation fight=new HuntParticipation();
    @Test void noPassiveShareOrOtherHost(){
        fight.strike(attacker,5,10);
        assertTrue(fight.earned(killer,attacker,present,11));
        assertFalse(fight.earned(killer,idle,present,11));
        assertFalse(fight.earned(killer,killer,present,11));
        assertFalse(new HuntParticipation().earned(killer,attacker,present,11));
    }
    @Test void aidRequiresRealDamageOnSameHostAndPresentBeneficiary(){
        fight.aid(healer,attacker,10,10);
        fight.strike(attacker,10,11);
        assertFalse(fight.earned(killer,healer,present,12));
        fight.aid(healer,attacker,2,13);
        assertTrue(fight.earned(killer,healer,present,14));
        assertFalse(fight.earned(killer,healer,List.of(healer,killer),14));
        fight.aid(idle,healer,3,15);
        assertFalse(fight.earned(killer,idle,present,16));
        fight.aid(idle,killer,20,16);
        assertFalse(fight.earned(killer,idle,present,17));
    }
    @Test void invalidNumbers(){
        fight.strike(killer,10,0);
        for(double n:new double[]{0,-5,Double.NaN,Double.POSITIVE_INFINITY}){
            fight.strike(attacker,n,0);
            fight.aid(healer,killer,n,0);
            assertFalse(fight.earned(killer,attacker,present,1));
            assertFalse(fight.earned(killer,healer,present,1));
        }
    }
    @Test void expiryAt200AcrossTickWrap(){
        int t=Integer.MAX_VALUE-50;
        fight.strike(killer,2,t);
        fight.strike(attacker,2,t);
        fight.aid(healer,killer,5,t+100);
        for(var other:List.of(attacker,healer)){
            assertTrue(fight.earned(killer,other,present,t+199));
            assertFalse(fight.earned(killer,other,present,t+200));
            assertFalse(fight.earned(killer,other,present,t-1));
        }
        fight.strike(killer,1,t+250);
        assertFalse(fight.earned(killer,healer,present,t+300));
    }
    @Test void deathAndWorldChange(){
        fight.strike(attacker,2,0);
        fight.aid(healer,attacker,5,1);
        var reborn=new Actor(team,new Life(seat(2).session(),2,world),seat(2));
        assertFalse(fight.earned(killer,reborn,present,2));
        fight.strike(reborn,2,3);
        assertFalse(fight.earned(killer,healer,List.of(killer,reborn,healer),4));
        var away=new Actor(team,new Life(seat(2).session(),2,new UUID(0,2)),seat(2));
        fight.strike(away,2,5);
        assertFalse(fight.earned(killer,away,present,6));
    }
    @Test void changedRosterSessionOrGeneration(){
        fight.strike(attacker,2,0);
        var other=new Roster(team.serial(),team.members());
        var lead=new Actor(other,killer.life(),killer.seat());
        var peer=new Actor(other,attacker.life(),attacker.seat());
        assertFalse(fight.earned(lead,peer,List.of(lead,peer),1));
        assertFalse(fight.earned(lead,attacker,present,1));
        assertThrows(IllegalArgumentException.class,()->new Actor(team,attacker.life(),new Seat(seat(2).session(),2)));
        assertThrows(IllegalArgumentException.class,()->new Actor(team,new Life(new SessionKey(seat(2).id(),2),1,world),seat(2)));
    }
}
