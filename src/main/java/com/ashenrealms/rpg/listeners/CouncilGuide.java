package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import com.ashenrealms.rpg.world.valthera.CouncilSeason;
import java.util.ArrayList;
import java.util.List;

public final class CouncilGuide {
    private CouncilGuide(){}
    static final String RAID_REQUIRED="§eChưa thể bỏ phiếu · Nhân vật cần hạ Aetherion trong mùa này. Gây sát thương hoặc hỗ trợ người đã đánh Boss.";
    static String ballot(Result view){
        if(view.vote()==null)return "§eTài khoản đã bỏ phiếu trong mùa này.";
        return (view.recorded()?"§aĐã ghi phiếu · ":"§aPhiếu của bạn · ")+view.vote().title;
    }
    private static String effect(Ending e){
        return switch(e){
            case ETERNAL_SEAL -> "+5% DEF khi nhận đòn, +10% lượng HP hồi thụ động ngoài giao tranh.";
            case SHATTERED_REBIRTH -> "Quái thường và tinh anh có thêm cơ hội rơi đá nếu lượt đầu không ra đá.";
            case DIVINE_ASCENSION -> "+5 điểm phần trăm vào hệ số sát thương nguyên tố của kỹ năng.";
            case MORTAL_FREEDOM -> "Mở Tháp Vô Tận. Đọc bục chiến thắng để biết tầng tiếp theo.";
        };
    }
    static String preview(Ending e,CouncilSeason season){
        if(season==null || !season.enabled(e))return "§7Chỉ mở kết truyện, hiệu ứng tắt trong mùa này.";
        return "§eNếu thắng · "+effect(e);
    }
    static List<String> outcome(Result view,CouncilSeason season){
        var e=view.winner();
        if(e==null)return List.of();
        if(season==null || !season.enabled(e))return List.of("§7Hiệu ứng của kết cục này đã tắt.");
        if(!season.active(e))return List.of("§eChưa xác minh hiệu ứng. Kiểm tra lại bằng /ashen quest.");
        var lines=new ArrayList<String>();
        lines.add("§aĐang áp dụng · "+effect(e));
        season.title(view).ifPresent(t->lines.add("§6Danh hiệu mùa · §d"+t));
        return List.copyOf(lines);
    }
    static List<String> lines(Cycle cycle,Result view){return lines(cycle,view,null);}
    public static List<String> lines(Cycle cycle,Result view,CouncilSeason season){
        int total=view.counts().values().stream().mapToInt(Integer::intValue).sum();
        var lines=new ArrayList<String>();
        lines.add("§6Hội đồng Elarion · "+cycle.id()+" §f· "+total+" phiếu · Ngưỡng "+cycle.quorum());
        if(view.accountVoted())lines.add(ballot(view));
        if(view.winner()!=null){
            lines.add("§6Mùa đã chốt · "+view.winner().title+" §f· "+view.winner().story);
            lines.addAll(outcome(view,season));
            lines.add("§bĐọc kết quả tại bục X "+view.winner().altarX()+", Z −12 bằng tay trống.");
        }else{
            if(total>=cycle.quorum())lines.add("§eĐang hòa. Hội đồng tiếp tục nhận phiếu.");
            lines.add("§6Bốn bục phía bắc · Y 100 · Z −12");
            for(var e:Ending.values())lines.add("§bX "+e.altarX()+" §f· "+e.title+" · "+preview(e,season));
            if(view.needsRaid())lines.add(RAID_REQUIRED);
            if(view.canVote()){
                lines.add("§eTay trống, nhấp phải để xem. Giữ Shift và nhấp phải cùng bục trong 10 giây để chốt.");
                lines.add("§7Một phiếu mỗi tài khoản mỗi mùa. Bạn có thể chọn khác phe.");
            }
        }
        lines.add("§b/ashen tower để về Nexus.");
        return List.copyOf(lines);
    }
}
