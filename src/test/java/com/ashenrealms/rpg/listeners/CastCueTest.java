package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.gui.SkillArt;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class CastCueTest {
    @Test void boundedLocalCues() {
        for (var shape : SkillArt.Shape.values()) for (int i = 0; i < 12; i++) {
            var p = CastCue.point(shape, i);
            assertTrue(Math.hypot(p.side(), p.forward()) < 2.5);
            assertTrue(p.up() > 0 && p.up() < 2);
        }
    }
}
