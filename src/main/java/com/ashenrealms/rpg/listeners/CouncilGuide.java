package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import java.util.ArrayList;
import java.util.List;

final class CouncilGuide {
    private CouncilGuide(){}
    static String ballot(Result view){
        if(view.vote()==null)return "§eTài khoản đã bỏ phiếu trong mùa này.";
        return (view.recorded()?"§aĐã ghi phiếu · ":"§aPhiếu của bạn · ")+view.vote().title;
    }
    static List<String> lines(Cycle cycle,Result view){
        int total=view.counts().values().stream().mapToInt(Integer::intValue).sum();
        var lines=new ArrayList<String>();
        lines.add("§6Hội đồng Elarion · "+cycle.id()+" §f· "+total+" phiếu · Ngưỡng "+cycle.quorum());
        if(view.accountVoted())lines.add(ballot(view));
        if(view.winner()!=null){
            lines.add("§6Mùa đã chốt · "+view.winner().title+" §f· "+view.winner().story);
            lines.add("§bĐọc kết quả tại bục X "+view.winner().altarX()+", Z −12 bằng tay trống.");
        }else{
            if(total>=cycle.quorum())lines.add("§eĐang hòa. Hội đồng tiếp tục nhận phiếu.");
            lines.add("§6Bốn bục phía bắc · Y 100 · Z −12");
            for(var e:Ending.values())lines.add("§bX "+e.altarX()+" §f· "+e.title);
            if(view.canVote()){
                lines.add("§eTay trống, nhấp phải để xem. Giữ Shift và nhấp phải cùng bục trong 10 giây để chốt.");
                lines.add("§7Một phiếu mỗi tài khoản mỗi mùa. Bạn có thể chọn khác phe.");
            }
        }
        lines.add("§b/ashen tower để về Nexus.");
        return List.copyOf(lines);
    }
}
