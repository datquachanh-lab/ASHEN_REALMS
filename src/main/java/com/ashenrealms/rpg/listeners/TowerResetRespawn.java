package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import java.util.HashMap;
import java.util.Map;
import java.util.function.BooleanSupplier;

/** Main thread only. A missing profile has no equipment admission or death receipt to replay. */
final class TowerResetRespawn<P,T> {
    private static final class Request<P,T> {
        final P player;
        final T target;
        final BooleanSupplier current;
        boolean claimed;
        Request(P player,T target,BooleanSupplier current){
            this.player=player;
            this.target=target;
            this.current=current;
        }
    }
    private final Map<SessionKey,Request<P,T>> pending=new HashMap<>();

    boolean run(SessionKey key,P player,T target,BooleanSupplier current,BooleanSupplier dead,
                Runnable respawn,BooleanSupplier landed){
        if(target==null || !current.getAsBoolean() || !dead.getAsBoolean())return false;
        var request=new Request<>(player,target,current);
        if(pending.putIfAbsent(key,request)!=null)return false;
        try{
            respawn.run();
            return request.claimed && current.getAsBoolean() && !dead.getAsBoolean() && landed.getAsBoolean();
        }finally{
            pending.remove(key,request);
        }
    }

    T claim(SessionKey key,P player){
        var request=pending.get(key);
        if(request==null || request.player!=player || request.claimed || !request.current.getAsBoolean())return null;
        request.claimed=true;
        return request.target;
    }
}
