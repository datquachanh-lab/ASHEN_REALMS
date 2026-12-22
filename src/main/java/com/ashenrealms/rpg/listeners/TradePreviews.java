package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.character.TradeManager.Agreement;
import com.ashenrealms.rpg.combat.SessionKey;
import java.util.*;

/** Open, unsubmitted exchanges only. All operations run on the server thread. */
final class TradePreviews {
    private final Map<Member,Agreement> open=new HashMap<>();

    Agreement get(Member m){return open.get(m);}

    void add(Agreement a){
        var o=a.offer();
        if(open.containsKey(o.left()) || open.containsKey(o.right()))throw new IllegalStateException("Busy participant");
        open.put(o.left(),a);
        open.put(o.right(),a);
    }

    boolean detach(Agreement a){
        var o=a.offer();
        if(get(o.left())!=a || get(o.right())!=a)return false;
        open.remove(o.left());
        open.remove(o.right());
        return true;
    }

    boolean cancel(Agreement a){
        if(!detach(a))return false;
        a.cancel();
        return true;
    }

    Agreement retire(SessionKey key){
        var found=open.entrySet().stream().filter(e->e.getKey().session().equals(key))
                .map(Map.Entry::getValue).findFirst().orElse(null);
        return found!=null && cancel(found)?found:null;
    }

    List<Agreement> expire(int tick){
        if(open.isEmpty())return List.of();
        var expired=new ArrayList<Agreement>();
        for(var a:new HashSet<>(open.values()))
            if(!a.offer().live(tick) && cancel(a))expired.add(a);
        return expired;
    }
}
