package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.database.EquipmentRepository;
import com.ashenrealms.rpg.database.ItemInstanceRepository;
import com.ashenrealms.rpg.gui.GuiManager;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.utils.MessageUtils;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.player.PlayerRespawnEvent;
import org.spigotmc.event.player.PlayerSpawnLocationEvent;
import org.bukkit.Location;

import java.util.Objects;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.function.BooleanSupplier;
import java.util.logging.Level;

/**
 * Loads character state and persisted resources asynchronously on join, rejects unsafe non-persisted
 * fallbacks on load failures (FIX A2), and flushes dirty resource state cleanly on quit.
 */
public final class PlayerConnectionListener implements Listener {

    private static final long UNBOUND_SESSION_EPOCH = Long.MIN_VALUE;
    private final TowerResetRespawn<Player,Location> resetRespawn=new TowerResetRespawn<>();

    // Paper resolves the highest surface before join, including saved rooftop logouts.
    @EventHandler(priority=EventPriority.HIGH)
    public void nexusLogin(PlayerSpawnLocationEvent event){
        if(event.getPlayer().isDead())return;
        var target=NexusLanding.resolve(event.getSpawnLocation(),!event.getPlayer().hasPlayedBefore(),event.getPlayer());
        if(target!=null)event.setSpawnLocation(target);
    }

    @EventHandler(priority=EventPriority.NORMAL)
    public void nexusRespawn(PlayerRespawnEvent event){
        if(event.getRespawnReason()!=PlayerRespawnEvent.RespawnReason.DEATH
                || event.isBedSpawn() || event.isAnchorSpawn())return;
        var target=NexusLanding.resolve(event.getRespawnLocation(),false,event.getPlayer());
        if(target!=null)event.setRespawnLocation(target);
    }

    @EventHandler(priority=EventPriority.HIGH)
    public void resetLanding(PlayerRespawnEvent event){
        if(event.getRespawnReason()!=PlayerRespawnEvent.RespawnReason.DEATH)return;
        Player player=event.getPlayer();
        var target=resetRespawn.claim(plugin.getCombat().key(player),player);
        if(target!=null)event.setRespawnLocation(target.clone());
    }

    public enum JoinOutcome {
        LOADED, CUSTODY_PENDING,
        NEW_PLAYER_PRE_RACE,
        SESSION_INVALIDATED,
        LOAD_FAILED
    }

    public record JoinLoadResult(JoinOutcome outcome, CharacterData characterData, Throwable error) {
    }

    // Both join and quit are main-thread events. A retired Player must not close its replacement.
    private final java.util.Map<Player,Long> connectionEpochs = new java.util.IdentityHashMap<>();
    private final AshenRPG plugin;
    private final CharacterManager characterManager;
    private final GuiManager guiManager;
    private final StatManager statManager;
    private final ResourceManager resourceManager;
    private final DatabaseManager databaseManager;
    private final EquipmentManager equipmentManager;
    private final EquipmentRepository equipmentRepository;
    private final ItemInstanceRepository itemRepository;

    public PlayerConnectionListener(
            AshenRPG plugin,
            CharacterManager characterManager,
            GuiManager guiManager
    ) {
        this(plugin, characterManager, guiManager, null, null, null, null, null, null);
    }

    public PlayerConnectionListener(
            AshenRPG plugin,
            CharacterManager characterManager,
            GuiManager guiManager,
            StatManager statManager,
            ResourceManager resourceManager
    ) {
        this(plugin, characterManager, guiManager, statManager, resourceManager, null, null, null, null);
    }

    public PlayerConnectionListener(
            AshenRPG plugin,
            CharacterManager characterManager,
            GuiManager guiManager,
            StatManager statManager,
            ResourceManager resourceManager,
            DatabaseManager databaseManager,
            EquipmentManager equipmentManager,
            EquipmentRepository equipmentRepository,
            ItemInstanceRepository itemRepository
    ) {
        this.plugin = plugin;
        this.characterManager = characterManager;
        this.guiManager = guiManager;
        this.statManager = statManager;
        this.resourceManager = resourceManager;
        this.databaseManager = databaseManager;
        this.equipmentManager = equipmentManager;
        this.equipmentRepository = equipmentRepository;
        this.itemRepository = itemRepository;
    }

    @EventHandler(priority = EventPriority.NORMAL)
    public void onPlayerJoin(PlayerJoinEvent event) {
        if(!plugin.guardedLogin())admit(event.getPlayer());
    }

    public void admit(Player player) {
        if(!plugin.authenticated(player)||connectionEpochs.containsKey(player))return;
        boolean deadAtJoin = player.isDead();
        UUID uuid = player.getUniqueId();
        String username = player.getName();
        long joinEpoch;
        try {
            joinEpoch = advanceSessionEpoch(uuid);
        } catch (IllegalStateException busy) {
            player.kick(net.kyori.adventure.text.Component.text("Hồ sơ đang được đối soát. Vui lòng thử lại sau."));
            return;
        }
        connectionEpochs.put(player,joinEpoch);
        resourceManager.openingSession(uuid,joinEpoch);
        SessionKey key = new SessionKey(uuid, joinEpoch);
        PaperCombat combat = plugin.getCombat();
        combat.joined(key);
        var skillLife=combat.skillJoin(player,key);
        // Capture on the main thread before loading. Never infer an old death from a later callback.
        boolean managedDeadJoin = deadAtJoin && combat.managed(player.getWorld());

        completeJoinAsync(characterManager.loadPlayer(uuid, username, joinEpoch), uuid, joinEpoch, managedDeadJoin,
                () -> isCurrentSession(uuid, joinEpoch) && characterManager.isOnlineSession(uuid))
                .whenComplete((result, unexpected) -> {
                    combat.dispatch(() -> {
                        if (!plugin.isEnabled() || !isCurrentSession(uuid, joinEpoch) || !combat.joinCurrent(key,skillLife)) return;
                        Player online=plugin.getServer().getPlayer(uuid);
                        if (online!=player || !online.isOnline() || !plugin.authenticated(player)) {
                            return;
                        }
                        if (unexpected != null || result == null || result.outcome() == JoinOutcome.LOAD_FAILED) {
                            Throwable err = unexpected != null ? unexpected : (result != null ? result.error() : null);
                            plugin.getLogger().log(Level.SEVERE,
                                    "Failed to load character/resources for " + username + " (" + uuid + ")", err);
                            online.kick(net.kyori.adventure.text.Component.text(
                                    "Không thể tải dữ liệu nhân vật hoặc tài nguyên từ cơ sở dữ liệu. "
                                            + "Tài nguyên đã tạm khóa để bảo vệ dữ liệu; vui lòng đăng nhập lại hoặc báo Quản trị viên."));
                            return;
                        }
                        if (result.outcome() == JoinOutcome.SESSION_INVALIDATED) {
                            return;
                        }

                        CharacterData data = result.characterData();
                        boolean deferred = result.outcome() == JoinOutcome.CUSTODY_PENDING;
                        BooleanSupplier currentConnection = () -> plugin.isEnabled() && isCurrentSession(uuid,joinEpoch)
                                && plugin.getServer().getPlayer(uuid)==player && player.isOnline()
                                && plugin.authenticated(player);
                        var savedWorld=online.getWorld();
                        Runnable denyReturn=()->{
                            if(currentConnection.getAsBoolean())online.kick(net.kyori.adventure.text.Component.text(
                                    "Chưa thể xác minh tầng đã lưu hoặc điểm đáp Nexus. Vui lòng báo quản trị viên."));
                        };
                        combat.checkTowerReturn(online,key,data,allowed->{
                        if(!currentConnection.getAsBoolean() || !combat.joinCurrent(key,skillLife))return;
                        Runnable admit = () -> {
                            if (!currentConnection.getAsBoolean() || !combat.joinCurrent(key,skillLife)) return;
                            boolean established = data != null && data.hasRace();
                            if(combat.dawnwatchEnabled() && online.getWorld()!=savedWorld &&
                                    com.ashenrealms.rpg.world.TowerPortal.gated(online.getWorld().getName())){
                                denyReturn.run();
                                return;
                            }
                            if(data==null && managedDeadJoin && online.isDead() && combat.towerRecovery(savedWorld)){
                                long generation=characterManager.generation(uuid);
                                BooleanSupplier current=()->currentConnection.getAsBoolean() && combat.joinCurrent(key,skillLife)
                                        && generation<=0 && generation==characterManager.generation(uuid)
                                        && combat.data(online)==null && resourceManager.hasActiveEntry(uuid)
                                        && !resourceManager.isCustodyPending(uuid) && !plugin.getDatabaseManager().requiresReconciliation();
                                try{
                                    var target=combat.nexusLanding(savedWorld);
                                    if(target==null || !com.ashenrealms.rpg.world.TowerPortal.HUB.equals(target.getWorld().getName())
                                            || !resetRespawn.run(key,online,target,current,online::isDead,()->online.spigot().respawn(),
                                            ()->online.getWorld()==target.getWorld() && online.getLocation().distanceSquared(target)<=.01)){
                                        denyReturn.run();
                                        return;
                                    }
                                }catch(RuntimeException error){
                                    plugin.getLogger().log(Level.WARNING,"Tower reset respawn "+uuid,error);
                                    denyReturn.run();
                                    return;
                                }
                            }else if(!allowed && (!combat.returnToNexus(online) || !currentConnection.getAsBoolean()
                                    || !combat.joinCurrent(key,skillLife))){
                                denyReturn.run();
                                return;
                            }
                            // Restoration may teleport synchronously. Resolve the destination life only afterwards.
                            if (resourceManager.isCustodyPending(uuid) || !resourceManager.hasActiveEntry(uuid)
                                    || (data!=null && data.generation()!=characterManager.generation(uuid))
                                    || (established && !combat.completeAliveJoin(online,key))
                                    || !currentConnection.getAsBoolean()
                                    || !combat.finishSkillJoin(online,key,skillLife,established)) {
                                if (currentConnection.getAsBoolean())
                                    online.kick(net.kyori.adventure.text.Component.text(
                                            "Chưa thể xác nhận trạng thái nhân vật. Vui lòng đăng nhập lại."));
                                return;
                            }
                            if (deferred && established) plugin.getWeapons().observeAliveJoin(online, data, joinEpoch);
                            if (result.outcome() == JoinOutcome.NEW_PLAYER_PRE_RACE || data == null || !data.hasRace()) {
                                online.sendMessage(MessageUtils.info(
                                        "Chào mừng đến với ASHEN REALMS: THE ETERNAL TOWER! Hãy chọn Chủng tộc của bạn."));
                                plugin.getServer().getScheduler().runTaskLater(plugin, () -> {
                                    if (currentConnection.getAsBoolean() && combat.life().alive(key) && !player.isDead()
                                            && !resourceManager.isCustodyPending(uuid) && resourceManager.hasActiveEntry(uuid)
                                            && characterManager.getCached(uuid).filter(CharacterData::hasRace).isEmpty())
                                        guiManager.openRaceSelection(player);
                                }, 10L);
                                return;
                            }

                            if (!deferred && online == player && data.generation() > 0
                                    && data.generation() == characterManager.generation(uuid)) {
                                plugin.getWeapons().joined(online, data.generation(), joinEpoch);
                            }
                            String raceName = data.getRace().getDisplayName();
                            plugin.getIdentity().loaded(online);
                            String className = data.hasPlayerClass()
                                    ? data.getPlayerClass().getDisplayName()
                                    : "Chưa chọn";
                            online.sendMessage(MessageUtils.success(
                                    "Chào mừng trở lại, " + online.getName() + "! [Race: " + raceName
                                            + " | Class: " + className
                                            + " | Level " + data.getLevel() + "]"));
                            if (!deferred && plugin.getBlacksmithGui() != null) {
                                plugin.getBlacksmithGui().reconcilePendingDeliveriesForPlayer(online);
                            }
                        };
                        if (!deferred) { admit.run(); return; }
                        Runnable deny = () -> {
                            if (currentConnection.getAsBoolean())
                                online.kick(net.kyori.adventure.text.Component.text(
                                        "Chưa xác minh được trang bị. Vui lòng liên hệ quản trị viên để đối soát."));
                        };
                        try {
                            var gate = resourceManager.beginCustody(uuid,data.generation(),joinEpoch);
                            if (!resourceManager.finishOpening(uuid,joinEpoch)) { deny.run(); return; }
                            var expired = new java.util.concurrent.atomic.AtomicBoolean();
                            BooleanSupplier currentGate = () -> !expired.get() && currentConnection.getAsBoolean()
                                    && combat.joinCurrent(key,skillLife)
                                    && resourceManager.currentCustody(gate);
                            BooleanSupplier valid = () -> currentGate.getAsBoolean() && !player.isDead();
                            plugin.getServer().getScheduler().runTaskLater(plugin, () -> {
                                expired.set(true);
                                if (resourceManager.currentCustody(gate)) deny.run();
                            }, 200L);
                            // Vanilla may have saved a dead body before the committed revision reached its stack.
                            // Keep custody closed across synchronous Paper respawn and recheck its session.
                            if(managedDeadJoin && player.isDead() && combat.towerRecovery(player.getWorld())
                                    && (!currentGate.getAsBoolean() || data.generation()!=characterManager.generation(uuid)
                                    || combat.recoveryPoint(player,data)==null)){
                                if(currentConnection.getAsBoolean())online.kick(net.kyori.adventure.text.Component.text(
                                        "Chưa có điểm hồi sinh an toàn. Vui lòng báo quản trị viên."));
                                return;
                            }
                            if (!prepareBody(managedDeadJoin, combat.managed(player.getWorld()), currentGate,
                                    player::isDead, () -> player.spigot().respawn())) {
                                deny.run();
                                return;
                            }
                            var blacksmith=plugin.getBlacksmithGui();
                            if (blacksmith==null) { deny.run(); return; }
                            blacksmith.reconcilePendingDeliveriesForPlayer(online)
                                    .whenComplete((ids,error) -> combat.dispatch(() -> {
                                        if (error != null || !valid.getAsBoolean()) { deny.run(); return; }
                                        plugin.getWeapons().verifyJoin(gate,valid,admit,deny);
                                    }));
                        } catch (RuntimeException unsafe) { deny.run(); }
                        },denyReturn);
                    });
                });
    }

    static boolean prepareBody(boolean deadAtJoin, boolean managed, BooleanSupplier current,
                               BooleanSupplier dead, Runnable respawn) {
        if (!current.getAsBoolean()) return false;
        if (!dead.getAsBoolean()) return true;
        if (!deadAtJoin || !managed) return false;
        respawn.run();
        return current.getAsBoolean() && !dead.getAsBoolean();
    }

    /**
     * Executes the pure-Java async join pipeline cleanly off Paper's Main Thread without Bukkit calls:
     * loads {@link CharacterData}, computes {@link CharacterStats}, and restores/initializes {@link ResourceManager}.
     *
     * <p>If database loading fails or the session is invalidated mid-flight, no fake non-persisted
     * resource entry is created (FIX A2).
     * The supplied session check must be pure Java and must not call Bukkit APIs; this pipeline may
     * invoke it from {@code ashen-db-worker}.
     */
    public CompletableFuture<JoinLoadResult> completeJoinAsync(
            UUID uuid,
            String username,
            BooleanSupplier stillOnlineCheck
    ) {
        return completeJoinAsync(uuid, username, UNBOUND_SESSION_EPOCH, stillOnlineCheck);
    }

    CompletableFuture<JoinLoadResult> completeJoinAsync(
            UUID uuid,
            String username,
            long joinEpoch,
            BooleanSupplier stillOnlineCheck
    ) {
        Objects.requireNonNull(uuid, "uuid must not be null");
        Objects.requireNonNull(username, "username must not be null");
        Objects.requireNonNull(stillOnlineCheck, "stillOnlineCheck must not be null");

        return completeJoinAsync(characterManager.loadPlayer(uuid, username), uuid, joinEpoch, false, stillOnlineCheck);
    }

    static boolean needsAdmission(boolean managedDeadJoin, boolean established,
                                  com.ashenrealms.rpg.items.EquipmentLoadout loadout) {
        // A saved dead body needs a guarded respawn even without an item to reconcile.
        return (managedDeadJoin && established) || PaperWeapons.needsCustody(loadout);
    }

    private CompletableFuture<JoinLoadResult> completeJoinAsync(
            CompletableFuture<java.util.Optional<CharacterData>> load, UUID uuid, long joinEpoch, boolean managedDeadJoin,
            BooleanSupplier stillOnlineCheck) {
        return load.thenCompose(dataOpt -> {
                    if (!stillOnlineCheck.getAsBoolean() || !characterManager.isOnlineSession(uuid)) {
                        if (statManager != null) {
                            statManager.invalidateIfEpoch(uuid, joinEpoch);
                        }
                        return CompletableFuture.completedFuture(
                                new JoinLoadResult(JoinOutcome.SESSION_INVALIDATED, null, null));
                    }

                    CharacterData data = dataOpt != null ? dataOpt.orElse(null) : null;
                    boolean persistedCharacter = (data != null);

                    CompletableFuture<Void> equipmentLoadFuture = (persistedCharacter
                            && databaseManager != null
                            && equipmentManager != null
                            && equipmentRepository != null
                            && itemRepository != null)
                            ? databaseManager.forGeneration(uuid,data.generation(),conn -> {
                                if (stillOnlineCheck.getAsBoolean() && characterManager.isOnlineSession(uuid))
                                {
                                    var loaded = equipmentManager.loadFromDatabase(conn,equipmentRepository,itemRepository,uuid);
                                    if (plugin != null && loaded.weapon().isEmpty() &&
                                            equipmentRepository.findEquippedByOwner(conn,uuid).containsKey(com.ashenrealms.rpg.items.EquipmentSlot.WEAPON))
                                        throw new java.sql.SQLException("Unresolved weapon");
                                }
                                return null;
                            })
                            : CompletableFuture.completedFuture(null);

                    return equipmentLoadFuture.thenCompose(ignored -> {
                        if (!stillOnlineCheck.getAsBoolean() || !characterManager.isOnlineSession(uuid)) {
                            if (equipmentManager != null && (joinEpoch==UNBOUND_SESSION_EPOCH ||
                                        !characterManager.isOnlineSession(uuid) || isCurrentSession(uuid,joinEpoch))) {
                                equipmentManager.invalidate(uuid);
                            }
                            if (statManager != null) {
                                statManager.invalidateIfEpoch(uuid, joinEpoch);
                            }
                            return CompletableFuture.completedFuture(
                                    new JoinLoadResult(JoinOutcome.SESSION_INVALIDATED, null, null));
                        }

                        if (plugin != null && persistedCharacter && equipmentManager != null &&
                                needsAdmission(managedDeadJoin, data.hasRace(), equipmentManager.getLoadout(uuid)))
                            return CompletableFuture.completedFuture(new JoinLoadResult(JoinOutcome.CUSTODY_PENDING,data,null));

                        if (plugin != null && joinEpoch != UNBOUND_SESSION_EPOCH &&
                                !resourceManager.finishOpening(uuid,joinEpoch))
                            return CompletableFuture.completedFuture(new JoinLoadResult(JoinOutcome.SESSION_INVALIDATED,null,null));
                        if (statManager != null) {
                            CharacterStats stats = persistedCharacter
                                    ? statManager.recalculate(data, joinEpoch)
                                    : statManager.recalculateUnassigned(uuid, joinEpoch);
                            if (!stillOnlineCheck.getAsBoolean() || !characterManager.isOnlineSession(uuid)) {
                                if (equipmentManager != null && (joinEpoch==UNBOUND_SESSION_EPOCH ||
                                        !characterManager.isOnlineSession(uuid) || isCurrentSession(uuid,joinEpoch))) {
                                    equipmentManager.invalidate(uuid);
                                }
                                statManager.invalidateIfEpoch(uuid, joinEpoch);
                                return CompletableFuture.completedFuture(
                                        new JoinLoadResult(JoinOutcome.SESSION_INVALIDATED, null, null));
                            }
                            if (resourceManager != null) {
                                return resourceManager.loadOrInitializeAsync(uuid, stats, persistedCharacter, data==null ? 0 : data.generation())
                                        .thenApply(resources -> {
                                            if (resources == null || !stillOnlineCheck.getAsBoolean()
                                                    || !characterManager.isOnlineSession(uuid)) {
                                                boolean untrackedSessionInvalidated = joinEpoch == UNBOUND_SESSION_EPOCH
                                                        && !stillOnlineCheck.getAsBoolean();
                                                if (resources != null && (!characterManager.isOnlineSession(uuid)
                                                        || untrackedSessionInvalidated)) {
                                                    resourceManager.unloadAndSaveAsync(uuid);
                                                }
                                                if (equipmentManager != null && (joinEpoch==UNBOUND_SESSION_EPOCH ||
                                        !characterManager.isOnlineSession(uuid) || isCurrentSession(uuid,joinEpoch))) {
                                                    equipmentManager.invalidate(uuid);
                                                }
                                                if (statManager != null) {
                                                    statManager.invalidateIfEpoch(uuid, joinEpoch);
                                                }
                                                return new JoinLoadResult(JoinOutcome.SESSION_INVALIDATED, null, null);
                                            }
                                            return new JoinLoadResult(
                                                    persistedCharacter ? JoinOutcome.LOADED : JoinOutcome.NEW_PLAYER_PRE_RACE,
                                                    data,
                                                    null
                                            );
                                        });
                            }
                        }

                        return CompletableFuture.completedFuture(new JoinLoadResult(
                                persistedCharacter ? JoinOutcome.LOADED : JoinOutcome.NEW_PLAYER_PRE_RACE,
                                data,
                                null
                        ));
                    });
                })
                .exceptionally(throwable -> {
                    if (statManager != null) {
                        statManager.invalidateIfEpoch(uuid, joinEpoch);
                    }
                    // Never synthesize a non-persisted full-resource fallback entry after a failed load.
                    return new JoinLoadResult(JoinOutcome.LOAD_FAILED, null, throwable);
                });
    }

    @EventHandler(priority = EventPriority.NORMAL)
    public void onPlayerQuit(PlayerQuitEvent event) {
        retire(event.getPlayer());
    }

    public void retire(Player player) {
        UUID uuid = player.getUniqueId();
        Long epoch = connectionEpochs.remove(player);
        if (epoch==null || !isCurrentSession(uuid,epoch)) return;
        resourceManager.finishOpening(uuid,epoch);
        plugin.getWeapons().quit(uuid, epoch);
        plugin.getCombat().quit(new SessionKey(uuid, epoch));
        if (plugin.getIdentity()!=null) plugin.getIdentity().quit(uuid,epoch);
        characterManager.unloadPlayer(uuid, epoch);
        guiManager.clearPending(uuid);
        if (resourceManager != null) {
            resourceManager.unloadAndSaveAsync(uuid);
        }
        if (equipmentManager != null) {
            equipmentManager.invalidate(uuid);
        }
        if (statManager != null) {
            statManager.invalidate(uuid);
        }
    }

    private long advanceSessionEpoch(UUID uuid) {
        return characterManager.sessions().beginSession(uuid).sessionEpoch();
    }

    private boolean isCurrentSession(UUID uuid, long expectedEpoch) {
        return characterManager.sessions().isCurrent(uuid, expectedEpoch);
    }
}
