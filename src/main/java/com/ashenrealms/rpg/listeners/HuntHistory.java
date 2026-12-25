package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.ValtheraLoot.HuntEntry;
import java.util.*;

final class HuntHistory {
    private HuntHistory() {}

    static List<String> wallet(com.ashenrealms.rpg.world.valthera.ValtheraLoot.HuntWallet view) {
        var lines=new ArrayList<String>();
        lines.add("§6Ví cá nhân đã lưu · §fCấp "+view.level()+" §a"+view.xp()+" XP §e"+view.gold()+" vàng");
        if(view.items().isEmpty())lines.add("§7Chưa có nguyên liệu hoặc đá nâng cấp.");
        var items=view.items().entrySet().stream().map(e->"§b"+e.getKey()+" §f×"+e.getValue()).toList();
        for(int i=0;i<items.size();i+=3)
            lines.add(String.join(" §8· ",items.subList(i,Math.min(i+3,items.size()))));
        lines.add("§7Chỉ hiện số dư dương · /ashen hunt history xem thưởng");
        return List.copyOf(lines);
    }

    static List<String> lines(List<HuntEntry> entries) {
        if(entries.isEmpty())return List.of("§7Không có thưởng săn trong 64 biên nhận gần nhất của nhân vật.");
        var lines=new ArrayList<String>();
        lines.add("§6Nhật ký săn · §fPhần của bạn · Tối đa 5 kết quả trong 64 biên nhận");
        for(var e:entries) {
            if(!e.mob().matches("[a-z0-9_]{1,96}") || e.level()<1 || e.gold()<0 || e.xp()<0
                    || e.shared() && !e.materials().keySet().stream().allMatch(com.ashenrealms.rpg.world.valthera.BossFragments::tradable))
                throw new IllegalArgumentException("Invalid hunt summary");
            var title=e.mob().replace('_',' ');
            lines.add("§8#"+e.encounter().toString().substring(0,8)+(e.shared()?" §bĐội":" §6Cá nhân")
                    +" §f"+title+" §7cấp "+e.level()+" §a+"+e.xp()+" XP"+(e.shared() && e.gold()==0?"":" §e+"+e.gold()+" vàng"));
            if(!e.materials().isEmpty()) {
                var items=new StringJoiner(" · ");
                new TreeMap<>(e.materials()).forEach((id,n)->{
                    if(!id.matches("[a-z0-9_]{1,64}") || n<=0)throw new IllegalArgumentException("Invalid drop");
                    items.add(id+" ×"+n);
                });
                lines.add("  §b"+items);
            }
        }
        return List.copyOf(lines);
    }
}
