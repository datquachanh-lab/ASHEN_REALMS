package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.RewardHistory;
import java.util.*;

/** A read-only narrative projection of this generation's verified quest pages. */
public final class DivineMark {
    private DivineMark(){}
    private record Memory(String key,String name,String first,String second){}
    private static final List<Memory> BOOK=List.of(
        new Memory("solar_heart","Solar Heart",
            "Mặt trời lặn trên vịnh. Trong lòng bàn tay, một nhịp đập vẫn sáng.",
            "Sáu vệt lửa cùng khép lại quanh một ngôi sao thứ bảy."),
        new Memory("verdant_seed","Verdant Seed",
            "Hạt giống nứt ra. Từ rễ cây thế giới vọng về tiếng hát của bảy người.",
            "Khi câu hát cuối cùng cất lên, chỉ còn sáu giọng đáp lời."),
        new Memory("tidal_crown","Tidal Crown",
            "Sau nhát cuốc cuối, nước biển tràn qua một đường hầm đã khô từ lâu.",
            "Trên mặt nước, ngọn tháp chìm dần. Bóng nó vẫn vươn tới trời."),
        new Memory("ember_core","Ember Core",
            "Giữa tro nguội, một bàn tay vun đất thành hình thế giới.",
            "Cũng bàn tay ấy bóp vỡ nó. Một giọng nói hỏi liệu lần sau có tốt hơn."),
        new Memory("soul_prism","Soul Prism",
            "Trên phố tối, mỗi ô cửa trong lăng kính giữ một khuôn mặt.",
            "Ngươi nhận ra cái giá của một thế giới mới khi ô cửa đầu tiên tắt."),
        new Memory("moon_fragment","Moon Fragment",
            "Ánh trăng rọi lên sáu dấu tay in trên đá. Mỗi dấu tay giữ một mắt xích.",
            "Mắt xích cuối rạn vỡ. Từ bên kia, có người gọi tên ngươi."),
        new Memory("celestial_sigil","Celestial Sigil",
            "Bảy mảnh ký ức lồng thành một vòng sáng. Aetherion mở mắt.",
            "Sáu vị thần từng chọn phong ấn. Lần này, ai sẽ định đoạt số phận Elarion?"));

    static String title(String key){
        for(var chapter:BOOK)if(chapter.key.equals(key))return chapter.name;
        return key;
    }

    public static List<String> lines(int page,List<RewardHistory> history){
        if(page<0 || page>BOOK.size())throw new IllegalArgumentException("Invalid relic page");
        if(page>history.size())return List.of("§eChưa mở sổ Thánh Tích tại tầng này.");
        var lines=new ArrayList<String>();
        int found=0;
        for(var entry:history){
            int floor=entry.floor();
            if(floor!=lines.size()+1 || floor>BOOK.size() || entry.rewards().size()>5)
                throw new IllegalStateException("Invalid quest sequence");
            var chapter=BOOK.get(floor-1);
            int steps=entry.rewards().size();
            if(steps==5){
                var proofs=entry.rewards().getLast().proofs();
                if(found!=floor-1 || !proofs.containsAll(Set.of(chapter.key,"floor_0"+floor+"_seal")))
                    throw new IllegalStateException("Invalid relic sequence");
                found++;
            }
            String label=floor+" · "+TowerPortal.floorName(floor);
            lines.add(steps==5?"§6✦ "+label+" §f· "+chapter.name:"§7◇ "+label+" · "+steps+"/5");
        }
        if(page>0){
            if(page>found)return List.of(lines.get(page-1),"§eHoàn thành chính tuyến tầng này để mở ký ức.");
            var chapter=BOOK.get(page-1);
            return List.of(lines.get(page-1),"§f"+chapter.first,"§d"+chapter.second,"§7Trở về · /ashen quest relics");
        }
        lines.addFirst("§d✦ Thần Ấn §f· "+found+"/7 Thánh Tích");
        lines.add(found==7?"§6Đủ bảy ký ức · Xem lộ trình tại /ashen tower"
                :found==history.size()?"§7Chưa mở chính tuyến tiếp theo."
                :"§eTiếp theo · "+TowerPortal.floorName(found+1)+" · /ashen quest guide");
        if(found>0)lines.add("§b/ashen quest relics "+found+" §7· Đọc ký ức mới nhất");
        return List.copyOf(lines);
    }
}
