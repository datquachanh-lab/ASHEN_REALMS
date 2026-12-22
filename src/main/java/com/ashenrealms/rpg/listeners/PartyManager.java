package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;

/** Main thread. Each roster change produces a distinct ticket, even when the old members reunite. */
final class PartyManager {
    static final int LIMIT=5, TTL=600;
    record Seat(SessionKey session,long generation) {
        Seat {
            if(session.sessionEpoch()<=0 || generation<=0)throw new IllegalArgumentException("unverified character");
        }
        UUID id(){return session.uuid();}
    }
    record Roster(long serial,List<Seat> members) {
        Roster { members=List.copyOf(members); }
        Seat leader(){return members.getFirst();}
    }
    enum Result { OK, BUSY, FULL, NOT_LEADER, INVALID, EXPIRED }
    private record Invite(Seat leader,Seat target,int tick,UUID token) {}
    UUID tokenFor(Seat target){
        var i=offers.get(target.id());
        return i!=null && i.target.equals(target)?i.token:null;
    }
    private final Map<UUID,Roster> groups=new HashMap<>();
    private final Map<UUID,Invite> offers=new HashMap<>();
    static final int RETURN_TICKS=2400;
    private record Return(Seat previous,Roster remaining,int tick,Seat admitted) {}
    private final Map<UUID,Return> returns=new HashMap<>();
    private long serial;
    Collection<Roster> teams(){return new HashSet<>(groups.values());}
    void admit(Seat s){
        returns.computeIfPresent(s.id(),(id,r)->{
            if(r.admitted!=null)return r.admitted.equals(s)?r:null;
            if(s.generation()!=r.previous.generation()
                    || s.session().sessionEpoch()<=r.previous.session().sessionEpoch())return null;
            return new Return(r.previous,r.remaining,r.tick,s);
        });
        var old=groups.get(s.id());
        if(old!=null)old.members.stream().filter(m->m.id().equals(s.id()) && !m.equals(s)).findFirst().ifPresent(this::leave);
        var invite=offers.get(s.id());
        if(invite!=null && !invite.target.equals(s))offers.remove(s.id());
    }
    Roster roster(Seat seat){
        var r=groups.get(seat.id());
        return r!=null && r.members.contains(seat)?r:null;
    }
    UUID supportLink(Seat caster,Life from,Seat ally,Life to){
        if(caster==null || ally==null || from==null || to==null || caster.id().equals(ally.id())
                || !caster.session().equals(from.session()) || !ally.session().equals(to.session())
                || !from.world().equals(to.world()))return null;
        var team=roster(caster);
        if(team==null || team!=roster(ally))return null;
        return UUID.nameUUIDFromBytes(("party/"+team.serial()+"/"+from+"/"+to)
                .getBytes(java.nio.charset.StandardCharsets.UTF_8));
    }
    private void publish(List<Seat> members){
        var r=new Roster(++serial,members);
        for(var seat:members){
            returns.remove(seat.id());
            groups.put(seat.id(),r);
        }
    }
    Result create(Seat s){
        if(groups.containsKey(s.id()))return Result.BUSY;
        offers.remove(s.id());
        publish(List.of(s));
        return Result.OK;
    }
    void prune(int now){
        offers.values().removeIf(i->Integer.compareUnsigned(now-i.tick,TTL)>=0);
        returns.values().removeIf(r->Integer.compareUnsigned(now-r.tick,RETURN_TICKS)>=0
                || roster(r.remaining.leader())!=r.remaining);
    }
    Result invite(Seat s,Seat target,int now){
        prune(now);
        var group=roster(s);
        if(group==null || !s.equals(group.leader()))return Result.NOT_LEADER;
        if(groups.containsKey(target.id()) || offers.containsKey(target.id()))return Result.BUSY;
        if(group.members.size()>=LIMIT)return Result.FULL;
        offers.put(target.id(),new Invite(s,target,now,UUID.randomUUID()));
        return Result.OK;
    }
    Result answer(Seat s,Seat leader,int now,boolean accept){
        return answer(s,leader,now,accept,null);
    }
    Result answer(Seat s,Seat leader,int now,boolean accept,String token){
        prune(now);
        var i=offers.get(s.id());
        if(i==null || !i.target.equals(s) || !i.leader.equals(leader))return Result.EXPIRED;
        if(token!=null && !i.token.toString().equals(token))return Result.EXPIRED;
        offers.remove(s.id());
        if(!accept)return Result.OK;
        var group=roster(leader);
        if(group==null || !group.leader().equals(leader))return Result.EXPIRED;
        if(groups.containsKey(s.id()))return Result.BUSY;
        if(group.members.size()>=LIMIT)return Result.FULL;
        var members=new ArrayList<>(group.members);
        members.add(s);
        publish(members);
        return Result.OK;
    }
    enum Leadership { PROMOTE, KICK }
    Result manage(Roster expected,Seat actor,Seat target,Leadership action,
                  java.util.function.Predicate<Seat> available){
        if(expected==null || roster(actor)!=expected || !actor.equals(expected.leader()))
            return Result.NOT_LEADER;
        if(action==null || target==null || target.equals(actor) || roster(target)!=expected)
            return Result.INVALID;
        for(var member:expected.members())if(!available.test(member))return Result.BUSY;
        // Revalidate after consulting session and combat state, before any mutation.
        if(roster(actor)!=expected || roster(target)!=expected)return Result.EXPIRED;
        var next=new ArrayList<>(expected.members());
        next.remove(target);
        if(action==Leadership.PROMOTE)next.addFirst(target);
        else groups.remove(target.id());
        offers.values().removeIf(i->i.leader.equals(actor));
        publish(next);
        return Result.OK;
    }
    Result leave(Seat s){
        var group=roster(s);
        if(group==null)return Result.INVALID;
        groups.remove(s.id());
        offers.values().removeIf(i->i.leader.equals(s));
        var members=new ArrayList<>(group.members);
        members.remove(s);
        if(!members.isEmpty())publish(members);
        return Result.OK;
    }
    void quit(SessionKey session){
        var group=groups.get(session.uuid());
        if(group!=null)group.members.stream().filter(s->session.equals(s.session)).findFirst().ifPresent(this::leave);
        offers.values().removeIf(i->i.target.session.equals(session) || i.leader.session.equals(session));
    }
    void disconnect(SessionKey session,int now){
        var prior=groups.get(session.uuid());
        var ticket=returns.get(session.uuid());
        if(ticket!=null && ticket.admitted!=null && ticket.admitted.session().equals(session))
            returns.remove(session.uuid());
        quit(session);
        if(prior==null || prior.members.size()<2)return;
        for(var old:prior.members)if(old.session().equals(session)){
            var next=prior.leader().equals(old)?prior.members.get(1):prior.leader();
            var remaining=roster(next);
            if(remaining!=null)returns.put(old.id(),new Return(old,remaining,now,null));
        }
    }
    Roster returnTarget(Seat s,int now){
        prune(now);
        var r=returns.get(s.id());
        return r!=null && s.equals(r.admitted) && !groups.containsKey(s.id())?r.remaining:null;
    }
    boolean rejoin(Seat s,Roster expected,int now){
        if(expected==null || returnTarget(s,now)!=expected || expected.members.size()>=LIMIT)return false;
        var members=new ArrayList<>(expected.members);
        members.add(s);
        offers.remove(s.id());
        publish(members);
        return true;
    }
    void clear(){groups.clear();offers.clear();returns.clear();}
    boolean compatible(Roster reserved,Seat s){
        return reserved==null?!groups.containsKey(s.id()):reserved==roster(s);
    }
    boolean complete(Roster reserved,Collection<Seat> seats){
        return !seats.isEmpty() && seats.size()<=LIMIT && seats.stream().map(Seat::id).distinct().count()==seats.size()
                && (reserved==null || reserved.members.size()==seats.size())
                && seats.stream().allMatch(s->compatible(reserved,s));
    }
}
