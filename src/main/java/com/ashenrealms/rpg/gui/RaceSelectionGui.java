package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.utils.ItemBuilder;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextDecoration;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;

import java.util.List;
import java.util.Optional;

/** Both layouts resolve by homeland, independently of the legacy skin atlas order. */
public final class RaceSelectionGui {
    public static final int INVENTORY_SIZE=54;
    static final int CONFIRM=49;
    private static final int[] ICONS={10,12,14,16,29,31,33};
    private static final int[] CARDS={0,2,5,7,19,21,24};
    private static final List<Race> ORDER=java.util.Arrays.stream(Race.values())
            .sorted(java.util.Comparator.comparingInt(Race::getHomeFloor)).toList();
    private static final NamedTextColor[] COLORS={NamedTextColor.GOLD,NamedTextColor.GREEN,NamedTextColor.YELLOW,
            NamedTextColor.WHITE,NamedTextColor.LIGHT_PURPLE,NamedTextColor.RED,NamedTextColor.AQUA};
    private RaceSelectionGui(){}

    public static Optional<Race> getRaceForSlot(int slot){return card(slot,false);}
    static Optional<Race> card(int slot,boolean styled){
        if(slot<0 || slot>=INVENTORY_SIZE)return Optional.empty();
        for(int i=0;i<ORDER.size();i++){
            int dx=slot%9-CARDS[i]%9,dy=slot/9-CARDS[i]/9;
            if(styled ? dx>=0 && dx<(i==5?3:2) && dy>=0 && dy<2 : ICONS[i]==slot)
                return Optional.of(ORDER.get(i));
        }
        return Optional.empty();
    }

    static final class Preview {
        private Race current;
        Race current(){return current;}
        boolean choose(int slot,boolean styled,Race tagged){
            if(tagged==null || card(slot,styled).orElse(null)!=tagged)return false;
            current=tagged;
            return true;
        }
        boolean confirms(int slot,Race tagged){return slot==CONFIRM && current!=null && tagged==current;}
    }

    public static Inventory create(NamespacedKey key){return create(key,false);}
    static Inventory create(NamespacedKey key,boolean styled){
        var holder=new AshenGuiHolder(AshenGuiHolder.GuiType.RACE_SELECTION,styled);
        var inv=Bukkit.createInventory(holder,INVENTORY_SIZE,styled?RoyalUi.origins():
                Component.text("✦ Chọn chủng tộc",NamedTextColor.DARK_PURPLE,TextDecoration.BOLD));
        holder.setInventory(inv);
        var blank=ItemBuilder.of(Material.BLACK_STAINED_GLASS_PANE).name(Component.empty()).hideFlags().build();
        var trim=ItemBuilder.of(Material.PURPLE_STAINED_GLASS_PANE).name(Component.empty()).hideFlags().build();
        for(int slot=0;slot<INVENTORY_SIZE;slot++){
            var race=card(slot,styled).orElse(null);
            if(race==null){
                if(!styled)inv.setItem(slot,slot<9 || slot>=45?trim:blank);
                continue;
            }
            int floor=race.getHomeFloor();
            var item=ItemBuilder.of(race.getIconMaterial())
                    .icon(styled?new NamespacedKey("ashen","origin_slot"):null)
                    .name(Component.text("✦ "+race.getDisplayName(),COLORS[floor-1],TextDecoration.BOLD))
                    .lore(List.of(Component.text(race.homelandLabel(),NamedTextColor.GRAY),
                            Component.empty(),Component.text("Nội tại",NamedTextColor.GOLD),
                            Component.text(race.getPassiveDescription(),NamedTextColor.WHITE),
                            Component.text(race.getSkillName(),NamedTextColor.AQUA),
                            Component.text(race.getSkillDescription(),NamedTextColor.WHITE),
                            Component.empty(),Component.text("Nhấn để xem trước",NamedTextColor.GREEN)))
                    .hideFlags().persistentString(key,race.getId()).build();
            inv.setItem(slot,item);
        }
        if(!styled){
            inv.setItem(4,ItemBuilder.of(Material.NETHER_STAR)
                    .name(Component.text("01 · Chủng tộc   02 · Giới tính   03 · Lớp",NamedTextColor.GOLD))
                    .lore(List.of(Component.text("Tầng 1–4 ở trên, tầng 5–7 ở dưới.",NamedTextColor.GRAY))).build());
        }
        inv.setItem(CONFIRM,ItemBuilder.of(Material.GRAY_DYE)
                .name(Component.text("Chọn một tộc trước",NamedTextColor.GRAY)).build());
        return inv;
    }

    static void preview(AshenGuiHolder holder,NamespacedKey key,Race race){
        var inventory=holder.getInventory();
        if(!holder.styled()){
            for(int slot:ICONS){
                var icon=inventory.getItem(slot);
                if(icon!=null)icon.editMeta(meta->meta.setEnchantmentGlintOverride(card(slot,false).orElseThrow()==race));
            }
        }
        inventory.setItem(CONFIRM,ItemBuilder.of(Material.EMERALD)
                .name(Component.text("Xác nhận · "+race.getDisplayName(),NamedTextColor.GREEN,TextDecoration.BOLD))
                .lore(List.of(Component.text(race.homelandLabel(),NamedTextColor.GRAY),
                        Component.text("Nhấn để lưu tộc và chọn giới tính.",NamedTextColor.WHITE),
                        Component.text("Muốn đổi? Chọn lại thẻ phía trên trước khi lưu.",NamedTextColor.YELLOW)))
                .persistentString(key,race.getId()).hideFlags().build());
    }
}
