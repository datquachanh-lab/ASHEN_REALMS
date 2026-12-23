package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.Bukkit;
import org.bukkit.boss.BarColor;
import org.bukkit.boss.BarStyle;
import org.bukkit.boss.BossBar;
import org.bukkit.entity.Player;

import java.util.HashMap;
import java.util.Map;

import static com.ashenrealms.rpg.listeners.ValtheraTraining.Progress;

/** Per-life training display. Only the existing training transaction can unlock a class. */
final class TrainingHud {
    record Frame(String title, double progress, BarColor color) {}
    private final Map<Life, BossBar> bars = new HashMap<>();

    static Frame frame(Progress step, boolean safe, boolean bladeReady) {
        if (step == null) return null;
        if (step == Progress.VERIFYING)
            return new Frame("§eValthera 2/2 §f· Đang xác nhận bài tập",1,BarColor.YELLOW);
        if (step == Progress.UNCONFIRMED)
            return new Frame("§cChưa xác nhận §f· Kiểm tra /ashen profile",1,BarColor.RED);
        int done = step == Progress.START ? 0 : 1;
        String prefix = "§6Valthera " + done + "/2 §f· ";
        if (!bladeReady) return new Frame(prefix + "Kiểm tra ô 1 và chỗ trống trong túi",done/2d,BarColor.YELLOW);
        if (safe) return new Frame(prefix + "Ra khỏi vùng an toàn · /ashen hunt",done/2d,BarColor.BLUE);
        String task = switch (step) {
            case START -> "Ô 1 · Đánh trúng quái và né (F)";
            case NEED_BLADE -> "Ô 1 · Nhấp trái đánh trúng quái";
            case NEED_DODGE -> "Ô 1 · Nhấn F để né";
            default -> throw new IllegalArgumentException();
        };
        return new Frame(prefix + task,done/2d,BarColor.GREEN);
    }

    static void paint(BossBar bar, Frame next) {
        if (!next.title().equals(bar.getTitle())) bar.setTitle(next.title());
        if (bar.getColor()!=next.color()) bar.setColor(next.color());
        if (bar.getProgress()!=next.progress()) bar.setProgress(next.progress());
    }

    void update(Life life, Player player, Frame next) {
        if (next == null) {
            retire(life);
            return;
        }
        var bar = bars.computeIfAbsent(life, ignored -> Bukkit.createBossBar("",BarColor.BLUE,BarStyle.SOLID));
        paint(bar,next);
        if (!bar.getPlayers().contains(player)) bar.addPlayer(player);
    }

    void retire(Life life) {
        var bar = bars.remove(life);
        if (bar != null) bar.removeAll();
    }

    void close() {
        bars.values().forEach(BossBar::removeAll);
        bars.clear();
    }
}
