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

    private static Inventory page(AshenGuiHolder.GuiType type, String name, Component title) {
        var holder = new AshenGuiHolder(type, title != null);
        Inventory inv = Bukkit.createInventory(holder, 54, title != null ? title : Component.text(name, INK, TextDecoration.BOLD));
        holder.setInventory(inv);
        if (title == null) frame(inv);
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

    static void profile(Player player, CharacterData d, CharacterStats stats, ResourceSnapshot pool,
                        com.ashenrealms.rpg.world.TowerPortal.Place place, Optional<EquipmentLabel> weapon, List<String> set) {
        Component title = RoyalUi.ready(player) ? RoyalUi.profile(d,stats,pool,RoyalUi.compact(player),place) : null;
        Inventory inv = profilePage(d,stats,pool,place,weapon,RoyalUi.profileTitle(title,RoyalUi.panel(player)));
        if (title == null && !set.isEmpty()) card(inv, 48, CHAINMAIL_CHESTPLATE, "Bộ trang bị", set.toArray(String[]::new));
        player.openInventory(inv);
        if (title != null)
            player.sendMessage(Component.text("Nhấp phải chân dung để xem trang bị."
                    + (set.isEmpty() ? "" : " Nhấp trái để xem hiệu ứng bộ."), GOLD));
    }

    static Inventory profilePage(CharacterData d, CharacterStats stats, ResourceSnapshot pool,
                                 com.ashenrealms.rpg.world.TowerPortal.Place place, Optional<EquipmentLabel> weapon, Component title) {
        Inventory inv = page(AshenGuiHolder.GuiType.PROFILE, "Hồ sơ nhân vật",title);
        if (title != null) return inv;
        card(inv, 10, PLAYER_HEAD, d.getUsername(), d.hasRace() ? d.getRace().getDisplayName() : "Chưa chọn tộc",
                d.gender() == null ? "Chưa chọn giới tính" : d.gender().label);
        card(inv, 12, BOOK, d.hasPlayerClass() ? d.getPlayerClass().getDisplayName() : "Chưa chọn lớp",
                "Cấp " + d.getLevel(), d.getXp() + " XP");
        card(inv, 14, LADDER, place==null?"Tầng đã lưu · "+d.getCurrentFloor():place.label(),
                place==null?"Chưa xác định vị trí trong tháp":"Vị trí hiện tại");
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
        weapon.ifPresent(label -> inv.setItem(40, profileWeaponIcon(label)));
        card(inv, 49, CLOCK, "Ảnh chụp chỉ số", "Mở lại để cập nhật", "/ashen profile gui");
        card(inv, 50, ARMOR_STAND, "Trang bị", "Nhấn để xem bảy vị trí và các ô khảm");
        return inv;
    }

    static void gear(Player player,CharacterData data,GearSheet sheet) {
        var inv=page(AshenGuiHolder.GuiType.GEAR,"Trang bị • Bảy vị trí",null);
        card(inv,4,ARMOR_STAND,"Trang bị của bạn","Rê chuột để xem chi tiết","Mở lại để cập nhật • /ashen profile gear");
        boolean forge=RoyalUi.forge(player);
        for (var piece:sheet.cards()) {
            var cell=GearCell.valueOf(piece.slot().name());
            if (piece.label()==null) {
                card(inv,cell.index,GRAY_DYE,cell.title+" • Chưa kích hoạt",cell.hint,
                        "/ashen equip"+(piece.slot().isWeapon()?"":" "+piece.slot().name().toLowerCase(Locale.ROOT)));
            } else {
                String key=piece.template().templateId();
                var base=com.ashenrealms.rpg.listeners.PaperAssetResolver.resolveMaterial(
                        piece.template().asset(),cell.material);
                var icon=ForgeIcon.button(base,forge && !RoyalUi.regalia(player),key)
                        .name(Component.text(cell.title+" • ",GOLD).append(piece.label().name()))
                        .lore(piece.label().lore());
                var preview=ForgeIcon.preview(icon);
                if (RoyalUi.regalia(player)) WeaponArt.apply(preview,data.getRace(),data.getPlayerClass(),key,piece.tier());
                inv.setItem(cell.index,preview);
            }
        }
        card(inv,29,SHIELD,"Hiệu ứng bộ",sheet.set().isEmpty()
                ? new String[]{"Chưa có món nào được tính vào bộ."} : sheet.set().toArray(String[]::new));
        card(inv,49,ANVIL,"Lò Rèn","Sửa chữa và khảm Rune • /ashen blacksmith");
        player.openInventory(inv);
    }

    enum GearCell {
        WEAPON(20,IRON_SWORD,"Vũ khí","Cầm vũ khí muốn trang bị"),
        HELMET(13,IRON_HELMET,"Mũ","Đội mũ vào đúng vị trí"),
        CHESTPLATE(22,IRON_CHESTPLATE,"Áo giáp","Mặc áo giáp"),
        LEGGINGS(31,IRON_LEGGINGS,"Quần giáp","Mặc quần giáp"),
        BOOTS(40,IRON_BOOTS,"Giày","Mang giày"),
        RING(24,GOLD_NUGGET,"Nhẫn","Đặt nhẫn ở ô 8 hàng ngay trên hotbar"),
        AMULET(33,HEART_OF_THE_SEA,"Dây chuyền","Đặt dây chuyền ở ô 9 hàng ngay trên hotbar");
        final int index;
        final Material material;
        final String title,hint;
        GearCell(int index,Material material,String title,String hint) {
            this.index=index;
            this.material=material;
            this.title=title;
            this.hint=hint;
        }
    }

    static org.bukkit.inventory.ItemStack profileWeaponIcon(EquipmentLabel label) {
        return ItemBuilder.of(PAPER).icon(org.bukkit.NamespacedKey.minecraft("spyglass"))
                .name(label.name()).lore(label.lore()).hideFlags().build();
    }

    private static void stats(Inventory inv, int slot, Material icon, String title, CharacterStats stats, StatType... types) {
        var lines = new ArrayList<String>();
        lines.add("Gốc  →  Hiệu lực");
        for (StatType t : types) lines.add(t.name() + "   " + number(stats.getBase(t)) + "  →  "
                + number(stats.getFinal(t)) + (t == StatType.CRIT ? "%" : ""));
        // An actual sword contributes its own attack tooltip on the 1.21.4 client.
        // Use a neutral carrier for the profile only, just like the skill cards.
        card(inv, slot, statCarrier(icon), title, lines.toArray(String[]::new));
        if (icon == IRON_SWORD) {
            inv.getItem(slot).editMeta(meta -> meta.setItemModel(SkillArt.model("basic_vanguard")));
        }
    }

    static Material statCarrier(Material icon) {
        return icon == IRON_SWORD ? PAPER : icon;
    }

    static boolean belongs(SkillDefinition skill, String race, String role) {
        return skill.ownerId().equals(skill.ownerType() == SkillDefinition.OwnerType.RACE ? race : role);
    }

    static String purpose(SkillBehaviorId id) {
        return switch (id) {
            case BASIC_VANGUARD -> "Vung kiếm vào nhóm địch trước mặt.";
            case BASIC_ARCANIST -> "Đánh thường bằng phép thuật.";
            case BASIC_RANGER -> "Bắn thường vào mục tiêu.";
            case BASIC_WARDEN -> "Tấn công bằng ánh sáng.";
            case SHIELD_BASH -> "Đánh khiên, gây choáng khi trúng.";
            case HEAVY_STRIKE -> "Giảm DEF, mạnh hơn khi địch choáng.";
            case IRON_WALL -> "Giảm sát thương nhận, khiêu khích quái.";
            case COUNTER_STANCE -> "Vào thế đỡ để phản công.";
            case UNBREAKABLE -> "Tạo khiên và miễn khống chế.";
            case ARCANE_BOLT -> "Phóng đạn bí thuật theo hướng ngắm.";
            case FLAME_BURST -> "Gây sát thương lửa và thiêu đốt.";
            case FROST_NOVA -> "Trói chân và làm chậm mục tiêu.";
            case ARCANE_SHIELD -> "Tạo khiên cho bản thân.";
            case METEOR_FALL -> "Thiên thạch gây choáng gần tâm.";
            case PRECISE_SHOT -> "Bắn mạnh hơn khi địch mắc bẫy.";
            case RAPID_VOLLEY -> "Bắn liên tiếp nhiều mũi tên.";
            case HUNTER_TRAP -> "Đặt bẫy trói chân và đánh dấu địch.";
            case SHADOW_STEP -> "Dịch chuyển ngắn và tăng tốc.";
            case RAIN_OF_ARROWS -> "Mưa tên nhiều đợt làm chậm địch.";
            case HEALING_LIGHT -> "Hồi HP cho mục tiêu hỗ trợ.";
            case SACRED_SHIELD -> "Tạo khiên cho mục tiêu hỗ trợ.";
            case PURIFYING_WAVE -> "Thanh tẩy và đẩy lùi kẻ địch.";
            case GUARDIAN_BOND -> "Liên kết đồng đội. Đi lẻ tăng DEF, RES.";
            case DIVINE_SANCTUARY -> "Hồi HP và giảm sát thương trong vùng.";
            case HUMAN_RESOLVE -> "Tăng sát thương gây ra.";
            case ELVEN_FOCUS -> "Giảm hồi chiêu kỹ năng lớp kế tiếp.";
            case MOUNTAIN_STANCE -> "Giảm sát thương nhận vào.";
            case DRAGON_ROAR -> "Gầm vang, làm chậm kẻ địch.";
            case PREDATOR_INSTINCT -> "Tăng tỉ lệ chí mạng.";
            case VEIL_OF_SHADOW -> "Ẩn mình và để lại dấu vết.";
            case CELESTIAL_BLESSING -> "Tạo khiên cho mình và đồng đội gần.";
        };
    }

    static String timing(SkillDefinition s) {
        if (s.slot() == 1) return "Nhịp gốc  " + number(s.cooldownSec()) + " giây • tùy AGI";
        return "Hồi cơ bản  " + number(s.cooldownSec()) + " giây";
    }

    static void skills(Player player, CharacterData d, SkillCatalog catalog, SkillReadout readout) {
        Inventory inv = page(AshenGuiHolder.GuiType.SKILLS, "Sổ kỹ năng", RoyalUi.ready(player) ? RoyalUi.skillsTitle(RoyalUi.panel(player)) : null);
        String race = d.hasRace() ? d.getRace().getId() : null;
        String role = d.hasPlayerClass() ? d.getPlayerClass().getId() : null;
        card(inv, RoyalUi.bookSlot(player), ENCHANTED_BOOK, role == null ? "Chưa chọn lớp" : d.getPlayerClass().getDisplayName(),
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
            lines.add(purpose(s.behavior()));
            lines.add(readout.cost(s));
            if (s.slot() == 1) lines.add(readout.cadence(s));
            else if (s.cooldownSec() > 0) lines.add(timing(s));
            if (s.behavior() == SkillBehaviorId.ELVEN_FOCUS)
                lines.add("Bắt đầu hồi khi dùng hiệu ứng hoặc hết hạn.");
            if (s.castTimeSec() > 0) lines.add("Chuẩn bị  " + number(s.castTimeSec()) + " giây");
            if (s.durationSec() > 0) lines.add("Duy trì  " + number(s.durationSec()) + " giây");
            if (s.range() > 0) lines.add("Tầm  " + number(s.range()) + " khối");
            if (s.radius() > 0) lines.add("Bán kính  " + number(s.radius()) + " khối");
            card(inv, index, AMETHYST_SHARD, s.slot() + " • " + art.title(), lines.toArray(String[]::new));
            inv.getItem(index).editMeta(meta -> meta.setItemModel(RoyalUi.ready(player) ? org.bukkit.NamespacedKey.fromString("ashen:"+s.id()) : SkillArt.model(s.id())));
        }
        card(inv, 39, CLOCK, "Hồi chiêu", "Xem thời gian thực trên thanh nhanh.", "Chi phí theo cấp khi mở sổ.");
        card(inv, 41, PAPER, "Hồ sơ nhân vật", "/ashen profile gui");
        player.openInventory(inv);
    }
}
