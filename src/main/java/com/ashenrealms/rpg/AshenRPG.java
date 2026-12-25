package com.ashenrealms.rpg;

import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.ProgressionRuleConfig;
import com.ashenrealms.rpg.commands.AshenCommand;
import com.ashenrealms.rpg.crafting.CraftingConfigLoader;
import com.ashenrealms.rpg.crafting.CraftingRecipeRegistry;
import com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine;
import com.ashenrealms.rpg.crafting.EnhancementConfig;
import com.ashenrealms.rpg.crafting.EquipmentRepairService;
import com.ashenrealms.rpg.crafting.RuneInfusionService;
import com.ashenrealms.rpg.crafting.StoneFusionEngine;
import com.ashenrealms.rpg.crafting.TierUpgradeEngine;
import com.ashenrealms.rpg.crafting.TransactionCoordinator;
import com.ashenrealms.rpg.database.CharacterRepository;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.DurabilityDeathLedger;
import com.ashenrealms.rpg.database.EquipmentRepository;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.database.ItemTransactionLedger;
import com.ashenrealms.rpg.database.MaterialWalletRepository;
import com.ashenrealms.rpg.database.PityRepository;
import com.ashenrealms.rpg.database.ResourceRepository;
import com.ashenrealms.rpg.database.ShutdownResult;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import com.ashenrealms.rpg.gui.GuiManager;
import com.ashenrealms.rpg.appearance.R4Appearance;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.EquipmentStatProvider;
import com.ashenrealms.rpg.items.ItemConfigLoader;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.listeners.BlacksmithMenuListener;
import com.ashenrealms.rpg.listeners.EquipmentDurabilityExtension;
import com.ashenrealms.rpg.listeners.GuiListener;
import com.ashenrealms.rpg.listeners.PlayerConnectionListener;
import com.ashenrealms.rpg.listeners.PaperCombat;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceRecoveryLog;
import com.ashenrealms.rpg.resources.RetryPolicy;
import com.ashenrealms.rpg.skills.WeaponPowerBridge;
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
    private R4Appearance appearance;
    private com.ashenrealms.rpg.gui.ExpeditionPack.ServerPack serverPack;
    public boolean isRegaliaPack(java.util.UUID id){
        return serverPack!=null?serverPack.matches(id):com.ashenrealms.rpg.gui.RoyalUi.REGALIA_PACK.equals(id);
    }
    private String expeditionUrl;
    public String expeditionUrl(){return expeditionUrl;}
    public String regaliaContentHash(){
        if(serverPack!=null)return serverPack.recognized()?com.ashenrealms.rpg.gui.RoyalUi.HUNT_SHA1:null;
        if(Boolean.getBoolean("valthera.pack.manual"))return com.ashenrealms.rpg.gui.RoyalUi.HUNT_SHA1;
        if(appearance!=null && com.ashenrealms.rpg.gui.RoyalUi.NDC_SHA1.equals(appearance.regaliaSha1()))
            return com.ashenrealms.rpg.gui.RoyalUi.HUNT_SHA1;
        return expeditionUrl!=null ? com.ashenrealms.rpg.gui.RoyalUi.HUNT_SHA1
                : appearance==null ? null : appearance.regaliaSha1();
    }
    private com.ashenrealms.rpg.listeners.AuthAdmission admission;
    public boolean guardedLogin(){return admission!=null && admission.guarded();}
    public java.util.function.BooleanSupplier sessionAccess(org.bukkit.entity.Player player){
        return admission==null?()->false:admission.access(player);
    }
    public boolean authenticated(org.bukkit.entity.Player player){return admission!=null && admission.allowed(player);}
    private boolean permitted(org.bukkit.command.CommandSender sender){
        return !(sender instanceof org.bukkit.entity.Player player) || authenticated(player);
    }
    private com.ashenrealms.rpg.character.CharacterIdentityService identity;
    public com.ashenrealms.rpg.character.CharacterIdentityService getIdentity() { return identity; }

    public R4Appearance getAppearance() { return appearance; }
    private ItemRegistry itemRegistry;
    private EquipmentManager equipmentManager;
    private com.ashenrealms.rpg.listeners.PaperWeapons weapons;
    public com.ashenrealms.rpg.listeners.PaperWeapons getWeapons() { return weapons; }
    private ItemInstanceRepository itemRepository;
    private EquipmentRepository equipmentRepository;
    private TransactionCoordinator transactionCoordinator;
    private BlacksmithGui blacksmithGui;
    private EnhancementConfig enhancementConfig;
    public EnhancementConfig getEnhancementConfig(){return enhancementConfig;}
    private PaperCombat combat;
    private volatile com.ashenrealms.rpg.listeners.PaperSkills skills;
    private com.ashenrealms.rpg.listeners.PaperHudBridge hud;
    private AutoCloseable durabilityExtensionHandle;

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
        this.databaseManager = new DatabaseManager(dbFile, DatabaseManager.identityMigrations(), getLogger());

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
        this.identity = new com.ashenrealms.rpg.character.CharacterIdentityService(this,characterManager);
        this.guiManager = new GuiManager(this, characterManager, statManager, resourceManager);
        try {
            File itemsFile = ensureResourceFile("config/items.yml");
            File runesFile = ensureResourceFile("config/runes.yml");
            File recipesFile = ensureResourceFile("config/recipes.yml");
            File enhancementFile = ensureResourceFile("config/enhancement.yml");

            this.itemRegistry = ItemConfigLoader.loadFromPaths(itemsFile.toPath(), runesFile.toPath());
            CraftingRecipeRegistry recipeRegistry = CraftingConfigLoader.loadRecipes(recipesFile.toPath());
            this.enhancementConfig = CraftingConfigLoader.loadEnhancement(enhancementFile.toPath());

            this.equipmentManager = new EquipmentManager(itemRegistry);
            this.equipmentManager.bindGeneration(characterManager::generation);
            this.statManager.registerProvider(new EquipmentStatProvider(equipmentManager));

            this.itemRepository = new ItemInstanceRepository();
            this.equipmentRepository = new EquipmentRepository();
            MaterialWalletRepository walletRepository = new MaterialWalletRepository(Clock.systemUTC());
            ItemTransactionLedger txLedger = new ItemTransactionLedger(Clock.systemUTC());
            PityRepository pityRepository = new PityRepository(Clock.systemUTC());
            DurabilityDeathLedger deathLedger = new DurabilityDeathLedger(Clock.systemUTC());

            this.transactionCoordinator = new TransactionCoordinator(
                    databaseManager,
                    characterManager,
                    repository,
                    itemRepository,
                    walletRepository,
                    txLedger,
                    pityRepository,
                    equipmentManager,
                    statManager,
                    Clock.systemUTC()
            );

            DualMaterialCraftingEngine craftingEngine = new DualMaterialCraftingEngine(
                    transactionCoordinator, itemRegistry, recipeRegistry);
            TierUpgradeEngine upgradeEngine = new TierUpgradeEngine(
                    transactionCoordinator, itemRegistry, enhancementConfig, java.util.concurrent.ThreadLocalRandom.current()::nextDouble);
            StoneFusionEngine fusionEngine = new StoneFusionEngine(
                    transactionCoordinator, itemRegistry, enhancementConfig);
            EquipmentRepairService repairService = new EquipmentRepairService(
                    transactionCoordinator, enhancementConfig);
            RuneInfusionService runeService = new RuneInfusionService(
                    transactionCoordinator, itemRegistry, enhancementConfig, java.util.concurrent.ThreadLocalRandom.current()::nextDouble);

            this.blacksmithGui = new BlacksmithGui(
                    this, characterManager, itemRegistry, recipeRegistry, enhancementConfig,
                    equipmentManager, statManager, transactionCoordinator,
                    craftingEngine, upgradeEngine, fusionEngine, repairService, runeService
            );

            var catalog=com.ashenrealms.rpg.config.SkillConfigLoader.load(loadYamlConfig("config/skills.yml"));
            combat = new PaperCombat(this);
            guiManager.attachSkillCatalog(catalog);
            skills=com.ashenrealms.rpg.listeners.PaperSkills.open(combat,catalog,statConfig,classModifiers);
            var weaponBridge = new WeaponPowerBridge(equipmentManager, itemRegistry);
            skills.attachWeaponPowerBridge(weaponBridge);
            weapons = new com.ashenrealms.rpg.listeners.PaperWeapons(this, equipmentRepository, skills, weaponBridge);
            EquipmentDurabilityExtension durabilityExtension = new EquipmentDurabilityExtension(
                    databaseManager,
                    equipmentManager,
                    itemRepository,
                    equipmentRepository,
                    deathLedger,
                    key -> combat.life().deathId(key),
                    EquipmentDurabilityExtension.DEFAULT_DURABILITY_LOSS_PER_DEATH,
                    getLogger()
            );
            durabilityExtension.beforeWrite(weapons::beforeDurability);
            this.durabilityExtensionHandle = combat.registerExtension(durabilityExtension);
            long maxDeathId = databaseManager.supplyAsync(deathLedger::maxLastDeathId).join();
            com.ashenrealms.rpg.combat.CombatLife.ensureDeathSequenceAtLeast(maxDeathId);
            hud=com.ashenrealms.rpg.listeners.PaperHudBridge.open(combat,skills);
        } catch (IOException | RuntimeException failure) {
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

        var configured=getServer().getServerResourcePack();
        serverPack=(configured==null || Boolean.getBoolean("valthera.pack.manual"))?null:new com.ashenrealms.rpg.gui.ExpeditionPack.ServerPack(configured.getId(),configured.getHash());
        String endpoint=getConfig().getString("royal-ui.expedition-url","");
        expeditionUrl=com.ashenrealms.rpg.gui.ExpeditionPack.endpoint(endpoint,
                getServer().getServerResourcePack()!=null,getConfig().getBoolean("r4-local.enabled",false));
        if(!endpoint.isBlank() && expeditionUrl==null)getLogger().warning("Expedition pack disabled: invalid HTTPS endpoint or conflicting pack");
        if(expeditionUrl!=null)getLogger().info("Expedition 132 enabled, optional combined pack");
        registerListeners();
        getServer().getPluginManager().registerEvents(new com.ashenrealms.rpg.world.TowerMaps(this), this);
        getServer().getPluginManager().registerEvents(new com.ashenrealms.rpg.gui.MapNavigation(this), this);
        registerCommands();
        appearance = expeditionUrl==null ? R4Appearance.start(this) : null;
        if (appearance!=null) identity.attach(appearance);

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
        com.ashenrealms.rpg.gui.MapNavigation.close();
        com.ashenrealms.rpg.gui.RoyalUi.clear();
        String pluginName = getPluginMeta().getName();
        String pluginVersion = getPluginMeta().getVersion();

        getLogger().info("Disabling " + pluginName + " v" + pluginVersion + "...");
        try {
            if (weapons!=null) weapons.retireVisuals();
        } catch (RuntimeException error) {
            getLogger().log(Level.WARNING, "Regalia shutdown failed", error);
        }
        try {
            if (identity!=null) identity.close();
            if (appearance != null) appearance.close();
        } catch (RuntimeException error) {
            getLogger().log(Level.WARNING, "R4 shutdown failed", error);
        }

        try {
            if (durabilityExtensionHandle != null) durabilityExtensionHandle.close();
        } catch (Exception ex) {
            getLogger().log(java.util.logging.Level.SEVERE, "Durability extension shutdown failed", ex);
        }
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

    /** Asynchronous consumers only read an immutable, short-lived display snapshot. */
    public String displayPlaceholder(org.bukkit.OfflinePlayer viewer,String field){
        var current=skills;
        return current==null?"":current.displayPlaceholder(viewer,field);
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

    public ItemRegistry getItemRegistry() {
        return itemRegistry;
    }

    public EquipmentManager getEquipmentManager() {
        return equipmentManager;
    }

    public TransactionCoordinator getTransactionCoordinator() {
        return transactionCoordinator;
    }

    public BlacksmithGui getBlacksmithGui() {
        return blacksmithGui;
    }

    private File ensureResourceFile(String resourcePath) {
        File file = new File(getDataFolder(), resourcePath);
        if (!file.exists()) {
            saveResource(resourcePath, false);
        }
        return file;
    }

    private FileConfiguration loadYamlConfig(String resourcePath) {
        return YamlConfiguration.loadConfiguration(ensureResourceFile(resourcePath));
    }

    private void registerListeners() {
        PluginManager pluginManager = getServer().getPluginManager();
        var sessions=new PlayerConnectionListener(this,characterManager,guiManager,statManager,resourceManager,
                databaseManager,equipmentManager,equipmentRepository,itemRepository);
        var offers=new com.ashenrealms.rpg.gui.RoyalUi.Offers(this);
        admission=new com.ashenrealms.rpg.listeners.AuthAdmission(this,player->{
            if(appearance!=null)appearance.admit(player);
            sessions.admit(player);
            if(!authenticated(player))return;
            offers.admit(player);
            weapons.admitViewer(player);
        },sessions::retire);
        pluginManager.registerEvents(sessions,this);
        pluginManager.registerEvents(weapons, this);
        pluginManager.registerEvents(new com.ashenrealms.rpg.gui.RoyalUi(expeditionUrl!=null,serverPack), this);
        pluginManager.registerEvents(offers, this);
        pluginManager.registerEvents(new GuiListener(characterManager, guiManager), this);
        if (blacksmithGui != null) {
            pluginManager.registerEvents(new BlacksmithMenuListener(blacksmithGui), this);
        }
    }

    private void registerCommands() {
        PluginCommand ashenCommand = getCommand("ashen");
        if (ashenCommand == null) {
            getLogger().severe("Command 'ashen' missing from plugin.yml!");
            return;
        }
        AshenCommand executor = new AshenCommand(this, characterManager, guiManager, statManager, resourceManager);
        executor.attachBlacksmithGui(blacksmithGui);
        ashenCommand.setExecutor((sender,command,label,args)->
                !permitted(sender)||executor.onCommand(sender,command,label,args));
        ashenCommand.setTabCompleter((sender,command,label,args)->
                permitted(sender)?executor.onTabComplete(sender,command,label,args):java.util.List.of());
        PluginCommand auction=getCommand("ah");
        if(auction!=null){
            auction.setExecutor((sender,command,label,args)->{
                if(sender instanceof org.bukkit.entity.Player player && authenticated(player) && combat!=null)combat.auction(player,args);
                return true;
            });
            auction.setTabCompleter((sender,command,label,args)->
                    sender instanceof org.bukkit.entity.Player player && authenticated(player) && combat!=null
                            ?combat.suggestMarket(player,args,true):java.util.List.of());
        }
        PluginCommand trade=getCommand("trade");
        if(trade!=null){
            trade.setExecutor((sender,command,label,args)->{
                if(sender instanceof org.bukkit.entity.Player player && authenticated(player) && combat!=null)combat.trade(player,args);
                return true;
            });
            trade.setTabCompleter((sender,command,label,args)->
                    sender instanceof org.bukkit.entity.Player player && authenticated(player) && combat!=null
                            ?combat.suggestMarket(player,args,false):java.util.List.of());
        }
    }
}
