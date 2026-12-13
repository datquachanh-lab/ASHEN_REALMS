package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.appearance.R4Roster.Gender;
import com.ashenrealms.rpg.utils.ItemBuilder;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.Material;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.utils.MessageUtils;
import org.bukkit.NamespacedKey;
import org.bukkit.entity.Player;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataType;

import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.logging.Level;

/**
 * Coordinates opening selection GUIs and dispatching asynchronous Race/Class persistence
 * with strict server-side slot, holder, session, and progression validation.
 */
public final class GuiManager {

    private final AshenRPG plugin;
    private final CharacterManager characterManager;
    private final StatManager statManager;
    private final ResourceManager resourceManager;
    private final NamespacedKey raceKey;
    private final NamespacedKey genderKey;
    private final NamespacedKey classKey;
    private final Set<UUID> pendingSelections = ConcurrentHashMap.newKeySet();
    private final Map<UUID, AshenGuiHolder.GuiType> openGuis = new ConcurrentHashMap<>();

    public GuiManager(AshenRPG plugin, CharacterManager characterManager) {
        this(plugin, characterManager, null, null);
    }

    public GuiManager(
            AshenRPG plugin,
            CharacterManager characterManager,
            StatManager statManager,
            ResourceManager resourceManager
    ) {
        this.plugin = plugin;
        this.characterManager = characterManager;
        this.statManager = statManager;
        this.resourceManager = resourceManager;
        this.raceKey = new NamespacedKey(plugin, "race_id");
        this.genderKey = new NamespacedKey(plugin, "r4_choice");
        this.classKey = new NamespacedKey(plugin, "class_id");
    }

    public boolean openRaceSelection(Player player) {
        UUID uuid = player.getUniqueId();
        if (characterManager.isLoading(uuid)) {
            player.sendMessage(MessageUtils.warn(SelectionResult.CHARACTER_NOT_LOADED.getMessage()));
            return false;
        }
        if (pendingSelections.contains(uuid)) {
            player.sendMessage(MessageUtils.info("Yêu cầu chọn Chủng tộc của bạn đang được xử lý..."));
            return false;
        }

        Optional<CharacterData> cached = characterManager.getCached(uuid);
        if (cached.isPresent() && cached.get().hasRace()) {
            player.sendMessage(MessageUtils.warn("Bạn đã chọn Chủng tộc ("
                    + cached.get().getRace().getDisplayName() + ") trước đó."));
            return false;
        }

        openGuis.put(uuid, AshenGuiHolder.GuiType.RACE_SELECTION);
        player.openInventory(RaceSelectionGui.create(raceKey));
        return true;
    }

    public void openGenderSelection(Player player) {
        var service = plugin.getAppearance();
        UUID id = player.getUniqueId();
        var data = characterManager.getCached(id).filter(CharacterData::hasRace);
        if (service == null || characterManager.isLoading(id) || data.isEmpty() || pendingSelections.contains(id)) {
            player.sendMessage(MessageUtils.warn("Cần tải nhân vật và chọn tộc trước bằng /ashen race."));
            return;
        }
        var holder = new AshenGuiHolder(AshenGuiHolder.GuiType.GENDER_SELECTION);
        var inventory = plugin.getServer().createInventory(holder, 27,
                Component.text(data.get().getRace().getDisplayName() + " • Chọn giới tính", NamedTextColor.GOLD));
        holder.setInventory(inventory);
        var current = service.gender(player);
        for (Gender gender : Gender.values()) {
            inventory.setItem(gender.slot, ItemBuilder.of(gender == Gender.MALE ? Material.LAPIS_LAZULI : Material.AMETHYST_SHARD)
                    .name(Component.text(gender.label + (current.orElse(null) == gender ? " ✓" : ""), NamedTextColor.AQUA))
                    .lore(java.util.List.of(Component.text("Chỉ thay đổi ngoại hình R4", NamedTextColor.GRAY)))
                    .persistentString(genderKey, gender.encode(data.get().getCreatedAt()))
                    .build());
        }
        player.openInventory(inventory);
        openGuis.put(id, AshenGuiHolder.GuiType.GENDER_SELECTION);
    }

    public void handleGenderClick(Player player, int slot, ItemStack item) {
        if (plugin.getAppearance() == null || !isValidOpenGui(player, AshenGuiHolder.GuiType.GENDER_SELECTION)
                || item == null || !item.hasItemMeta()) return;
        var data = characterManager.getCached(player.getUniqueId()).filter(CharacterData::hasRace);
        if (data.isEmpty()) return;
        String value = item.getItemMeta().getPersistentDataContainer().get(genderKey, PersistentDataType.STRING);
        var menu = player.getOpenInventory().getTopInventory().getHolder();
        Gender.stored(value, data.get().getCreatedAt()).filter(g -> g.slot == slot).ifPresent(g ->
                plugin.getServer().getScheduler().runTask(plugin, () -> {
                    if (!isValidOpenGui(player, AshenGuiHolder.GuiType.GENDER_SELECTION)
                            || player.getOpenInventory().getTopInventory().getHolder() != menu
                            || characterManager.getCached(player.getUniqueId()).filter(latest ->
                                    latest.getCreatedAt() == data.get().getCreatedAt()
                                            && latest.getRace() == data.get().getRace()).isEmpty()) return;
                    player.closeInventory();
                    plugin.getAppearance().select(player, g);
                }));
    }

    public boolean openClassSelection(Player player) {
        UUID uuid = player.getUniqueId();
        if (characterManager.isLoading(uuid)) {
            player.sendMessage(MessageUtils.warn(SelectionResult.CHARACTER_NOT_LOADED.getMessage()));
            return false;
        }
        if (pendingSelections.contains(uuid)) {
            player.sendMessage(MessageUtils.info("Yêu cầu chọn Class của bạn đang được xử lý..."));
            return false;
        }

        Optional<CharacterData> cached = characterManager.getCached(uuid);
        SelectionResult eligibility = characterManager.canSelectClass(cached.orElse(null));
        if (!eligibility.isSuccess()) {
            player.sendMessage(MessageUtils.warn(eligibility.getMessage()));
            return false;
        }

        openGuis.put(uuid, AshenGuiHolder.GuiType.CLASS_SELECTION);
        player.openInventory(ClassSelectionGui.create(classKey));
        return true;
    }

    public void handleRaceClick(Player player, int rawSlot, ItemStack clickedItem) {
        UUID uuid = player.getUniqueId();
        if (!isValidOpenGui(player, AshenGuiHolder.GuiType.RACE_SELECTION)) {
            return;
        }
        if (characterManager.isLoading(uuid)) {
            player.sendMessage(MessageUtils.warn(SelectionResult.CHARACTER_NOT_LOADED.getMessage()));
            return;
        }

        Optional<Race> slotRaceOpt = RaceSelectionGui.getRaceForSlot(rawSlot);
        if (slotRaceOpt.isEmpty() || clickedItem == null || !clickedItem.hasItemMeta()) {
            return;
        }

        ItemMeta meta = clickedItem.getItemMeta();
        String raceId = meta.getPersistentDataContainer().get(raceKey, PersistentDataType.STRING);
        Optional<Race> pdcRaceOpt = Race.fromId(raceId);
        if (pdcRaceOpt.isEmpty() || pdcRaceOpt.get() != slotRaceOpt.get()) {
            player.sendMessage(MessageUtils.error(SelectionResult.INVALID_SELECTION.getMessage()));
            return;
        }

        Optional<CharacterData> cached = characterManager.getCached(uuid);
        if (cached.isPresent() && cached.get().hasRace()) {
            player.closeInventory();
            player.sendMessage(MessageUtils.warn(SelectionResult.ALREADY_SELECTED.getMessage()));
            return;
        }

        if (!pendingSelections.add(uuid)) {
            return;
        }

        Race chosenRace = slotRaceOpt.get();
        openGuis.remove(uuid);
        player.closeInventory();
        player.sendMessage(MessageUtils.info("Đang lưu lựa chọn Chủng tộc " + chosenRace.getDisplayName() + "..."));

        characterManager.selectRace(uuid, player.getName(), chosenRace).whenComplete((result, throwable) -> {
            pendingSelections.remove(uuid);
            if (!plugin.isEnabled()) {
                return;
            }
            plugin.getServer().getScheduler().runTask(plugin, () -> {
                if (!plugin.isEnabled() || !player.isOnline()) {
                    return;
                }
                if (throwable != null || result == null) {
                    plugin.getLogger().log(Level.SEVERE, "Async race selection failed for " + uuid, throwable);
                    player.sendMessage(MessageUtils.error(SelectionResult.DATABASE_ERROR.getMessage()));
                    return;
                }
                if (result.isSuccess()) {
                    recalculateAndSavePersistedResources(uuid);
                    if (plugin.getAppearance() != null) plugin.getAppearance().loaded(player, true);
                    player.sendMessage(MessageUtils.success(
                            "Bạn đã chọn Chủng tộc " + chosenRace.getDisplayName()
                                    + " (Tầng " + chosenRace.getHomeFloor() + " - " + chosenRace.getHomeRegion() + ")."));
                    player.sendMessage(MessageUtils.info(
                            "Gõ /ashen profile để xem nhân vật, hoặc /ashen class sau khi hoàn thành hướng dẫn Tầng 1."));
                } else {
                    player.sendMessage(MessageUtils.error(result.getMessage()));
                }
            });
        });
    }

    public void handleClassClick(Player player, int rawSlot, ItemStack clickedItem) {
        UUID uuid = player.getUniqueId();
        if (!isValidOpenGui(player, AshenGuiHolder.GuiType.CLASS_SELECTION)) {
            return;
        }
        if (characterManager.isLoading(uuid)) {
            player.sendMessage(MessageUtils.warn(SelectionResult.CHARACTER_NOT_LOADED.getMessage()));
            return;
        }

        Optional<PlayerClass> slotClassOpt = ClassSelectionGui.getClassForSlot(rawSlot);
        if (slotClassOpt.isEmpty() || clickedItem == null || !clickedItem.hasItemMeta()) {
            return;
        }

        ItemMeta meta = clickedItem.getItemMeta();
        String classId = meta.getPersistentDataContainer().get(classKey, PersistentDataType.STRING);
        Optional<PlayerClass> pdcClassOpt = PlayerClass.fromId(classId);
        if (pdcClassOpt.isEmpty() || pdcClassOpt.get() != slotClassOpt.get()) {
            player.sendMessage(MessageUtils.error(SelectionResult.INVALID_SELECTION.getMessage()));
            return;
        }

        SelectionResult preCheck = characterManager.canSelectClass(characterManager.getCached(uuid).orElse(null));
        if (!preCheck.isSuccess()) {
            player.closeInventory();
            player.sendMessage(MessageUtils.warn(preCheck.getMessage()));
            return;
        }

        if (!pendingSelections.add(uuid)) {
            return;
        }

        PlayerClass chosenClass = slotClassOpt.get();
        openGuis.remove(uuid);
        player.closeInventory();
        player.sendMessage(MessageUtils.info("Đang lưu lựa chọn Class " + chosenClass.getDisplayName() + "..."));

        characterManager.selectClass(uuid, chosenClass).whenComplete((result, throwable) -> {
            pendingSelections.remove(uuid);
            if (!plugin.isEnabled()) {
                return;
            }
            plugin.getServer().getScheduler().runTask(plugin, () -> {
                if (!plugin.isEnabled() || !player.isOnline()) {
                    return;
                }
                if (throwable != null || result == null) {
                    plugin.getLogger().log(Level.SEVERE, "Async class selection failed for " + uuid, throwable);
                    player.sendMessage(MessageUtils.error(SelectionResult.DATABASE_ERROR.getMessage()));
                    return;
                }
                if (result.isSuccess()) {
                    recalculateAndSavePersistedResources(uuid);
                    player.sendMessage(MessageUtils.success(
                            "Bạn đã gia nhập Class " + chosenClass.getDisplayName()
                                    + " (" + chosenClass.getArchetype() + ")."));
                    player.sendMessage(MessageUtils.info("Gõ /ashen profile để kiểm tra thông tin nhân vật."));
                } else {
                    player.sendMessage(MessageUtils.error(result.getMessage()));
                }
            });
        });
    }

    public void onGuiClosed(UUID uuid) {
        if (uuid != null) {
            openGuis.remove(uuid);
        }
    }

    public boolean isSelectionPending(UUID uuid) {
        return uuid != null && pendingSelections.contains(uuid);
    }

    public void clearPending(UUID uuid) {
        if (uuid != null) {
            openGuis.remove(uuid);
            pendingSelections.remove(uuid);
        }
    }

    private boolean isValidOpenGui(Player player, AshenGuiHolder.GuiType expectedType) {
        if (!player.isOnline()) {
            return false;
        }
        if (openGuis.get(player.getUniqueId()) != expectedType) {
            return false;
        }
        InventoryHolder holder = player.getOpenInventory().getTopInventory().getHolder();
        return holder instanceof AshenGuiHolder ashenHolder && ashenHolder.getGuiType() == expectedType;
    }

    private void recalculateAndSyncResources(UUID uuid) {
        if (statManager == null) {
            return;
        }
        Optional<CharacterData> latest = characterManager.getCached(uuid);
        CharacterStats stats = latest.map(statManager::recalculate)
                .orElseGet(() -> statManager.recalculateUnassigned(uuid));
        if (resourceManager != null) {
            resourceManager.initializeOrSync(uuid, stats);
            if (resourceManager.isDirty(uuid)) {
                resourceManager.savePlayerAsync(uuid);
            }
        }
    }

    private void recalculateAndSavePersistedResources(UUID uuid) {
        if (statManager == null) {
            return;
        }
        Optional<CharacterData> latest = characterManager.getCached(uuid);
        CharacterStats stats = latest.map(statManager::recalculate)
                .orElseGet(() -> statManager.recalculateUnassigned(uuid));
        if (resourceManager != null) {
            resourceManager.markPersistedAndSaveAsync(uuid, stats);
        }
    }
}
