package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.CharacterGender;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.utils.ItemBuilder;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.inventory.Inventory;
import java.util.List;

final class OriginSteps {
    private OriginSteps(){}
    static final NamespacedKey EMPTY=new NamespacedKey("ashen","origin_slot");
    private static final List<PlayerClass> ROLES=List.of(PlayerClass.VANGUARD,PlayerClass.ARCANIST,
            PlayerClass.RANGER,PlayerClass.WARDEN);

    static CharacterGender gender(int slot,boolean styled){
        if(!styled)return slot==11?CharacterGender.MALE:slot==15?CharacterGender.FEMALE:null;
        if(slot<0 || slot>=36)return null;
        return switch(slot%9){
            case 1,2,3->CharacterGender.MALE;
            case 5,6,7->CharacterGender.FEMALE;
            default->null;
        };
    }
    static PlayerClass role(int slot,boolean styled){
        if(!styled)return ClassSelectionGui.getClassForSlot(slot).orElse(null);
        if(slot<0 || slot>=36 || slot%9==4)return null;
        int col=slot%9;
        return ROLES.get((col>4?col-1:col)/2);
    }

    /** Per-view preview. Only the separate emerald may consume a matching choice. */
    static final class Choice {
        private String tag;
        boolean select(String expected,String actual){
            if(expected==null || !expected.equals(actual))return false;
            tag=actual;
            return true;
        }
        boolean confirms(int slot,String actual){
            return slot==RaceSelectionGui.CONFIRM && tag!=null && tag.equals(actual);
        }
    }
    static void button(Inventory inv,NamespacedKey key,String tag,String label){
        var b=tag==null?ItemBuilder.of(Material.GRAY_DYE)
                .name(Component.text("Chọn một thẻ trước",NamedTextColor.GRAY))
                :ItemBuilder.of(Material.EMERALD)
                .name(Component.text("Xác nhận · "+label,NamedTextColor.GREEN))
                .lore(List.of(Component.text("Nhấn để lưu lựa chọn.",NamedTextColor.WHITE)))
                .persistentString(key,tag);
        inv.setItem(RaceSelectionGui.CONFIRM,b.hideFlags().build());
    }

    static Inventory genders(NamespacedKey key,Race race,CharacterGender selected,boolean styled){
        var holder=new AshenGuiHolder(AshenGuiHolder.GuiType.GENDER_SELECTION,styled);
        var inv=Bukkit.createInventory(holder,54,styled?RoyalUi.step(race.getHomeFloor()-1):
                Component.text(race.getDisplayName()+" · Giới tính",NamedTextColor.DARK_PURPLE));
        holder.setInventory(inv);
        var blank=ItemBuilder.of(Material.BLACK_STAINED_GLASS_PANE).name(Component.empty()).hideFlags().build();
        for(int i=0;i<54;i++){
            var gender=gender(i,styled);
            if(gender==null){
                if(!styled)inv.setItem(i,blank);
                continue;
            }
            inv.setItem(i,ItemBuilder.of(gender==CharacterGender.MALE?Material.LAPIS_LAZULI:Material.AMETHYST_SHARD)
                    .icon(styled?EMPTY:null)
                    .name(Component.text(race.getDisplayName()+" · "+gender.label+(selected==gender?" ✓":""),NamedTextColor.AQUA))
                    .lore(List.of(Component.text(selected==gender?"Đang sử dụng":"Nhấn để xem trước",NamedTextColor.GOLD),
                            Component.text("Chờ 30 giây giữa hai lần đổi.",NamedTextColor.GRAY)))
                    .hideFlags().persistentString(key,gender.name()).build());
        }
        button(inv,key,null,null);
        return inv;
    }
}
