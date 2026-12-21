package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import java.util.HashMap;
import java.util.Map;

/** Per encounter, keyed by the original signed seat even after level gains. */
final class GuardianBoundary {
    enum Event {
        EXIT("§eBạn đã ra ngoài sân Guardian. Hãy quay lại trước khi boss ngã xuống để được xét thưởng."),
        BACK("§aBạn đã trở lại sân Guardian. Hãy ở trong sân đến cuối trận."),
        EMPTY("§eTrận Guardian đã đóng vì không còn thành viên hợp lệ trong sân."),
        MISSED("§eBạn ở ngoài sân khi Guardian ngã xuống nên không được xét thưởng.");
        final String message;
        Event(String message){this.message=message;}
    }
    enum Phase { ACTIVE, EMPTY, FINISH }
    // Hold the return notice until a full second back inside. Stepping along the
    // boundary should not generate a pair of chat messages every server tick.
    private final Map<Member,Integer> insideSince=new HashMap<>();
    Event observe(Member signed,Member current,boolean inside,Phase phase,int tick){
        if(current==null || !signed.life().equals(current.life())
                || signed.characterGeneration()!=current.characterGeneration())return null;
        if(!inside){
            if(phase==Phase.EMPTY)return Event.EMPTY;
            if(phase==Phase.FINISH)return Event.MISSED;
            boolean first=!insideSince.containsKey(signed);
            insideSince.put(signed,null);
            return first?Event.EXIT:null;
        }
        if(phase!=Phase.ACTIVE || !insideSince.containsKey(signed))return null;
        Integer start=insideSince.putIfAbsent(signed,tick);
        if(start==null || tick-start<20)return null;
        insideSince.remove(signed);
        return Event.BACK;
    }
    boolean watching(){return !insideSince.isEmpty();}
    void interrupt(Member signed){if(insideSince.containsKey(signed))insideSince.put(signed,null);}
    void clear(){insideSince.clear();}
}
