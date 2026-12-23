package com.ashenrealms.rpg.listeners;

import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

/** Main-thread only. Bukkit Player equality may span reconnects. */
final class LoginGate<P> {
    enum Action { WAIT, OPEN, KEEP, REVOKE }
    private enum State { JOINED, SIGNALED, OPEN, CLOSED }
    // Only this read-only handle crosses threads. It never references a Player.
    private static final class Visit implements java.util.function.BooleanSupplier {
        private volatile State state=State.JOINED;
        public boolean getAsBoolean(){return state==State.OPEN;}
    }
    private final Map<P,Visit> sessions=new IdentityHashMap<>();
    void join(P player){sessions.computeIfAbsent(player,ignored->new Visit());}
    void signal(P player){
        Visit visit=sessions.get(player);
        if(visit!=null && visit.state==State.JOINED)visit.state=State.SIGNALED;
    }
    java.util.function.BooleanSupplier access(P player){
        Visit visit=sessions.get(player);
        return visit!=null && visit.getAsBoolean()?visit:()->false;
    }
    boolean open(P player){return access(player).getAsBoolean();}
    // An in-flight callback may observe revocation before the next periodic check.
    boolean permit(P player, java.util.function.BooleanSupplier proof, Runnable onLoss){
        if(!open(player))return false;
        if(proof.getAsBoolean())return open(player);
        if(retire(player))onLoss.run();
        return false;
    }
    boolean retire(P player){
        Visit visit=sessions.remove(player);
        if(visit==null)return false;
        visit.state=State.CLOSED;
        return true;
    }
    List<P> connections(){return List.copyOf(sessions.keySet());}

    Action check(P player,boolean current,boolean available,boolean authenticated){
        Visit visit=sessions.get(player);
        if(visit==null)return Action.WAIT;
        State state=visit.state;
        if(!current || !available || (state==State.OPEN && !authenticated)){
            retire(player);
            return Action.REVOKE;
        }
        if(state==State.OPEN)return Action.KEEP;
        if(state!=State.SIGNALED || !authenticated)return Action.WAIT;
        visit.state=State.OPEN;
        return Action.OPEN;
    }
}
