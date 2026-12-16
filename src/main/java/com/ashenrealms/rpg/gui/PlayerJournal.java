package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.skills.*;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.utils.ItemBuilder;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.*;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.Inventory;
import java.util.*;

import static org.bukkit.Material.*;

/** Read-only snapshots. No real inventory stacks, issuance keys or equipment authority. */
final class PlayerJournal {
    private static final TextColor GOLD = TextColor.color(0xffd477);
    private static final TextColor CREAM = TextColor.color(0xffeac2);
    private static final TextColor INK = TextColor.color(0x49352d);

    static void frame(Inventory inv) {
        for (int i = 0; i < 54; i++) {
            boolean end = i < 9 || i >= 45;
            boolean side = i % 9 == 0 || i % 9 == 8;
            Material pane = end && side ? YELLOW_STAINED_GLASS_PANE
                    : end || side ? BROWN_STAINED_GLASS_PANE : WHITE_STAINED_GLASS_PANE;
            inv.setItem(i, ItemBuilder.of(pane).name(Component.text(" ")).hideFlags().build());
        }
    }

    private static Inventory page(AshenGuiHolder.GuiType type, String name) {
        var holder = new AshenGuiHolder(type);
        Inventory inv = Bukkit.createInventory(holder, 54, Component.text(name, INK, TextDecoration.BOLD));
        holder.setInventory(inv);
        frame(inv);
        return inv;
    }

    private static void card(Inventory inv, int slot, Material icon, String name, String... lines) {
        inv.setItem(slot, ItemBuilder.of(icon).name(Component.text(name, GOLD, TextDecoration.BOLD))
                .lore(Arrays.stream(lines).map(s -> (Component) Component.text(s, CREAM)
                        .decoration(TextDecoration.ITALIC, false)).toList()).hideFlags().build());
    }

    static String number(double value) {
        return java.math.BigDecimal.valueOf(value).setScale(4, java.math.RoundingMode.HALF_UP)
                .stripTrailingZeros().toPlainString().replace('.', ',');
    }

    static int filled(double current, double max) {
        return max <= 0 ? 0 : (int)Math.round(Math.clamp(current / max, 0, 1) * 16);
    }

    static void profile(Player player, CharacterData d, CharacterStats stats, ResourceSnapshot pool) {
        Inventory inv = page(AshenGuiHolder.GuiType.PROFILE, "Hồ sơ nhân vật");
        card(inv, 10, PLAYER_HEAD, d.getUsername(), d.hasRace() ? d.getRace().getDisplayName() : "Chưa chọn tộc",
                d.gender() == null ? "Chưa chọn giới tính" : d.gender().label);
        card(inv, 12, BOOK, d.hasPlayerClass() ? d.getPlayerClass().getDisplayName() : "Chưa chọn lớp",
                "Cấp " + d.getLevel(), d.getXp() + " XP");
        card(inv, 14, LADDER, "Tầng " + d.getCurrentFloor(), "Tiến trình tháp");
        card(inv, 16, GOLD_NUGGET, d.getGold() + " vàng", "/ashen blacksmith");
        for (int i = 19; i <= 25; i++)
            card(inv, i, i == 22 ? WRITABLE_BOOK : BLUE_STAINED_GLASS_PANE,
                    d.isTutorialCompleted() ? "Đã hoàn thành hướng dẫn" : "Đang hướng dẫn",
                    "Xem kỹ năng bằng /ashen skills");
        Material[] icons = {RED_DYE, LAPIS_LAZULI, LIME_DYE, PURPLE_DYE};
        int[] colors = {0xff5555, 0x62adff, 0x91ed64, 0xcd85ff};
        for (ResourceType type : ResourceType.values()) {
            int i = type.ordinal();
            double cur = pool.getCurrent(type), max = pool.getMax(type);
            int n = filled(cur, max);
            TextColor color = TextColor.color(colors[i]);
            var bar = Component.text("|".repeat(n), color).append(Component.text("|".repeat(16-n), NamedTextColor.DARK_GRAY));
            inv.setItem(28 + i * 2, ItemBuilder.of(icons[i]).name(Component.text(type.name(), color, TextDecoration.BOLD))
                    .lore(List.of(bar, Component.text(number(cur) + " / " + number(max), CREAM))).hideFlags().build());
        }
        stats(inv, 38, IRON_SWORD, "Chỉ số cơ bản", stats, StatType.STR, StatType.INT, StatType.VIT, StatType.AGI, StatType.DEX);
        stats(inv, 42, SHIELD, "Phòng thủ & chí mạng", stats, StatType.WIS, StatType.DEF, StatType.CRIT, StatType.RES);
        card(inv, 49, CLOCK, "Ảnh chụp chỉ số", "Mở lại để cập nhật", "/ashen profile gui");
        player.openInventory(inv);
    }

    private static void stats(Inventory inv, int slot, Material icon, String title, CharacterStats stats, StatType... types) {
        var lines = new ArrayList<String>();
        lines.add("Gốc  →  Hiệu lực");
        for (StatType t : types) lines.add(t.name() + "   " + number(stats.getBase(t)) + "  →  "
                + number(stats.getFinal(t)) + (t == StatType.CRIT ? "%" : ""));
        card(inv, slot, icon, title, lines.toArray(String[]::new));
    }

    static boolean belongs(SkillDefinition skill, String race, String role) {
        return skill.ownerId().equals(skill.ownerType() == SkillDefinition.OwnerType.RACE ? race : role);
    }

    static void skills(Player player, CharacterData d, SkillCatalog catalog) {
        Inventory inv = page(AshenGuiHolder.GuiType.SKILLS, "Sổ kỹ năng");
        String race = d.hasRace() ? d.getRace().getId() : null;
        String role = d.hasPlayerClass() ? d.getPlayerClass().getId() : null;
        card(inv, 13, ENCHANTED_BOOK, role == null ? "Chưa chọn lớp" : d.getPlayerClass().getDisplayName(),
                race == null ? "Chưa chọn tộc" : d.getRace().getDisplayName(), "Ô 1 • Đánh thường   |   Ô 6 • Chủng tộc",
                "Ô 2–5 • Kỹ năng lớp   |   Ô 7 • Tuyệt kỹ");
        for (int i = 1; i <= 7; i++) card(inv, 18+i, GRAY_DYE, "Ô " + i, i == 6 ? "/ashen race" : "/ashen class");
        for (var s : catalog.definitions()) {
            if (!belongs(s, race, role)) continue;
            SkillArt art = SkillArt.of(s.id());
            if (art == null) continue;
            int index = 18 + s.slot();
            List<String> lines = new ArrayList<>();
            lines.add(s.slot() == 1 ? "Chuột trái • Đánh thường" : "Chuột phải • " +
                    (s.ultimate() ? "Tuyệt kỹ" : s.slot() == 6 ? "Chủng tộc" : "Kỹ năng lớp"));
            if (s.resource() != SkillDefinition.Resource.NONE) lines.add("Chi phí gốc  " + number(s.baseCost()) + " " + s.resource());
            if (s.cooldownSec() > 0) lines.add("Hồi cơ bản  " + number(s.cooldownSec()) + " giây");
            if (s.castTimeSec() > 0) lines.add("Chuẩn bị  " + number(s.castTimeSec()) + " giây");
            if (s.durationSec() > 0) lines.add("Duy trì  " + number(s.durationSec()) + " giây");
            if (s.range() > 0) lines.add("Tầm  " + number(s.range()) + " khối");
            if (s.radius() > 0) lines.add("Bán kính  " + number(s.radius()) + " khối");
            card(inv, index, AMETHYST_SHARD, s.slot() + " • " + art.title(), lines.toArray(String[]::new));
            inv.getItem(index).editMeta(meta -> meta.setItemModel(SkillArt.model(s.id())));
        }
        card(inv, 39, CLOCK, "Hồi chiêu", "Xem thời gian thực trên thanh nhanh.", "Chi phí trong sổ là giá trị cơ bản.");
        card(inv, 41, PAPER, "Hồ sơ nhân vật", "/ashen profile gui");
        player.openInventory(inv);
    }
}
