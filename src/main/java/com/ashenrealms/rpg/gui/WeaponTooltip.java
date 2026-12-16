package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.stats.StatType;
import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.TextComponent;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextColor;
import net.kyori.adventure.text.format.TextDecoration;

/** Display only. No stat calculation, ownership or combat decisions are based on lore. */
public final class WeaponTooltip {
    private WeaponTooltip() {}

    static List<Component> baseStats(ItemTemplate template, Tier tier, Rarity rarity) {
        var lines = new ArrayList<Component>();
        if (template.slot().isWeapon()) {
            double power = template.scaledWeaponPower(tier, rarity);
            lines.add(Component.text("Sức mạnh vũ khí: " + number(power), EquipmentLabel.GOLD));
        }
        var stats = new java.util.StringJoiner(" • ");
        template.scaledStats(tier, rarity).forEach((type, value) -> {
            if (value != 0) stats.add(type.name() + " " + (value > 0 ? "+" : "")
                    + number(value) + (type == StatType.CRIT ? "%" : ""));
        });
        if (stats.length() > 0) lines.add(Component.text("Gốc: " + stats, NamedTextColor.AQUA));
        return List.copyOf(lines);
    }

    /** Template-only comparison, before any rune, set or character modifiers. */
    static List<Component> compareTiers(ItemTemplate template, Tier from, Tier to, Rarity rarity) {
        if (from.next().orElse(null) != to || to == null) throw new IllegalArgumentException("Expected next tier");
        var rows = new ArrayList<Component>();
        if (template.slot().isWeapon()) {
            rows.add(comparison("Sức mạnh vũ khí", template.scaledWeaponPower(from, rarity),
                    template.scaledWeaponPower(to, rarity), ""));
        }
        var target = template.scaledStats(to, rarity);
        template.scaledStats(from, rarity).forEach((stat, value) -> {
            if (value != 0) rows.add(comparison(stat.name(), value, target.get(stat),
                    stat == StatType.CRIT ? "%" : ""));
        });
        return List.copyOf(rows);
    }

    private static Component comparison(String label, double before, double after, String unit) {
        var color = after > before ? NamedTextColor.GREEN :
                after < before ? NamedTextColor.RED : NamedTextColor.WHITE;
        return line(label + ": ", NamedTextColor.AQUA)
                .append(Component.text(number(before) + unit, NamedTextColor.WHITE))
                .append(Component.text(" → ", NamedTextColor.GRAY))
                .append(Component.text(number(after) + unit, color));
    }

    private static String number(double value) {
        return java.math.BigDecimal.valueOf(value).setScale(2, java.math.RoundingMode.HALF_UP)
                .stripTrailingZeros().toPlainString().replace('.', ',');
    }

    private static Component line(String text, TextColor color) {
        return Component.text(text, color).decoration(TextDecoration.ITALIC, false);
    }

    private static final Component FOOT = line("Cầm tay chính • /ashen equip", NamedTextColor.GRAY);
    private static final Component BROKEN = line("Đã hỏng • Cần sửa tại Lò Rèn", NamedTextColor.RED);

    static EquipmentLabel crafted(ItemTemplate t, Rarity rarity) {
        return card(t, Tier.T1, rarity, DurabilityState.full(t.baseMaxDurability()), SocketState.EMPTY);
    }

    static EquipmentLabel of(ItemTemplate t, ItemInstance item) {
        return of(t, item, null);
    }

    static EquipmentLabel of(ItemTemplate t, ItemInstance item, ItemRegistry registry) {
        if (!t.templateId().equals(item.templateId())) throw new IllegalArgumentException("Wrong template");
        var base = card(t, item.tier(), item.rarity(), item.durability(), item.sockets());
        var runes = item.sockets().socketedRunes();
        if (registry == null || item.isBroken() || runes.isEmpty() || base.lore().size() + runes.size() > 256)
            return base;
        var lines = new ArrayList<>(base.lore());
        var footer = lines.removeLast();
        for (int i = 0; i < runes.size(); i++) {
            var bonus = EquipmentStatProvider.resolveRune(registry, runes.get(i), item.rarity());
            String label = "◇ " + (i + 1) + " ";
            if (bonus.isEmpty()) {
                lines.add(line(label + "Chưa xác định", NamedTextColor.GRAY));
                continue;
            }
            var rune = bonus.get();
            lines.add(line(label + rune.definition().runeType().name() + " Lv." + rune.level()
                    + " · " + runeValues(rune), NamedTextColor.LIGHT_PURPLE));
        }
        lines.add(footer);
        return new EquipmentLabel(base.name(), List.copyOf(lines));
    }

    /** Read-only snapshot for the player's own profile. Never use a hypothetical loadout. */
    public static Optional<EquipmentLabel> profile(EquipmentManager gear, UUID owner, long life, long epoch,
                                                   WeaponCustody proof) {
        if (proof == null || epoch <= 0 || life <= 0 || !owner.equals(proof.owner())
                || proof.life()!=life || proof.epoch()!=epoch) return Optional.empty();
        var item = gear.forAttack(owner,epoch).weapon().orElse(null);
        if (item == null || item.isBroken() || !proof.matches(item,epoch,1)) return Optional.empty();
        var template = gear.getRegistry().findTemplate(item.templateId()).orElse(null);
        if (template == null || !template.slot().isWeapon()) return Optional.empty();
        var base = of(template,item,gear.getRegistry());
        var lines = new ArrayList<>(base.lore());
        lines.set(lines.size()-1,line("Đang trang bị • Khi mở hồ sơ",NamedTextColor.GREEN));
        return Optional.of(new EquipmentLabel(base.name(),List.copyOf(lines)));
    }

    public static Component profileLine(EquipmentLabel weapon) {
        Component tip = Component.join(net.kyori.adventure.text.JoinConfiguration.newlines(),weapon.lore());
        return Component.text("Vũ khí • ",NamedTextColor.GRAY)
                .append(weapon.name()).append(Component.text("  [Xem chỉ số]",NamedTextColor.AQUA))
                .hoverEvent(net.kyori.adventure.text.event.HoverEvent.showText(
                        weapon.name().appendNewline().append(tip)));
    }

    static String runeValues(EquipmentStatProvider.RuneBonus rune) {
        var values = new StringJoiner(" • ");
        for (var type : rune.definition().statBonuses().keySet()) {
            double value = rune.value(type);
            if (value != 0) values.add(type.name() + " " + (value > 0 ? "+" : "")
                    + number(value) + (type == StatType.CRIT ? "%" : ""));
        }
        return values.length() == 0 ? "—" : values.toString();
    }

    private static String category(ItemTemplate t) {
        return switch (t.slot()) {
            case WEAPON -> t.weaponType().getDisplayName();
            case HELMET -> "Mũ";
            case CHESTPLATE -> "Áo giáp";
            case LEGGINGS -> "Quần giáp";
            case BOOTS -> "Giày";
            case RING -> "Nhẫn";
            case AMULET -> "Dây chuyền";
        };
    }

    static String accessoryPosition(EquipmentSlot slot) {
        return switch (slot) {
            case RING -> "Nhẫn ở ô 8 hàng ngay trên hotbar";
            case AMULET -> "Dây chuyền ở ô 9 hàng ngay trên hotbar";
            default -> throw new IllegalArgumentException("Not an accessory");
        };
    }

    private static Component instruction(EquipmentSlot slot) {
        if (slot.isWeapon()) return FOOT;
        if (slot.isAccessory()) return line(accessoryPosition(slot) + " • /ashen equip "
                + slot.name().toLowerCase(Locale.ROOT), NamedTextColor.GRAY);
        return line("Mặc rồi dùng /ashen equip " + slot.name().toLowerCase(Locale.ROOT), NamedTextColor.GRAY);
    }

    private static EquipmentLabel card(ItemTemplate t, Tier tier, Rarity rarity, DurabilityState wear, SocketState sockets) {
        var basic = EquipmentLabel.of(t, tier, rarity);
        var lines = new ArrayList<Component>();
        lines.add(basic.lore().getFirst());
        lines.add(line("◆ " + category(t) + " • " +
                BlacksmithGui.equipmentRestriction(t, null), TextColor.color(0xF4CE88)));
        for (var stat : baseStats(t, tier, rarity))
            lines.add(stat.decoration(TextDecoration.ITALIC, false));
        lines.add(line("Độ bền RPG: " + wear.current() + "/" + wear.max(),
                wear.isBroken() ? NamedTextColor.RED : NamedTextColor.WHITE));
        lines.add(line("Rune: " + sockets.socketedRunes().size() + "/" + sockets.unlockedSockets()
                + " • Ô hỏng: " + sockets.brokenSockets(), NamedTextColor.LIGHT_PURPLE));
        lines.add(wear.isBroken() ? BROKEN : instruction(t.slot()));
        return new EquipmentLabel(basic.name(), List.copyOf(lines));
    }

    private static boolean socketLine(Component component, int index) {
        if (!(component instanceof TextComponent text)) return false;
        String start = "◇ " + index + " ";
        if (component.equals(line(start + "Chưa xác định", NamedTextColor.GRAY))) return true;
        String stat = "[A-Z_]+ [+-][0-9]+(?:,[0-9]+)?%?";
        return text.content().matches(start + "[A-Z_]+ Lv[.][0-9]+ · (?:—|" + stat + "(?: • " + stat + ")*)")
                && component.equals(line(text.content(), NamedTextColor.LIGHT_PURPLE));
    }

    // Only the original two lines or a complete Core card may be replaced. Keep extra lore verbatim.
    private static int prefix(List<Component> lore, ItemTemplate t, Rarity rarity) {
        if (lore.size() < 2) return 0;
        for (Tier tier : Tier.values()) {
            var legacy = EquipmentLabel.of(t, tier, rarity).lore();
            if (!legacy.getFirst().equals(lore.getFirst())) continue;
            if (legacy.get(1).equals(lore.get(1))) return 2;
            var fixed = card(t, tier, rarity, DurabilityState.full(t.baseMaxDurability()), SocketState.EMPTY).lore();
            int n = fixed.size();
            if (lore.size() < n || !lore.subList(0,n-3).equals(fixed.subList(0,n-3))) return 0;
            int end = n - 1;
            while (end < lore.size() && socketLine(lore.get(end), end - n + 2)) end++;
            if (end >= lore.size()) return 0;
            boolean broken = BROKEN.equals(lore.get(end));
            if (!broken && !instruction(t.slot()).equals(lore.get(end))) return 0;
            if (!(lore.get(n-3) instanceof TextComponent hp) || !hp.content().matches("Độ bền RPG: [0-9]+/[0-9]+")
                    || !hp.equals(line(hp.content(), broken ? NamedTextColor.RED : NamedTextColor.WHITE))) return 0;
            if (!(lore.get(n-2) instanceof TextComponent rune) || !rune.content().matches("Rune: [0-9]+/[0-9]+ • Ô hỏng: [0-9]+")
                    || !rune.equals(line(rune.content(), NamedTextColor.LIGHT_PURPLE))) return 0;
            if (end > n - 1 && (broken || !rune.content().startsWith("Rune: " + (end - n + 1) + "/"))) return 0;
            return end + 1;
        }
        return 0;
    }

    public static Optional<EquipmentLabel> refresh(EquipmentLabel old, ItemTemplate t, ItemInstance item,
                                                    WeaponCustody live, long epoch) {
        return refresh(old, t, item, live, epoch, null);
    }

    public static Optional<EquipmentLabel> refresh(EquipmentLabel old, ItemTemplate t, ItemInstance item,
                                                    WeaponCustody live, long epoch, ItemRegistry registry) {
        if (!t.slot().isWeapon() || !live.matches(item,epoch,1) || !t.templateId().equals(item.templateId()))
            return Optional.empty();
        return merge(old, t, item, registry, old.update(t,item,live,epoch));
    }

    public static Optional<EquipmentLabel> refreshArmor(EquipmentLabel old, ItemTemplate t, ItemInstance item,
                                                         WeaponCustody live, long epoch, ItemRegistry registry) {
        if (!EquipmentLabel.matchesArmor(t,item,live,epoch)) return Optional.empty();
        return merge(old, t, item, registry, old.updateArmor(t,item,live,epoch));
    }

    private static Optional<EquipmentLabel> merge(EquipmentLabel old, ItemTemplate t, ItemInstance item,
                                                   ItemRegistry registry, Optional<EquipmentLabel> updated) {
        var target = of(t,item,registry);
        if (old.lore().equals(target.lore())) return updated;
        int count = prefix(old.lore(),t,item.rarity());
        if (count == 0) return updated;
        var lines = new ArrayList<>(target.lore());
        lines.addAll(old.lore().subList(count,old.lore().size()));
        if (lines.size() > 256) return updated;
        var result = new EquipmentLabel(updated.orElse(old).name(),List.copyOf(lines));
        return result.equals(old) ? Optional.empty() : Optional.of(result);
    }
}
