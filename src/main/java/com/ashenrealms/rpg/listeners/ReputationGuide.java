package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.FactionReputation.Progress;
import static com.ashenrealms.rpg.world.valthera.FactionReputation.*;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.StringJoiner;

final class ReputationGuide {
    private static final DateTimeFormatter DATE=DateTimeFormatter.ofPattern("dd/MM/yyyy",java.util.Locale.ROOT);
    private ReputationGuide(){}
    static List<String> lines(Progress progress){
        var row=progress.standing();
        if(row.faction()==null)return List.of(
                ChatNotice.QUEST.line("Bạn chưa chọn phe. Từ cấp 20, đến Nexus tại Z −24."),
                "§eChọn tay trống và nhấp phải một trong sáu bục để đọc lời thề.");
        var missing=new StringJoiner(", ");
        for(int i=1;i<=7;i++)if(!progress.creditedFloors().contains(i))missing.add(Integer.toString(i));
        return List.of(
                ChatNotice.QUEST.line(row.faction().title+" §6· "+row.points()+" danh vọng"),
                "§7"+DATE.format(progress.date())+" · Đổi ngày lúc 0 giờ Việt Nam",
                row.hunts()==HUNTS?"§a✓ Đã săn đủ "+HUNTS+" quái · Đã nhận "+DAILY_POINTS+" điểm"
                        :"§eSăn "+row.hunts()+"/"+HUNTS+" §f· Quái thường hoặc tinh anh lệch tối đa 5 cấp · +"+DAILY_POINTS,
                row.donated()?"§a✓ Đã hiến hôm nay · Đã nhận "+GIFT_POINTS+" điểm"
                        :"§eHiến "+COST+" nguyên liệu cùng tầng §f· Nexus Z −32 · +"+GIFT_POINTS,
                missing.length()==0?"§a✓ Đã nhận danh vọng từ cả 7 Guardian"
                        :"§6Guardian "+row.guardians()+"/7 §f· Chưa nhận ở tầng "+missing+" · +"+GUARDIAN_POINTS+" mỗi tầng");
    }
}
