package com.ashenrealms.rpg.listeners;

import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

class CooldownHudTest {
    private static final String BASE = "HP 447/705 | MP 102/104 | STA 120/126 | POISE 127/184";
    private static final String COMPACT = "HP447/705 MP102/104 STA120/126 POISE127/184";

    private static String visible(String line, boolean background) {
        return PlainTextComponentSerializer.plainText().serialize(ActionBarPublisher.palette(line, background));
    }

    @Test void preservesIdleCastingAndPriorityAlerts() {
        for (String line : new String[]{"", BASE, BASE+" | CAST slash 0.5s", BASE+" | COMBAT 5.0s"}) {
            assertEquals(line, visible(line, true));
        }
        assertEquals(BASE+" | CD 0.9s", visible(BASE+" | CD 0.9s", false));
    }

    @Test void preservesEveryValueAndPoolColor() {
        String line = BASE+" | CD 0.9s";
        assertEquals(COMPACT+" CD 0.9s", visible(line, true));
        var parts = ActionBarPublisher.palette(line, true).children();
        int[] colors = {0xff6861, 0x66baff, 0xa1e969, 0xde9eff, 0xffd77b};
        for (int i=0; i<colors.length; i++) assertEquals(colors[i], parts.get(2*i).color().value());
    }

    @Test void keepsShieldCombatAndAllBuffs() {
        String line = BASE.replace("447/705", "447/705 (+35)")+
                " | COMBAT 5.0s | CD 0.9s | FOCUS | RES x2 | GRC x1 | VOW | WALL | UNBRK | VEIL | CNTR";
        assertEquals(COMPACT.replace("447/705", "447/705 (+35)")+
                " COMBAT 5.0s CD 0.9s FOCUS RES x2 GRC x1 VOW WALL UNBRK VEIL CNTR", visible(line,true));
    }

    @Test void stackCountersKeepSpacingAcrossCooldownExpiryAndRestoreIdle() {
        for (String stack : new String[]{"RES x1", "GRC x2", "RES x3 | GRC x1"}) {
            String shown = stack.replace(" | ", " ");
            assertEquals(COMPACT+" CD 0.9s "+shown, visible(BASE+" | CD 0.9s | "+stack, true));
            assertEquals(COMPACT+" "+shown, visible(BASE+" | "+stack, true));
            assertEquals(BASE+" | "+stack, visible(BASE+" | "+stack, false));
            assertEquals(BASE, visible(BASE, true));
        }
    }
}
