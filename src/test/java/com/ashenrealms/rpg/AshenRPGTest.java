package com.ashenrealms.rpg;

import org.bukkit.plugin.java.JavaPlugin;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Smoke tests verifying the minimal AshenRPG plugin packaging and dependencies.
 */
class AshenRPGTest {

    @Test
    void pluginExtendsJavaPlugin() {
        assertTrue(
                JavaPlugin.class.isAssignableFrom(AshenRPG.class),
                "AshenRPG must extend org.bukkit.plugin.java.JavaPlugin"
        );
    }

    @Test
    void pluginYmlIsPresentAndFiltered() throws IOException {
        try (InputStream stream = AshenRPG.class.getClassLoader().getResourceAsStream("plugin.yml")) {
            assertNotNull(stream, "plugin.yml must exist on the classpath");
            String content = new String(stream.readAllBytes(), StandardCharsets.UTF_8);

            assertTrue(content.contains("name: AshenRPG"), "plugin.yml must declare name: AshenRPG");
            assertTrue(
                    content.contains("main: com.ashenrealms.rpg.AshenRPG"),
                    "plugin.yml must declare main: com.ashenrealms.rpg.AshenRPG"
            );
            assertTrue(
                    content.contains("api-version: '1.21.4'"),
                    "plugin.yml must declare api-version: '1.21.4'"
            );
            assertTrue(
                    content.contains("version: '1.0.0-SNAPSHOT'"),
                    "plugin.yml must resolve project.version to 1.0.0-SNAPSHOT"
            );
            assertFalse(
                    content.contains("${project."),
                    "plugin.yml must not contain unresolved Maven placeholders"
            );
        }
    }

    @Test
    void sqliteJdbcDriverIsAvailable() {
        assertDoesNotThrow(
                () -> Class.forName("org.sqlite.JDBC"),
                "SQLite JDBC driver class org.sqlite.JDBC must be loadable"
        );
    }
}
