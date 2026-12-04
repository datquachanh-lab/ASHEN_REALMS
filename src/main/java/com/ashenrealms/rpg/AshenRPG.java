package com.ashenrealms.rpg;

import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.commands.AshenCommand;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.ResourceRepository;
import com.ashenrealms.rpg.database.ShutdownResult;
import com.ashenrealms.rpg.gui.GuiManager;
import com.ashenrealms.rpg.listeners.GuiListener;
import com.ashenrealms.rpg.listeners.PlayerConnectionListener;
import com.ashenrealms.rpg.listeners.PaperCombat;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceRecoveryLog;
import com.ashenrealms.rpg.resources.RetryPolicy;
import com.ashenrealms.rpg.stats.ClassModifierRegistry;
import com.ashenrealms.rpg.stats.RaceModifierRegistry;
import com.ashenrealms.rpg.stats.StatConfig;
import com.ashenrealms.rpg.stats.StatManager;
import org.bukkit.command.PluginCommand;
import org.bukkit.configuration.file.FileConfiguration;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.plugin.PluginManager;
import org.bukkit.plugin.java.JavaPlugin;

import java.io.File;
import java.io.IOException;
import java.sql.SQLException;
import java.time.Clock;
import java.util.logging.Level;

/**
 * Main entry point for the AshenRPG core plugin (Milestone 1 & Milestone 2.1: Stat Foundation).
 */
public final class AshenRPG extends JavaPlugin {

    private static AshenRPG instance;

    private DatabaseManager databaseManager;
    private CharacterManager characterManager;
    private StatManager statManager;
    private ResourceManager resourceManager;
    private GuiManager guiManager;
    private PaperCombat combat;
    private com.ashenrealms.rpg.listeners.PaperSkills skills;
    private com.ashenrealms.rpg.listeners.PaperHudBridge hud;

    public PaperCombat getCombat() { return combat; }
    public com.ashenrealms.rpg.listeners.PaperHudBridge getHud() { return hud; }

    /**
     * Returns the active plugin instance while enabled, or {@code null} when disabled.
     *
     * @return the active {@link AshenRPG} instance, or {@code null}
     */
    public static AshenRPG getInstance() {
        return instance;
    }

    @Override
    public void onEnable() {
        instance = this;

        String pluginName = getPluginMeta().getName();
        String pluginVersion = getPluginMeta().getVersion();

        getLogger().info("========================================");
        getLogger().info("  " + pluginName + " v" + pluginVersion + " - Starting");
        getLogger().info("  Project : ASHEN REALMS: THE ETERNAL TOWER");
        getLogger().info("  Server  : " + getServer().getVersion());
        getLogger().info("  Java    : " + System.getProperty("java.version"));
        getLogger().info("========================================");

        saveDefaultConfig();
        ProgressionRuleConfig ruleConfig = ProgressionRuleConfig.fromConfig(getConfig());

        StatConfig statConfig = StatConfig.fromConfig(loadYamlConfig("config/stats.yml"), getLogger());
        RaceModifierRegistry raceModifiers = RaceModifierRegistry.fromConfig(loadYamlConfig("config/races.yml"), getLogger());
        ClassModifierRegistry classModifiers = ClassModifierRegistry.fromConfig(loadYamlConfig("config/classes.yml"), getLogger());

        String dbFileName = getConfig().getString("database.file", "ashen_realms.db");
        File dbFile = new File(getDataFolder(), dbFileName);
        this.databaseManager = new DatabaseManager(dbFile, getLogger());

        try {
            this.databaseManager.initialize();
            int schemaVersion = this.databaseManager.getAppliedSchemaVersion();
            getLogger().info("SQLite database ready at " + dbFile.getAbsolutePath()
                    + " (schema v" + schemaVersion + ").");
        } catch (SQLException ex) {
            getLogger().log(Level.SEVERE, "Failed to initialize SQLite database. Disabling AshenRPG.", ex);
            getServer().getPluginManager().disablePlugin(this);
            return;
        }

        CharacterRepository repository = new CharacterRepository();
        ResourceRepository resourceRepository = new ResourceRepository();
        ResourceRecoveryLog recoveryLog = new ResourceRecoveryLog(
                new File(getDataFolder(), "resource_recovery.log").toPath(),
                getLogger()
        );
        try {
            this.characterManager = CharacterManager.open(databaseManager, repository, ruleConfig, getLogger(), getDataFolder().toPath());
            this.statManager = new StatManager(statConfig, raceModifiers, classModifiers);
            this.characterManager.attachStatManager(statManager);
            this.resourceManager = new ResourceManager(
                    statConfig.getResourceMaxChangePolicy(),
                    databaseManager,
                    resourceRepository,
                    getLogger(),
                    Clock.systemUTC(),
                    RetryPolicy.defaults(),
                    recoveryLog
            );
            resourceManager.restoreShutdownSnapshots();
        } catch (IOException | SQLException | RuntimeException ex) {
            getLogger().log(Level.SEVERE, "Startup recovery failed before player admission; disabling AshenRPG", ex);
            getServer().getPluginManager().disablePlugin(this);
            return;
        }
        this.guiManager = new GuiManager(this, characterManager, statManager, resourceManager);
        try {
            var catalog=com.ashenrealms.rpg.config.SkillConfigLoader.load(loadYamlConfig("config/skills.yml"));
            combat = new PaperCombat(this);
            skills=com.ashenrealms.rpg.listeners.PaperSkills.open(combat,catalog,statConfig,classModifiers);
            hud=com.ashenrealms.rpg.listeners.PaperHudBridge.open(combat,skills);
        } catch (RuntimeException failure) {
            if (hud != null) {
                try { hud.close(); } catch (RuntimeException ignored) {}
                hud = null;
            }
            if (skills != null) {
                try { skills.close(); } catch (RuntimeException ignored) {}
                skills = null;
            }
            if (combat != null) {
                try { combat.close(); } catch (RuntimeException ignored) {}
                combat = null;
            }
            getLogger().log(Level.SEVERE,"Failed to open combat skill admission",failure);
            getServer().getPluginManager().disablePlugin(this);
            return;
        }

        registerListeners();
        registerCommands();

        long dirtySaveTicks = statConfig.getDirtySaveIntervalSeconds() * 20L;
        getServer().getScheduler().runTaskTimer(
                this,
                () -> {
                    if (isEnabled() && this.resourceManager != null) {
                        this.resourceManager.flushDirtyAsync();
                    }
                },
                dirtySaveTicks,
                dirtySaveTicks
        );

        getLogger().info("Stat & Resource Foundation initialized (policy: "
                + statConfig.getResourceMaxChangePolicy()
                + ", dirty-save-interval: " + statConfig.getDirtySaveIntervalSeconds() + "s).");
        getLogger().info(pluginName + " v" + pluginVersion + " enabled successfully.");
    }

    @Override
    public void onDisable() {
        String pluginName = getPluginMeta().getName();
        String pluginVersion = getPluginMeta().getVersion();

        getLogger().info("Disabling " + pluginName + " v" + pluginVersion + "...");

        try {
            if (hud != null) hud.close();
        } catch (RuntimeException ex) {
            getLogger().log(java.util.logging.Level.SEVERE, "HUD shutdown failed", ex);
        }
        try {
            if (skills != null) skills.close();
        } catch (RuntimeException ex) {
            getLogger().log(java.util.logging.Level.SEVERE, "Skill shutdown failed", ex);
        }
        try {
            if (combat != null) combat.close();
        } catch (RuntimeException ex) {
            getLogger().log(java.util.logging.Level.SEVERE, "Combat shutdown failed", ex);
        }
        ShutdownResult shutdownResult = PluginShutdown.stop(() -> getServer().getScheduler().cancelTasks(this),
                databaseManager, resourceManager == null ? null : resourceManager::flushForShutdown,
                characterManager == null ? null : characterManager::flushForShutdown, getLogger(),
                DatabaseManager.DEFAULT_WORKER_DRAIN_TIMEOUT_MS, DatabaseManager.DEFAULT_FORCE_DRAIN_TIMEOUT_MS,
                DatabaseManager.DEFAULT_LOCK_TIMEOUT_MS);
        if (statManager != null && shutdownResult.workerTerminatedCleanly()) statManager.clearAll();

        instance = null;

        if (shutdownResult.isClean()) {
            getLogger().info(pluginName + " v" + pluginVersion + " disabled cleanly. Resources released.");
        } else {
            getLogger().severe(pluginName + " v" + pluginVersion
                    + " disabled WITH SHUTDOWN ERRORS: " + shutdownResult.failureSummary()
                    + ". Required recovery export completed: " + shutdownResult.recoveryExportSucceeded());
        }
    }

    public DatabaseManager getDatabaseManager() {
        return databaseManager;
    }

    public CharacterManager getCharacterManager() {
        return characterManager;
    }

    public StatManager getStatManager() {
        return statManager;
    }

    public ResourceManager getResourceManager() {
        return resourceManager;
    }

    public GuiManager getGuiManager() {
        return guiManager;
    }

    private FileConfiguration loadYamlConfig(String resourcePath) {
        File file = new File(getDataFolder(), resourcePath);
        if (!file.exists()) {
            saveResource(resourcePath, false);
        }
        return YamlConfiguration.loadConfiguration(file);
    }

    private void registerListeners() {
        PluginManager pluginManager = getServer().getPluginManager();
        pluginManager.registerEvents(
                new PlayerConnectionListener(this, characterManager, guiManager, statManager, resourceManager),
                this
        );
        pluginManager.registerEvents(new GuiListener(characterManager, guiManager), this);
    }

    private void registerCommands() {
        PluginCommand ashenCommand = getCommand("ashen");
        if (ashenCommand == null) {
            getLogger().severe("Command 'ashen' missing from plugin.yml!");
            return;
        }
        AshenCommand executor = new AshenCommand(this, characterManager, guiManager, statManager, resourceManager);
        ashenCommand.setExecutor(executor);
        ashenCommand.setTabCompleter(executor);
    }
}
