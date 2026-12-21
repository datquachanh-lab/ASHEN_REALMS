package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import static com.ashenrealms.rpg.listeners.PartyManager.*;
import java.util.*;

/** One ledger in RAM per roaming host. No rights survive a roster or life change. */
final class HuntParticipation {
    static final int WINDOW=200;
    record Actor(Roster team, Life life, Seat seat) {
        Actor {
            if(!seat.session().equals(life.session()) || !team.members().contains(seat))
                throw new IllegalArgumentException("Stale party seat");
        }
        boolean together(Actor other){
            return other!=null && team==other.team && life.world().equals(other.life.world())
                    && !seat.id().equals(other.seat.id());
        }
    }
    private record Credit(Actor actor,int tick) {
        boolean matches(Actor current,int now){
            return actor.equals(current) && actor.team==current.team && Integer.compareUnsigned(now-tick,WINDOW)<0;
        }
    }
    private final Map<UUID,Credit> direct=new HashMap<>();
    private record Assist(Actor ally,Credit helper){}
    private final Map<UUID,Map<UUID,Assist>> assistance=new HashMap<>();
    void strike(Actor actor,double hp,int tick){
        if(actor!=null && hp>0 && Double.isFinite(hp))direct.put(actor.seat.id(),new Credit(actor,tick));
    }
    private boolean hit(Actor actor,int now){
        var credit=direct.get(actor.seat.id());
        return credit!=null && credit.matches(actor,now);
    }
    void aid(Actor helper,Actor ally,double gain,int tick){
        if(helper==null || !helper.together(ally) || !(gain>0) || !Double.isFinite(gain) || !hit(ally,tick))return;
        assistance.computeIfAbsent(helper.seat.id(),k->new HashMap<>()).put(ally.seat.id(),new Assist(ally,new Credit(helper,tick)));
    }
    boolean earned(Actor killer,Actor candidate,Collection<Actor> nearby,int tick){
        if(killer==null || !killer.together(candidate))return false;
        if(hit(candidate,tick))return true;
        var links=assistance.get(candidate.seat.id());
        if(links==null)return false;
        for(var ally:nearby){
            if(!candidate.together(ally) || !hit(ally,tick))continue;
            var proof=links.get(ally.seat.id());
            if(proof!=null && proof.ally.equals(ally) && proof.helper.matches(candidate,tick))return true;
        }
        return false;
    }
}
