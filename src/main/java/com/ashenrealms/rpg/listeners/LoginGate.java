package com.ashenrealms.rpg.listeners;

import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;

/** Main-thread only. Bukkit Player equality may span reconnects. */
final class LoginGate<P> {
    enum Action { WAIT, OPEN, KEEP, REVOKE }
    private enum State { JOINED, SIGNALED, OPEN }
    private final Map<P,State> sessions=new IdentityHashMap<>();
    void join(P player){sessions.putIfAbsent(player,State.JOINED);}
    void signal(P player){sessions.replace(player,State.JOINED,State.SIGNALED);}
    boolean open(P player){return sessions.get(player)==State.OPEN;}
    // An in-flight callback may observe revocation before the next periodic check.
    boolean permit(P player, java.util.function.BooleanSupplier proof, Runnable onLoss){
        if(!open(player))return false;
        if(proof.getAsBoolean())return open(player);
        if(retire(player))onLoss.run();
        return false;
    }
    boolean retire(P player){return sessions.remove(player)!=null;}
    List<P> connections(){return List.copyOf(sessions.keySet());}

    Action check(P player,boolean current,boolean available,boolean authenticated){
        State state=sessions.get(player);
        if(state==null)return Action.WAIT;
        if(!current || !available || (state==State.OPEN && !authenticated)){
            sessions.remove(player);
            return Action.REVOKE;
        }
        if(state==State.OPEN)return Action.KEEP;
        if(state!=State.SIGNALED || !authenticated)return Action.WAIT;
        sessions.put(player,State.OPEN);
        return Action.OPEN;
    }
}
