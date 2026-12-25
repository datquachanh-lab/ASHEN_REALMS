package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.config.SkillConfigLoader;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.skills.SkillBehaviorId;
import org.bukkit.NamespacedKey;
import org.bukkit.configuration.file.YamlConfiguration;
import org.junit.jupiter.api.Test;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

class SkillIconTest {
    private final UUID player = UUID.randomUUID();
    private final UUID issuance = UUID.randomUUID();

    @Test
    void distinctModelsAcrossEveryRealLoadout() throws Exception {
        var yaml = new YamlConfiguration();
        try (var stream = getClass().getResourceAsStream("/config/skills.yml")) {
            assertNotNull(stream);
            yaml.load(new InputStreamReader(stream, StandardCharsets.UTF_8));
        }
        var bar = new SkillHotbar(SkillConfigLoader.load(yaml));
        var all = new HashMap<String, NamespacedKey>();
        for (Race race : Race.values()) {
            for (PlayerClass role : PlayerClass.values()) {
                var used = new HashSet<NamespacedKey>();
                for (int index = 0; index < 7; index++) {
                    var binding = bar.binding(player, issuance, race.getId(), role.getId(), index);
                    assertNotNull(binding);
                    var model = PaperHotbar.skillModel(binding);
                    if (index == 0) {
                        assertNull(model);
                        continue;
                    }
                    assertEquals("minecraft", model.getNamespace());
                    assertNotEquals("amethyst_shard", model.getKey());
                    assertTrue(used.add(model), binding.skill());
                    all.put(binding.skill(), model);
                    var label = PaperHotbar.skillLabel(binding);
                    assertTrue(label.startsWith((index + 1) + " • "));
                    assertEquals(binding.skill(), label.substring(4).toLowerCase(Locale.ROOT).replace(' ', '_'));
                }
                assertEquals(6, used.size());
            }
        }
        assertEquals(27, all.size());
        assertEquals(all.size(), new HashSet<>(all.values()).size());
        for (var behavior : SkillBehaviorId.values()) {
            if (!behavior.id().startsWith("basic_")) assertTrue(all.containsKey(behavior.id()));
        }
    }

    @Test
    void tutorialAndUnknownFallbacks() {
        assertNull(PaperHotbar.skillModel(new SkillHotbar.Binding(player, 0, "tutorial_blade", issuance)));
        assertEquals(NamespacedKey.minecraft("amethyst_shard"),
                PaperHotbar.skillModel(new SkillHotbar.Binding(player, 1, "future_skill", issuance)));
    }

    @Test
    void raceSkillAvailableBeforeClassSelection() {
        var racial = new SkillHotbar.Binding(player, 5, "celestial_blessing", issuance);
        assertEquals(NamespacedKey.minecraft("feather"), PaperHotbar.skillModel(racial));
        assertEquals("6 • Celestial Blessing", PaperHotbar.skillLabel(racial));
    }
}
