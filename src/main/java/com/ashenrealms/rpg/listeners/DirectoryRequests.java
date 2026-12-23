package com.ashenrealms.rpg.listeners;

import java.util.HashMap;
import java.util.Map;
import java.util.Objects;

/** Main thread. Opening the local hunt menu does not consume a database lookup. */
final class DirectoryRequests<K> {
    private static final long INTERVAL = 2_000_000_000L;
    private final Map<K,Long> reads = new HashMap<>(), boards = new HashMap<>();
    boolean read(K life,long now){
        Long last=reads.get(life);
        if(last!=null && now-last<INTERVAL)return false;
        reads.put(life,now);
        return true;
    }
    boolean board(K life,long now){
        Long last=boards.get(life);
        if(last!=null && now-last<INTERVAL)return false;
        Long read=reads.get(life);
        if(read!=null && now-read<INTERVAL)return false;
        boards.put(life,now);
        // A late response for a previous screen must not replace the new one.
        reads.remove(life);
        return true;
    }
    boolean current(K life,long stamp){return Objects.equals(reads.get(life),stamp);}
    void remove(K life){reads.remove(life);boards.remove(life);}
    void clear(){reads.clear();boards.clear();}
}
