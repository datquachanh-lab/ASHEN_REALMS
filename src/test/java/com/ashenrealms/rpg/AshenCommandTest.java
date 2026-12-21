package com.ashenrealms.rpg;

import com.ashenrealms.rpg.character.BasicStats;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.commands.AshenCommand;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.ResourceRepository;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceMaxChangePolicy;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.utils.MessageUtils;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.jetbrains.annotations.NotNull;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.File;
import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import java.util.logging.Logger;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Verifies {@code /ashen admin} permission checks, input validation, reset confirmation,
 * and {@code /ashen profile} formatting.
 */
class AshenCommandTest {

    private static final PlainTextComponentSerializer PLAIN = PlainTextComponentSerializer.plainText();

    @TempDir
    Path tempDir;

    private DatabaseManager databaseManager;

    @AfterEach
    void tearDown() {
        if (databaseManager != null) {
            databaseManager.shutdown();
            databaseManager = null;
        }
    }

    @Test
    void nonAdminCannotExecuteAshenAdmin() {
        List<String> sentMessages = Collections.synchronizedList(new ArrayList<>());
        CommandSender regularSender = mockSender(false, sentMessages);
        AshenCommand command = new AshenCommand(null, null, null);

        command.onCommand(regularSender, dummyCommand(), "ashen", new String[]{"admin", "help"});

        assertTrue(
                sentMessages.stream().anyMatch(msg -> msg.contains("không có quyền quản trị")),
                "Non-admin player must be denied access to /ashen admin"
        );
    }

    @Test
    void adminCanExecuteAshenAdminHelp() {
        List<String> sentMessages = Collections.synchronizedList(new ArrayList<>());
        CommandSender adminSender = mockSender(true, sentMessages);
        AshenCommand command = new AshenCommand(null, null, null);

        command.onCommand(adminSender, dummyCommand(), "ashen", new String[]{"admin", "help"});

        assertTrue(
                sentMessages.stream().anyMatch(msg -> msg.contains("AshenRPG Admin Commands")),
                "Admin sender must see admin command help"
        );
    }

    @Test
    void adminResetRequiresConfirmationAndValidatesParameters() throws SQLException {
        File dbFile = tempDir.resolve("cmd_test.db").toFile();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestCmd"));
        databaseManager.initialize();

        CharacterManager manager = new CharacterManager(
                databaseManager,
                new CharacterRepository(),
                ProgressionRuleConfig.defaults(),
                Logger.getLogger("TestCmd")
        );

        UUID targetUuid = UUID.randomUUID();
        assertEquals(SelectionResult.SUCCESS, manager.selectRace(targetUuid, "TargetHero", Race.HUMAN).join());

        List<String> sentMessages = Collections.synchronizedList(new ArrayList<>());
        CommandSender adminSender = mockSender(true, sentMessages);
        AshenCommand command = new AshenCommand(
                null,
                manager,
                null,
                name -> "TargetHero".equalsIgnoreCase(name)
                        ? new AshenCommand.TargetPlayer(targetUuid, "TargetHero")
                        : null
        );

        // Invalid parameters rejected
        command.onCommand(adminSender, dummyCommand(), "ashen", new String[]{"admin", "setrace", "TargetHero", "goblin"});
        assertTrue(sentMessages.stream().anyMatch(m -> m.contains("Race không hợp lệ")));

        sentMessages.clear();
        command.onCommand(adminSender, dummyCommand(), "ashen", new String[]{"admin", "setlevel", "TargetHero", "5000"});
        assertTrue(sentMessages.stream().anyMatch(m -> m.contains("1 đến 1000")));

        // Reset confirm without prior prompt must be rejected and NOT delete character
        sentMessages.clear();
        command.onCommand(adminSender, dummyCommand(), "ashen", new String[]{"admin", "reset", "TargetHero", "confirm"});
        assertTrue(manager.findCharacter(targetUuid).join().isPresent(), "Unprompted reset confirm must not delete");

        // Step 1: request reset -> character still intact
        sentMessages.clear();
        command.onCommand(adminSender, dummyCommand(), "ashen", new String[]{"admin", "reset", "TargetHero"});
        assertTrue(sentMessages.stream().anyMatch(m -> m.contains("confirm")));
        assertTrue(manager.findCharacter(targetUuid).join().isPresent(), "First reset call must wait for confirm");

        // Step 2: confirm reset -> character deleted (async DB call, wait briefly for callback)
        sentMessages.clear();
        command.onCommand(adminSender, dummyCommand(), "ashen", new String[]{"admin", "reset", "TargetHero", "confirm"});
        assertFalse(manager.findCharacter(targetUuid).join().isPresent(), "Confirmed reset must delete character");
        long deadline = System.currentTimeMillis() + 2000L;
        while (sentMessages.isEmpty() && System.currentTimeMillis() < deadline) {
            Thread.onSpinWait();
        }
        assertTrue(sentMessages.stream().anyMatch(m -> m.contains("Đã xóa dữ liệu nhân vật")));
    }

    @Test
    void profileFormattingContainsRaceClassLevelAndStats() {
        CharacterData data = CharacterData.createNew(UUID.randomUUID(), "Kael", Race.SERAPHIM, 1, 1L);
        data.setLevel(5);
        data.setPlayerClass(PlayerClass.WARDEN);
        BasicStats stats = BasicStats.compute(data, ProgressionRuleConfig.defaults());

        String joined = String.join("\n", MessageUtils.buildProfileLines(data, stats));
        assertTrue(joined.contains("Kael"));
        assertTrue(joined.contains("Seraphim"));
        assertTrue(joined.contains("Warden"));
        assertTrue(joined.contains("Level): 5"));
        assertTrue(joined.contains("STR 10"));
        assertTrue(joined.contains("HP 100"));
    }

    @Test
    void adminInfoForOfflinePlayerDoesNotPopulateStatCache() throws SQLException {
        databaseManager = new DatabaseManager(tempDir.resolve("admin_info_offline.db").toFile(),
                Logger.getLogger("TestAdminInfoOffline"));
        databaseManager.initialize();
        CharacterManager manager = new CharacterManager(databaseManager, new CharacterRepository(),
                ProgressionRuleConfig.defaults(), Logger.getLogger("TestAdminInfoOffline"));
        UUID uuid = UUID.randomUUID();
        assertTrue(manager.adminSetRace(uuid, "OfflineTarget", Race.HUMAN).join());

        StatManager stats = new StatManager(StatConfig.defaults(), RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults());
        List<String> messages = Collections.synchronizedList(new ArrayList<>());
        CommandSender sender = mockSender(true, messages);
        AshenCommand command = new AshenCommand(null, manager, null, stats, null,
                name -> new AshenCommand.TargetPlayer(uuid, "OfflineTarget"));

        command.onCommand(sender, dummyCommand(), "ashen", new String[]{"admin", "info", "OfflineTarget"});
        awaitMessages(messages,"OfflineTarget");

        assertTrue(List.copyOf(messages).stream().anyMatch(message -> message.contains("OfflineTarget")));
        assertTrue(stats.getStats(uuid).isEmpty(), "Offline profile lookup must not create a stats cache entry");
    }

    @Test
    void adminInfoReportsStatsCalculationFailureCleanly() throws SQLException {
        databaseManager = new DatabaseManager(tempDir.resolve("admin_info_failure.db").toFile(),
                Logger.getLogger("TestAdminInfoFailure"));
        databaseManager.initialize();
        CharacterManager manager = new CharacterManager(databaseManager, new CharacterRepository(),
                ProgressionRuleConfig.defaults(), Logger.getLogger("TestAdminInfoFailure"));
        UUID uuid = UUID.randomUUID();
        assertTrue(manager.adminSetRace(uuid, "FailureTarget", Race.HUMAN).join());

        StatManager stats = new StatManager(StatConfig.defaults(), RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults());
        stats.registerProvider(data -> {
            throw new IllegalStateException("test calculation failure");
        });
        List<String> messages = Collections.synchronizedList(new ArrayList<>());
        CommandSender sender = mockSender(true, messages);
        AshenCommand command = new AshenCommand(null, manager, null, stats, null,
                name -> new AshenCommand.TargetPlayer(uuid, "FailureTarget"));

        command.onCommand(sender, dummyCommand(), "ashen", new String[]{"admin", "info", "FailureTarget"});
        awaitMessages(messages,"Không thể tính chỉ số");

        assertTrue(List.copyOf(messages).stream().anyMatch(message -> message.contains("Không thể tính chỉ số")));
        assertTrue(stats.getStats(uuid).isEmpty());
    }

    private static void awaitMessages(List<String> messages,String expected) {
        long deadline = System.currentTimeMillis() + 2_000L;
        // The sender can append multiple lines while the assertion is running.
        while (System.currentTimeMillis() < deadline &&
                List.copyOf(messages).stream().noneMatch(message -> message.contains(expected))) {
            try {
                Thread.sleep(5L);
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
                throw new AssertionError("Interrupted while waiting for async command response", ex);
            }
        }
    }

    @Test
    void adminResourceCommandModifiesLoadedPlayerAndRejectsNonAdmin() throws SQLException {
        File dbFile = tempDir.resolve("cmd_res_test.db").toFile();
        databaseManager = new DatabaseManager(dbFile, Logger.getLogger("TestCmdRes"));
        databaseManager.initialize();

        CharacterManager manager = new CharacterManager(
                databaseManager,
                new CharacterRepository(),
                ProgressionRuleConfig.defaults(),
                Logger.getLogger("TestCmdRes")
        );
        StatManager statManager = new StatManager(
                StatConfig.defaults(),
                RaceModifierRegistry.blueprintDefaults(),
                ClassModifierRegistry.blueprintDefaults()
        );
        ResourceManager resourceManager = new ResourceManager(
                ResourceMaxChangePolicy.CLAMP_CURRENT,
                databaseManager,
                new ResourceRepository(),
                Logger.getLogger("TestCmdRes")
        );

        UUID targetUuid = UUID.randomUUID();
        assertEquals(SelectionResult.SUCCESS, manager.selectRace(targetUuid, "TargetRes", Race.HUMAN).join());
        CharacterData data = manager.findCharacter(targetUuid).join().orElseThrow();
        resourceManager.loadOrInitializeAsync(targetUuid, statManager.recalculate(data), true).join();

        List<String> nonAdminMessages = Collections.synchronizedList(new ArrayList<>());
        CommandSender regularSender = mockSender(false, nonAdminMessages);
        List<String> adminMessages = Collections.synchronizedList(new ArrayList<>());
        CommandSender adminSender = mockSender(true, adminMessages);

        AshenCommand command = new AshenCommand(
                null,
                manager,
                null,
                statManager,
                resourceManager,
                name -> "TargetRes".equalsIgnoreCase(name)
                        ? new AshenCommand.TargetPlayer(targetUuid, "TargetRes")
                        : null
        );

        command.onCommand(regularSender, dummyCommand(), "ashen", new String[]{"admin", "resource", "TargetRes", "consume", "hp", "10"});
        assertTrue(nonAdminMessages.stream().anyMatch(m -> m.contains("không có quyền quản trị")));
        assertEquals(100.0, resourceManager.getCurrent(targetUuid, ResourceType.HP), 1e-6);

        command.onCommand(adminSender, dummyCommand(), "ashen", new String[]{"admin", "resource", "TargetRes", "consume", "hp", "25"});
        assertEquals(75.0, resourceManager.getCurrent(targetUuid, ResourceType.HP), 1e-6);
        assertTrue(adminMessages.stream().anyMatch(m -> m.contains("75/100")));

        adminMessages.clear();
        command.onCommand(adminSender, dummyCommand(), "ashen", new String[]{"admin", "resource", "TargetRes", "restore", "hp", "10"});
        assertEquals(85.0, resourceManager.getCurrent(targetUuid, ResourceType.HP), 1e-6);
        assertTrue(adminMessages.stream().anyMatch(m -> m.contains("85/100")));
    }

    private static CommandSender mockSender(boolean isAdmin, List<String> sentMessages) {
        return (CommandSender) Proxy.newProxyInstance(
                AshenCommandTest.class.getClassLoader(),
                new Class<?>[]{CommandSender.class},
                (proxy, method, args) -> {
                    String name = method.getName();
                    if ("hasPermission".equals(name) && args != null && args.length == 1) {
                        return AshenCommand.PERM_ADMIN.equals(args[0]) && isAdmin;
                    }
                    if ("sendMessage".equals(name) && args != null) {
                        for (Object arg : args) {
                            if (arg instanceof Component component) {
                                sentMessages.add(PLAIN.serialize(component));
                            } else if (arg instanceof String str) {
                                sentMessages.add(str);
                            }
                        }
                        return null;
                    }
                    if ("getName".equals(name)) {
                        return isAdmin ? "AdminTester" : "NormalPlayer";
                    }
                    if ("isOp".equals(name)) {
                        return isAdmin;
                    }
                    Class<?> ret = method.getReturnType();
                    if (ret == boolean.class) {
                        return false;
                    }
                    if (ret == int.class) {
                        return 0;
                    }
                    return null;
                }
        );
    }

    private static Command dummyCommand() {
        return new Command("ashen") {
            @Override
            public boolean execute(@NotNull CommandSender sender, @NotNull String label, @NotNull String[] args) {
                return false;
            }
        };
    }
}
