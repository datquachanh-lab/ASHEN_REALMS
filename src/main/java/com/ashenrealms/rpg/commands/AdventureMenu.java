package com.ashenrealms.rpg.commands;

import com.ashenrealms.rpg.character.SelectionResult;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;

import static net.kyori.adventure.text.format.NamedTextColor.*;
import static net.kyori.adventure.text.format.TextDecoration.BOLD;

/** Only static navigation targets. Recheck eligibility in the command at click time. */
final class AdventureMenu {
    private AdventureMenu() {}

    record Access(boolean identity, boolean classes, boolean profile, boolean smith, boolean tower) {}

    private static Component button(String label, String sub) {
        String cmd = "/ashen " + sub;
        return Component.text("[" + label + "]", AQUA)
                .hoverEvent(Component.text(cmd, YELLOW))
                .clickEvent(ClickEvent.runCommand(cmd));
    }

    private static Component row(Component menu, String name, Component... buttons) {
        var out = menu.append(Component.newline()).append(Component.text(name, GOLD));
        for (var button : buttons) out = out.append(Component.space()).append(button);
        return out;
    }

    static Component render(Access access, SelectionResult eligibility, boolean genderMissing, boolean nexus) {
        var menu = Component.text("✦ ASHEN REALMS", GOLD, BOLD);
        Component out = Component.empty().append(menu).append(Component.text("  ·  Nhấn vào mục để mở", GRAY));
        if (eligibility == SelectionResult.CHARACTER_NOT_LOADED)
            return out.append(Component.newline()).append(Component.text("Đang tải nhân vật. Thử lại /ashen sau ít giây.", YELLOW));
        if (eligibility == SelectionResult.RACE_REQUIRED)
            return access.identity() ? row(out, "Bắt đầu", button("Chọn tộc", "race"))
                    : out.append(Component.newline()).append(Component.text("Bạn chưa có quyền chọn tộc.", RED));

        boolean hasClass = eligibility == SelectionResult.ALREADY_SELECTED;
        boolean world = access.profile() && access.tower();
        if (genderMissing && access.identity()) out = row(out, "Ngoại hình", button("Chọn giới tính", "gender"));
        if (eligibility == SelectionResult.SUCCESS && access.classes())
            out = row(out, "Tiếp theo", button("Chọn lớp", "class"));
        else if (eligibility == SelectionResult.TUTORIAL_NOT_COMPLETED && world)
            out = row(out, "Tiếp theo", button("Hướng dẫn tập luyện", "quest"));
        else if (eligibility == SelectionResult.LEVEL_TOO_LOW)
            out = out.append(Component.newline()).append(Component.text(eligibility.getMessage(), YELLOW));
        else if (hasClass && world)
            out = row(out, "Hành trình", nexus ? button("Cổng tiếp theo", "tower next") : button("Dẫn đường", "quest guide"),
                    button("Tháp", "tower"), button("Thần Ấn", "quest relics"));

        if (access.profile()) {
            out = row(out, "Nhân vật", button("Hồ sơ", "profile gui"),
                    !genderMissing && access.identity() ? button("Giới tính", "gender") : Component.empty());
            if (hasClass) out = row(out, "Chiến đấu", button("Kỹ năng", "skills"), button("Trang bị", "profile gear"));
        } else if (!genderMissing && access.identity()) out = row(out, "Ngoại hình", button("Giới tính", "gender"));
        if (hasClass && world) {
            out = row(out, "Săn quái", button("Bãi săn", "hunt"), button("Ví", "hunt wallet"), button("Thưởng", "hunt history"));
            out = row(out, "Đồng hành", button("Tổ đội", "party list"), button("Bang", "guild list"), button("Danh vọng", "reputation"));
        }
        if (hasClass && access.smith()) out = row(out, "Lò rèn", button("Xem giá", "blacksmith cost"));
        if (world) return row(out, "Tra cứu", button("Bản đồ", "map"), button("Danh sách lệnh", "help"));
        return row(out, "Tra cứu", button("Danh sách lệnh", "help"));
    }
}
