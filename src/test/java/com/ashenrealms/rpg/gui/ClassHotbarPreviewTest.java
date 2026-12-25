package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.config.SkillConfigLoader;
import com.ashenrealms.rpg.listeners.SkillHotbar;
import com.ashenrealms.rpg.race.Race;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.TextComponent;
import org.bukkit.configuration.file.YamlConfiguration;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import java.util.stream.Stream;

import static org.junit.jupiter.api.Assertions.*;

class ClassHotbarPreviewTest {
    private static SkillHotbar bar;

    @BeforeAll
    static void loadBindings() throws Exception {
        try (var stream = ClassHotbarPreviewTest.class.getResourceAsStream("/config/skills.yml")) {
            assertNotNull(stream);
            var yaml = new YamlConfiguration();
            yaml.load(new InputStreamReader(stream, StandardCharsets.UTF_8));
            bar = new SkillHotbar(SkillConfigLoader.load(yaml));
        }
    }

    static Stream<Arguments> roster() {
        return Arrays.stream(Race.values()).flatMap(race ->
                Arrays.stream(PlayerClass.values()).map(role -> Arguments.of(race, role)));
    }

    @ParameterizedTest
    @MethodSource("roster")
    void classCardMatchesRealBindings(Race race, PlayerClass role) {
        var prices = List.<Component>of(Component.text("Rèn"), Component.text("Vàng"));
        var card = ClassSelectionGui.description(role, race, prices);
        var text = card.stream().map(line -> ((TextComponent) line).content()).toList();
        assertEquals(15, card.size());
        assertEquals(prices, card.subList(5, 7));
        assertTrue(text.get(7).contains("Ô 1 chuột trái"));
        assertTrue(text.get(7).contains("Ô 2–7 chuột phải"));
        assertEquals("Nhấn để chọn " + role.getDisplayName(), text.getLast());
        var owner = UUID.randomUUID();
        var issuance = UUID.randomUUID();
        for (int slot = 1; slot <= 7; slot++) {
            var binding = bar.binding(owner, issuance, race.getId(), role.getId(), slot - 1);
            assertNotNull(binding);
            if (slot == 1) {
                assertEquals("basic_" + role.getId(), binding.skill());
                continue;
            }
            String line = text.get(slot + 6);
            assertTrue(line.startsWith(slot + " • "));
            assertEquals(slot == 6, line.endsWith(" (tộc)"));
            assertEquals(slot == 7, line.contains("Ultimate: "));
            String name = line.substring(4).replace("Ultimate: ", "").replace(" (tộc)", "");
            assertEquals(binding.skill(), name.toLowerCase(Locale.ROOT).replace(' ', '_'));
        }
        var hidden = ClassSelectionGui.description(role, race, List.of());
        assertEquals(card.stream().filter(line -> !prices.contains(line)).toList(), hidden);
    }

    @Test
    void unboundMenuDoesNotGuessHuman() {
        var card = ClassSelectionGui.description(PlayerClass.WARDEN, null, List.of());
        assertEquals("6 • Kỹ năng tộc", ((TextComponent) card.get(10)).content());
    }
}
