package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.listeners.PartyManager.*;
import com.ashenrealms.rpg.world.Bearing;
import com.ashenrealms.rpg.world.TowerPortal;
import java.util.*;
import java.util.function.Predicate;
import java.util.function.Function;

/** Main thread. Do not queue messages across roster or session changes. */
final class PartyMessages {
    private final Map<SessionKey,Integer> last=new HashMap<>();
    boolean allow(Seat sender,int now){
        var previous=last.get(sender.session());
        if(previous!=null && Integer.compareUnsigned(now-previous,20)<0)return false;
        last.put(sender.session(),now);
        return true;
    }
    void quit(SessionKey key){last.remove(key);}
    void clear(){last.clear();}
    static boolean valid(String text){
        return !text.isBlank() && text.length()<=160 && text.indexOf('§')<0
            && text.codePoints().noneMatch(c->Character.isISOControl(c) || Character.getType(c)==Character.FORMAT
                    || Character.getType(c)==Character.LINE_SEPARATOR || Character.getType(c)==Character.PARAGRAPH_SEPARATOR);
    }
    static <T> List<T> audience(PartyManager parties,Seat sender,Roster roster,Function<Seat,T> resolve,Predicate<T> visible){
        if(roster==null || parties.roster(sender)!=roster)return List.of();
        return roster.members().stream().filter(s->!s.equals(sender) && parties.roster(s)==roster)
                .map(resolve).filter(Objects::nonNull).filter(visible).toList();
    }
    record Rally(String world,int x,int y,int z){
        String describe(String viewerWorld,int vx,int vy,int vz){
            var place=TowerPortal.place(world);
            if(place==null || TowerPortal.place(viewerWorld)==null)return null;
            if(!world.equals(viewerWorld))return "Tập hợp · "+place.label()+" · Khác thế giới";
            int dy=y-vy;
            String horizontal=x==vx && z==vz && dy!=0?"Cùng cột":Bearing.describe((double)x-vx,(double)z-vz);
            return "Tập hợp · "+place.label()+" · X "+x+" Y "+y+" Z "+z+" · "+horizontal
                +(dy==0?"":(dy>0?" · Lên ":" · Xuống ")+Math.abs(dy)+" khối");
        }
    }
}
