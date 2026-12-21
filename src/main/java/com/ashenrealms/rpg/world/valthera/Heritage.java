package com.ashenrealms.rpg.world.valthera;

import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.world.TowerPortal;
import java.util.*;

/** A single authored route on the native map. Y is the clicked block, not the support. */
public enum Heritage {
    DAWN(Race.HUMAN,1,5,400,"Lời Thề Thành Dawnwatch","Người Giữ Chiến Kỳ",
        site(88,66,178,"LECTERN","Nhận lời thề"),
        site(-156,70,96,"RED_BANNER","Tìm cờ cổ ở vọng gác phía tây"),
        site(-88,68,122,"LOOM","Khâu lại cờ tại trạm quân nhu")),
    DEW(Race.HIGH_ELF,2,12,750,"Giọt Sương Vĩnh Cửu","Người Gột Rửa Linh Hồ",
        site(-24,70,12,"LECTERN","Nhận lời thề"),
        site(144,78,-64,"WATER_CAULDRON","Hứng sương dưới tán cổ thụ"),
        site(196,68,-112,"SEA_LANTERN","Thanh tẩy hồ tại đèn đá")),
    HAMMER(Race.DWARF,3,19,1200,"Búa Thần Khaz Drumm","Thợ Rèn Cổ Ngữ",
        site(-24,62,12,"LECTERN","Nhận lời thề"),
        site(-178,54,54,"CHISELED_BOOKSHELF","Tìm bản vẽ trong kho cổ ngữ"),
        site(88,62,36,"SMITHING_TABLE","Khôi phục bản vẽ tại bàn rèn")),
    ALPHA(Race.BEASTFOLK,4,26,1800,"Tiếng Gầm Đầu Đàn","Thợ Săn Độc Hành",
        site(-24,66,12,"LECTERN","Nhận lời thề")),
    SHADOW(Race.UMBRAKIN,5,33,2500,"Bóng Đêm Không Chủ","Kẻ Phá Khế Ước",
        site(-24,70,12,"LECTERN","Nhận lời thề"),
        site(132,70,80,"SOUL_LANTERN","Tìm khế ước dưới ngọn đèn hồn"),
        site(132,94,80,"BELL","Giải khế tại đỉnh tháp chuông")),
    FIRE(Race.DRAKARI,6,40,3500,"Huyết Mạch Cổ Long","Người Mang Lửa Ignar",
        site(-24,80,12,"LECTERN","Nhận lời thề"),
        site(148,84,-46,"MAGMA_BLOCK","Đánh thức ngọn lửa Ignar"),
        site(218,98,-82,"LODESTONE","Mang lửa qua cầu bazan tới lõi núi trong 30 giây")),
    WINGS(Race.SERAPHIM,7,47,5000,"Đôi Cánh Gãy","Ký Ức Thiên Giới",
        site(-24,108,12,"LECTERN","Nhận lời thề"),
        site(-148,116,-42,"AMETHYST_BLOCK","Đánh thức ký ức tại đảo sao"),
        site(-224,128,-74,"BEACON","Ghép lại ký ức phong ấn Aetherion"));

    public static final String PREY="drakgor_mammoth_brute";
    public record Site(int x,int y,int z,String material,String label){
        public String hint(){return label+" ("+x+", "+y+", "+z+")";}
    }
    private static Site site(int x,int y,int z,String material,String label){return new Site(x,y,z,material,label);}
    public final Race race;
    public final int floor,minLevel,gold;
    public final String title,honor,world,id;
    public final List<Site> sites;
    Heritage(Race race,int floor,int level,int gold,String title,String honor,Site... sites){
        this.race=race;this.floor=floor;minLevel=level;this.gold=gold;this.title=title;this.honor=honor;
        world=TowerPortal.FLOORS.get(floor-1);id="q_race_"+race.name().toLowerCase(Locale.ROOT);
        this.sites=List.of(sites);
    }
    public static Heritage at(String world){
        for(var q:values())if(q.world.equals(world))return q;
        return null;
    }
    public int index(int x,int y,int z,String material){
        for(int i=0;i<sites.size();i++){
            var s=sites.get(i);
            if(s.x==x && s.y==y && s.z==z && s.material.equals(material))return i;
        }
        return -1;
    }
    public int needed(){return this==ALPHA?2:sites.size();}
    public String hint(int progress){
        if(progress==needed())return "Trở về bục nhận thưởng · "+sites.getFirst().hint();
        if(this==ALPHA && progress==1)return "Tự hạ Mammoth Brute ở Cồn bọ cạp, không hồi HP từ đòn đầu. Sau đó về bục.";
        return sites.get(progress).hint();
    }
    public record Visit(String message,int award,long gold,long time,boolean ignited){
        Visit(String message,int award,long gold,long time){this(message,award,gold,time,false);}
    }
}
