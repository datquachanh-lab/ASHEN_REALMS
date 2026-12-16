package com.ashenrealms.rpg.hud;

import com.ashenrealms.rpg.combat.CombatLife;
import com.ashenrealms.rpg.resources.ResourceType;

public final class ActionBarFormatter {
    private ActionBarFormatter() {}

    public static HudRenderedKey format(HudPlayerSnapshot snapshot) {
        return format(snapshot, false);
    }

    public static HudRenderedKey format(HudPlayerSnapshot snapshot, boolean readingChat) {
        var out = new StringBuilder(112);
        var resources = snapshot.resources().snapshot();
        for (ResourceType pool : ResourceType.values()) {
            if (!out.isEmpty()) out.append(" | ");
            out.append(pool.name()).append(' ').append(Math.round(resources.getCurrent(pool)))
                    .append('/').append(Math.round(resources.getMax(pool)));
            if (pool == ResourceType.HP && snapshot.combat().shieldTotal() > 0)
                out.append(" (+").append(Math.round(snapshot.combat().shieldTotal())).append(')');
        }
        int poolsOnly = out.length();
        appendStatus(out, snapshot.combat());
        var cd = snapshot.cooldown();
        if (!cd.castingSkillId().isEmpty()) {
            out.append(" | CAST ").append(cd.castingSkillId()).append(' ');
            seconds(out, cd.castDurationNanos() - cd.castElapsedNanos());
        } else if (cd.activeSkillRemainingNanos() > 0) {
            seconds(out.append(" | CD "), cd.activeSkillRemainingNanos());
        }
        if (cd.focusReady()) out.append(" | FOCUS");
        var buffs = snapshot.buffs();
        if (buffs.resolveStacks() > 0) out.append(" | RES x").append(buffs.resolveStacks());
        if (buffs.graceStacks() > 0) out.append(" | GRC x").append(buffs.graceStacks());
        if (buffs.vowRemainingNanos() > 0) out.append(" | VOW");
        if (buffs.wallRemainingNanos() > 0) out.append(" | WALL");
        if (buffs.unbreakableRemainingNanos() > 0) out.append(" | UNBRK");
        if (buffs.veilRemainingNanos() > 0) out.append(" | VEIL");
        if (buffs.counterRemainingNanos() > 0) out.append(" | CNTR");
        // Never hide combat, casting, shields, cooldowns or an active buff.
        if (readingChat && out.length() == poolsOnly && snapshot.combat().shieldTotal() <= 0)
            return new HudRenderedKey("");
        return new HudRenderedKey(out.toString());
    }

    private static void appendStatus(StringBuilder out, CombatLife.Status status) {
        if (status.staggerRemainingNanos() > 0) seconds(out.append(" | STAGGER "), status.staggerRemainingNanos());
        else if (status.stunRemainingNanos() > 0) seconds(out.append(" | STUN "), status.stunRemainingNanos());
        else if (status.rootRemainingNanos() > 0) seconds(out.append(" | ROOT "), status.rootRemainingNanos());
        else if (status.slowRemainingNanos() > 0) seconds(out.append(" | SLOW "), status.slowRemainingNanos());
        else if (status.combatTagRemainingNanos() > 0) seconds(out.append(" | COMBAT "), status.combatTagRemainingNanos());
        else if (status.graceRemainingNanos() > 0) seconds(out.append(" | GRACE "), status.graceRemainingNanos());
        else if (status.iframeRemainingNanos() > 0) seconds(out.append(" | IFRAME "), status.iframeRemainingNanos());
    }

    private static void seconds(StringBuilder out, long nanos) {
        long tenths = Math.round(nanos / 100_000_000.0);
        out.append(tenths / 10).append('.').append(tenths % 10).append('s');
    }
}
