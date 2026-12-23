package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterGender;
import com.ashenrealms.rpg.character.IdentitySnapshot;
import com.ashenrealms.rpg.world.TowerPortal;
import net.kyori.adventure.text.Component;
import static net.kyori.adventure.text.format.NamedTextColor.AQUA;

/** Only offer read or menu actions. All commands recheck the live session and permissions. */
public final class JourneyNotice {
    private JourneyNotice() {}

    static boolean firstChoice(IdentitySnapshot before, IdentitySnapshot after, CharacterGender selected) {
        return before != null && after != null && before.gender() == null && selected != null
                && after.gender() == selected && before.id().equals(after.id())
                && before.epoch() == after.epoch() && before.generation() == after.generation()
                && before.race() == after.race() && after.playerClass() == null
                && after.revision() > before.revision();
    }

    public static Component gender(IdentitySnapshot before, IdentitySnapshot after, CharacterGender selected,
                                    boolean profile, String trainingHint) {
        Component message = ChatNotice.DONE.heading("Đã chọn giới tính " + selected.label + ".");
        if (!profile || !firstChoice(before, after, selected) || trainingHint == null || trainingHint.isBlank())
            return message;
        return message.append(Component.newline()).append(ChatNotice.QUEST.heading(trainingHint))
                .append(Component.newline()).append(ChatNotice.action("Xem hồ sơ", "/ashen profile", false));
    }

    static Component trained(boolean canSelect) {
        var message = ChatNotice.QUEST.heading("Đã hoàn thành hướng dẫn Valthera.");
        return canSelect ? message.append(Component.space()).append(ChatNotice.action("Chọn lớp", "/ashen class", false))
                .append(Component.text(" /ashen class", AQUA)) : message;
    }

    public static Component afterClass(String world) {
        if (TowerPortal.HUB.equals(world))
            return ChatNotice.QUEST.heading("Tìm cổng Valthera, sau đó dùng /ashen quest tại Dawnwatch.")
                    .append(Component.newline()).append(ChatNotice.action("Tìm cổng", "/ashen tower 1", false))
                    .append(Component.text(" /ashen tower 1", AQUA));
        if (world != null && TowerPortal.FLOORS.contains(world))
            return ChatNotice.QUEST.heading("Ra khỏi giao tranh để tìm người giao nhiệm vụ.")
                    .append(Component.newline()).append(ChatNotice.action("Xem nhiệm vụ", "/ashen quest", false))
                    .append(Component.text(" /ashen quest", AQUA));
        return null;
    }
}
