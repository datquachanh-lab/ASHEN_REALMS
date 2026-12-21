package com.ashenrealms.rpg.listeners;

import java.util.*;
import com.ashenrealms.rpg.listeners.PartyManager.*;

/** Pure decision before key verification. Never admit a private roster by head count alone. */
final class GuardianSignup {
    private GuardianSignup(){}
    static final String CLICK="Chọn ô 8 hoặc 9 trống, cúi và nhấp phải.";
    static boolean standingOn(org.bukkit.util.BoundingBox box,double x,double y,double z){
        return x>=box.getMinX() && x<box.getMaxX() && z>=box.getMinZ() && z<box.getMaxZ()
                && Math.abs(y-box.getMaxY())<.01;
    }
    enum Step { WAIT, REMIND, VERIFY, INCOMPLETE, CHANGED }
    enum Mode { NORMAL, ENDLESS, CLOSED }
    static Mode mode(boolean endlessPad,boolean active){
        return !endlessPad?Mode.NORMAL:active?Mode.ENDLESS:Mode.CLOSED;
    }

    static List<String> notice(PartyManager parties,Seat viewer,Roster reserved,List<Seat> seats,
                               int left,boolean endless,boolean verifying,boolean fighting){
        if(fighting)return List.of("Guardian đang giao chiến · Chờ trận kết thúc");
        if(verifying)return List.of("Đang kiểm tra điều kiện · Đã chốt nhóm");
        if(viewer==null)return List.of("Đợi nhân vật sẵn sàng để đăng ký");
        if(!seats.isEmpty()){
            if(!parties.compatible(reserved,viewer))
                return List.of(reserved==null?"Đang ghép công khai · Chờ lượt sau":"Sân đang dành cho đội khác");
            if(poll(parties,reserved,seats,left)==Step.CHANGED)return List.of("Đội hình đã đổi · Chờ đặt lại sân");
            int limit=reserved==null?PartyManager.LIMIT:reserved.members().size();
            String status=(endless?"Tháp Vô Tận":reserved==null?"Ghép công khai":"Đội riêng")
                    +" · "+seats.size()+"/"+limit+" · Còn "+Math.ceilDiv(left,20)+" giây";
            if(seats.contains(viewer))return List.of(status,"Đã đăng ký · Hãy ở lại trong sân");
            if(seats.size()>=limit)return List.of(status,"Nhóm đã đủ người");
            return prompt(status,endless);
        }
        return prompt("Sân trống · Guardian thường cần chìa khóa",false);
    }
    private static List<String> prompt(String status,boolean endless){
        return List.of(status,CLICK,"Hoặc đứng trên nền và gõ /ashen hunt join.",
                endless?"Dùng mặt trên hắc diện thạch khóc.":"Dùng mặt trên khối nền thường.");
    }

    static Step poll(PartyManager parties,Roster reserved,List<Seat> seats,int left){
        if(seats.isEmpty() || seats.size()>PartyManager.LIMIT)return Step.CHANGED;
        for(int i=0;i<seats.size();i++){
            var s=seats.get(i);
            if(!parties.compatible(reserved,s))return Step.CHANGED;
            for(int j=0;j<i;j++)if(seats.get(j).id().equals(s.id()))return Step.CHANGED;
        }
        if(reserved!=null && seats.size()<reserved.members().size()){
            if(left<=0)return Step.INCOMPLETE;
            if(left==100)return Step.REMIND;
        }
        return left>0?Step.WAIT:Step.VERIFY;
    }
}
