package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.config.SkillConfigLoader;
import com.ashenrealms.rpg.race.Race;
import org.bukkit.configuration.file.YamlConfiguration;
import org.junit.jupiter.api.Test;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import static org.junit.jupiter.api.Assertions.*;

class PlayerJournalTest {
    @Test void allLoadoutsMatchSevenSlots() throws Exception {
        var yaml = new YamlConfiguration();
        try (var in = getClass().getResourceAsStream("/config/skills.yml")) {
            yaml.load(new InputStreamReader(in, StandardCharsets.UTF_8));
        }
        var all = SkillConfigLoader.load(yaml).definitions();
        assertEquals(31, all.size());
        for (var s : all) {
            assertEquals(s.slot() == 1, PlayerJournal.timing(s).contains("AGI"), s.id());
            assertFalse(PlayerJournal.purpose(s.behavior()).isBlank(), s.id());
            assertNotNull(SkillArt.of(s.id()), s.id());
            assertNotEquals("amethyst_shard", SkillArt.model(s.id()).getKey());
            assertFalse(PlayerJournal.belongs(s, null, null));
        }
        for (var race : Race.values()) for (var role : PlayerClass.values()) {
            var slots = all.stream().filter(s -> PlayerJournal.belongs(s, race.getId(), role.getId()))
                    .mapToInt(s -> s.slot()).sorted().toArray();
            assertArrayEquals(new int[]{1,2,3,4,5,6,7}, slots);
        }
    }

    @Test void statCardKeepsSwordArtWithoutWeaponAttributes() {
        assertEquals(org.bukkit.Material.PAPER, PlayerJournal.statCarrier(org.bukkit.Material.IRON_SWORD));
        assertEquals("minecraft:iron_sword", SkillArt.model("basic_vanguard").toString());
        assertEquals(org.bukkit.Material.SHIELD, PlayerJournal.statCarrier(org.bukkit.Material.SHIELD));
    }

    @Test void barsAndPrecision() {
        assertEquals(0, PlayerJournal.filled(0, 0));
        assertEquals(16, PlayerJournal.filled(501, 500));
        assertEquals(8, PlayerJournal.filled(150, 300));
        assertEquals("389,5925", PlayerJournal.number(389.5925));
        assertEquals("20", PlayerJournal.number(20));
    }
}
