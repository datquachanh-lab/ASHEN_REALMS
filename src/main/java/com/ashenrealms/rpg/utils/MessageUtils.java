package com.ashenrealms.rpg.utils;

import com.ashenrealms.rpg.character.BasicStats;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.resources.ResourceSnapshot;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.StatType;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextDecoration;

import java.util.ArrayList;
import java.util.List;

/**
 * Formatting helpers for player chat messages and character profile views.
 */
public final class MessageUtils {

    private MessageUtils() {
    }

    public static Component prefix() {
        return Component.text("[", NamedTextColor.DARK_GRAY)
                .append(Component.text("AshenRPG", NamedTextColor.GOLD, TextDecoration.BOLD))
                .append(Component.text("] ", NamedTextColor.DARK_GRAY));
    }

    public static Component info(String message) {
        return prefix().append(Component.text(message, NamedTextColor.GRAY));
    }

    public static Component success(String message) {
        return prefix().append(Component.text(message, NamedTextColor.GREEN));
    }

    public static Component warn(String message) {
        return prefix().append(Component.text(message, NamedTextColor.YELLOW));
    }

    public static Component error(String message) {
        return prefix().append(Component.text(message, NamedTextColor.RED));
    }

    /**
     * Produces plain-text profile lines for both chat rendering and deterministic unit testing.
     */
    public static List<String> buildProfileLines(CharacterData data, BasicStats stats) {
        String raceDisplay = data.hasRace() ? data.getRace().getDisplayName() : "Chưa chọn";
        String classDisplay = data.hasPlayerClass()
                ? data.getPlayerClass().getDisplayName() + " (" + data.getPlayerClass().getArchetype() + ")"
                : "Chưa chọn";
        String tutorialDisplay = data.isTutorialCompleted() ? "Đã hoàn thành" : "Chưa hoàn thành";

        List<String> lines = new ArrayList<>();
        lines.add("=== HỒ SƠ NHÂN VẬT: " + data.getUsername() + " ===");
        lines.add("UUID: " + data.getUuid());
        lines.add("Chủng tộc (Race): " + raceDisplay);
        lines.add("Class: " + classDisplay);
        lines.add("Cấp độ (Level): " + data.getLevel() + " | XP: " + data.getXp());
        lines.add("Tầng hiện tại: Tầng " + data.getCurrentFloor() + " | Gold: " + data.getGold());
        lines.add("Hướng dẫn Tầng 1: " + tutorialDisplay);
        lines.add("Tài nguyên: HP " + stats.maxHp() + " | MP " + stats.maxMp()
                + " | STA " + stats.maxSta() + " | Poise " + stats.poise());
        lines.add("Chỉ số cơ bản: STR " + stats.str() + " | INT " + stats.intel()
                + " | VIT " + stats.vit() + " | AGI " + stats.agi() + " | DEX " + stats.dex());
        lines.add("Phòng thủ & Chí mạng: WIS " + stats.wis() + " | DEF " + stats.def()
                + " | CRIT " + stats.crit() + "% | RES " + stats.res());
        return lines;
    }

    /**
     * Produces plain-text profile lines using Milestone 2.1 {@link CharacterStats} and {@link ResourceSnapshot}.
     */
    public static List<String> buildProfileLines(
            CharacterData data,
            CharacterStats stats,
            ResourceSnapshot resources
    ) {
        String raceDisplay = data.hasRace() ? data.getRace().getDisplayName() : "Chưa chọn";
        String classDisplay = data.hasPlayerClass()
                ? data.getPlayerClass().getDisplayName() + " (" + data.getPlayerClass().getArchetype() + ")"
                : "Chưa chọn";
        String tutorialDisplay = data.isTutorialCompleted() ? "Đã hoàn thành" : "Chưa hoàn thành";

        int maxHp = stats.getMaxResourceRounded(ResourceType.HP);
        int maxMp = stats.getMaxResourceRounded(ResourceType.MP);
        int maxSta = stats.getMaxResourceRounded(ResourceType.STA);
        int maxPoise = stats.getMaxResourceRounded(ResourceType.POISE);

        int curHp = resources != null ? resources.getCurrentRounded(ResourceType.HP) : maxHp;
        int curMp = resources != null ? resources.getCurrentRounded(ResourceType.MP) : maxMp;
        int curSta = resources != null ? resources.getCurrentRounded(ResourceType.STA) : maxSta;
        int curPoise = resources != null ? resources.getCurrentRounded(ResourceType.POISE) : maxPoise;

        List<String> lines = new ArrayList<>();
        lines.add("=== HỒ SƠ NHÂN VẬT: " + data.getUsername() + " ===");
        lines.add("UUID: " + data.getUuid());
        lines.add("Chủng tộc (Race): " + raceDisplay);
        lines.add("Class: " + classDisplay);
        lines.add("Cấp độ (Level): " + data.getLevel() + " | XP: " + data.getXp());
        lines.add("Tầng hiện tại: Tầng " + data.getCurrentFloor() + " | Gold: " + data.getGold());
        lines.add("Hướng dẫn Tầng 1: " + tutorialDisplay);
        lines.add("Tài nguyên: HP " + curHp + "/" + maxHp
                + " | MP " + curMp + "/" + maxMp
                + " | STA " + curSta + "/" + maxSta
                + " | Poise " + curPoise + "/" + maxPoise);
        lines.add("Chỉ số cơ bản: STR " + stats.getFinalRounded(StatType.STR)
                + " | INT " + stats.getFinalRounded(StatType.INT)
                + " | VIT " + stats.getFinalRounded(StatType.VIT)
                + " | AGI " + stats.getFinalRounded(StatType.AGI)
                + " | DEX " + stats.getFinalRounded(StatType.DEX));
        lines.add("Phòng thủ & Chí mạng: WIS " + stats.getFinalRounded(StatType.WIS)
                + " | DEF " + stats.getFinalRounded(StatType.DEF)
                + " | CRIT " + stats.getFinalRounded(StatType.CRIT) + "%"
                + " | RES " + stats.getFinalRounded(StatType.RES));
        return lines;
    }

    /**
     * Converts {@link #buildProfileLines(CharacterData, BasicStats)} into styled Adventure components.
     */
    public static List<Component> buildProfileComponents(CharacterData data, BasicStats stats) {
        return toProfileComponents(buildProfileLines(data, stats));
    }

    /**
     * Converts {@link #buildProfileLines(CharacterData, CharacterStats, ResourceSnapshot)} into styled Adventure components.
     */
    public static List<Component> buildProfileComponents(
            CharacterData data,
            CharacterStats stats,
            ResourceSnapshot resources
    ) {
        return toProfileComponents(buildProfileLines(data, stats, resources));
    }

    private static List<Component> toProfileComponents(List<String> rawLines) {
        List<Component> components = new ArrayList<>(rawLines.size());
        for (int i = 0; i < rawLines.size(); i++) {
            NamedTextColor color = (i == 0) ? NamedTextColor.GOLD : NamedTextColor.AQUA;
            Component line = Component.text(rawLines.get(i), color);
            if (i == 0) {
                line = line.decorate(TextDecoration.BOLD);
            }
            components.add(line);
        }
        return components;
    }
}
