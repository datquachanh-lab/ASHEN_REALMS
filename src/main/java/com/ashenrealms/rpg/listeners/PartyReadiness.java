package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.listeners.PartyManager.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;

/** Voluntary reports only. Never consulted by arena admission. Main thread only. */
final class PartyReadiness {
    record Request(Seat seat,Life life,Roster team,int start,boolean endless){}
    private record Report(Request request,int tick,Long stage){}
    private final Map<SessionKey,Request> latest=new HashMap<>();
    private final Map<SessionKey,Report> reports=new HashMap<>();
    private static boolean within(int now,int start,int limit){
        return Integer.compareUnsigned(now-start,limit)<0;
    }
    Request begin(Seat s,Life life,Roster team,int now){
        return begin(s,life,team,now,false);
    }
    Request begin(Seat s,Life life,Roster team,int now,boolean endless){
        if(life==null || !s.session().equals(life.session()) || team==null || !team.members().contains(s))return null;
        var previous=latest.get(s.session());
        if(previous!=null && within(now,previous.start(),100))return null;
        var request=new Request(s,life,team,now,endless);
        latest.put(s.session(),request);
        reports.remove(s.session());
        return request;
    }
    boolean finish(Request r,Seat current,Life life,Roster team,int now,boolean verified){
        return !r.endless() && complete(r,current,life,team,now,verified,null);
    }
    boolean finishStage(Request r,Seat current,Life life,Roster team,int now,Long stage){
        return r.endless() && complete(r,current,life,team,now,stage!=null && stage>0,stage);
    }
    private boolean complete(Request r,Seat current,Life life,Roster team,int now,boolean verified,Long stage){
        if(latest.get(r.seat().session())!=r || r.team()!=team || !r.seat().equals(current)
                || r.life()!=life || !within(now,r.start(),100))return false;
        // Replace the identity token, retaining only its cooldown. Duplicate callbacks are stale.
        latest.put(current.session(),new Request(current,life,team,r.start(),r.endless()));
        if(verified)reports.put(current.session(),new Report(r,now,stage));
        return true;
    }
    boolean reported(Seat member,Life life,Roster group,int tick){
        var status=report(member,life,group,tick);
        return status!=null && !status.request().endless();
    }
    Long stage(Seat member,Life life,Roster group,int tick){
        var status=report(member,life,group,tick);
        return status==null?null:status.stage();
    }
    private Report report(Seat member,Life life,Roster group,int tick){
        var status=reports.get(member.session());
        return status!=null && status.request().team()==group && status.request().life()==life
                && status.request().seat().equals(member) && within(tick,status.tick(),1200)?status:null;
    }
    static String comparison(int size,List<Long> stages){
        if(stages.isEmpty())return "";
        if(new HashSet<>(stages).size()>1)return "§eKhác chặng Vô Tận. Cần cùng vòng và tầng.";
        if(stages.size()!=size)return "§7Vô Tận · Đã báo "+stages.size()+"/"+size+" · Chưa đủ để so sánh.";
        return "§aCả đội đã báo cùng chặng Vô Tận. Mỗi người vẫn cần tự đăng ký.";
    }
    void prune(int tick){
        latest.values().removeIf(r->!within(tick,r.start(),100));
        reports.values().removeIf(r->!within(tick,r.tick(),1200));
    }
    void quit(SessionKey key){latest.remove(key);reports.remove(key);}
    void clear(){latest.clear();reports.clear();}
}
