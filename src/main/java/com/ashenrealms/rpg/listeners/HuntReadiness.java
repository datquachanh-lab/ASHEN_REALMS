package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.HuntingAtlas;
import com.ashenrealms.rpg.world.valthera.HuntShare;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import java.util.List;

final class HuntReadiness {
    private HuntReadiness() {}

    static String location(HuntingAtlas.Floor floor, Point here, boolean active) {
        if (!HuntShare.withinGround(floor,here,here,0,active)) return null;
        var den=floor.territory(here.x(),here.z());
        if (den!=null) return "Lãnh địa " + den.mob();
        var zone=floor.zone(here.x(),here.z());
        return zone==null ? "Vùng săn" : zone.name();
    }

    static String status(HuntingAtlas.Floor floor, Point ally, Point here, double squaredDistance,
                         int level, int allyLevel, boolean active) {
        if (!Double.isFinite(squaredDistance) || squaredDistance<0) return "§7Chưa xác minh vị trí";
        if (squaredDistance>32*32) return "§eCách bạn quá 32 khối";
        if (!HuntShare.withinGround(floor,ally,here,squaredDistance,active)) return "§eChưa cùng bãi";
        if (!HuntShare.nearby(level,allyLevel,squaredDistance)) return "§eNgoài điều kiện cấp nhận XP";
        return "§aCùng bãi, trong tầm và hợp cấp";
    }

    static List<String> notes(boolean active) {
        return List.of(active ? "§eCần đóng góp hợp lệ trên cùng mục tiêu trong 200 tick gần nhất."
                              : "§7Chế độ chia theo vị trí và cấp, không bắt buộc góp sát thương.",
                "§7Core kiểm lại tại nơi hạ quái. Xem phần thực nhận bằng /ashen hunt history.");
    }
}
