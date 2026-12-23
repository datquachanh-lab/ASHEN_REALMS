package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.utils.ItemBuilder;
import java.util.List;
import net.kyori.adventure.text.Component;
import org.bukkit.Material;
import org.bukkit.inventory.Inventory;
import static net.kyori.adventure.text.format.NamedTextColor.*;

public enum HuntPanel {
    PARTY(45,"Đội săn","Kiểm tra phạm vi chia XP.",Material.SHIELD),
    WALLET(47,"Ví vật liệu","Xem nguyên liệu và đá đang có.",Material.EMERALD),
    HISTORY(50,"Lịch sử thưởng","Xem các phần thưởng đã ghi nhận.",Material.WRITABLE_BOOK),
    MAP(52,"Bản đồ","Đo hướng đến NPC và cổng.",Material.COMPASS);

    final int start;
    private final String title,hint;
    private final Material icon;
    HuntPanel(int start,String title,String hint,Material icon){
        this.start=start;this.title=title;this.hint=hint;this.icon=icon;
    }
    public static HuntPanel at(int slot,boolean styled){
        for(var action:values())
            if(slot==action.start+(action.start<49?1:0) || styled && (slot==action.start || slot==action.start+1))return action;
        return null;
    }
    static void install(Inventory inv,boolean styled){
        for(int i=45;i<54;i++){
            var action=at(i,styled);
            if(action!=null)inv.setItem(i,ItemBuilder.of(action.icon).icon(styled?OriginSteps.EMPTY:null)
                    .name(Component.text(action.title,GOLD)).lore(List.of(Component.text(action.hint,AQUA))).hideFlags().build());
        }
        if(!styled)for(int i=0;i<54;i++)if(inv.getItem(i)==null){
            Material color=i<9 || i>=45?Material.BROWN_STAINED_GLASS_PANE:Material.GRAY_STAINED_GLASS_PANE;
            inv.setItem(i,ItemBuilder.of(color).name(Component.space()).hideFlags().build());
        }
    }
}
