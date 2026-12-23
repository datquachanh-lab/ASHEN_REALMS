package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.items.EquipmentCategory;
import com.ashenrealms.rpg.crafting.CraftingRecipe;
import com.ashenrealms.rpg.crafting.CraftingRecipeRegistry;
import com.ashenrealms.rpg.crafting.DualMaterialCraftingEngine;
import com.ashenrealms.rpg.crafting.EnhancementConfig;
import com.ashenrealms.rpg.crafting.EquipmentRepairService;
import com.ashenrealms.rpg.crafting.RuneInfusionService;
import com.ashenrealms.rpg.crafting.StoneFusionEngine;
import com.ashenrealms.rpg.crafting.TierUpgradeEngine;
import com.ashenrealms.rpg.crafting.TransactionCoordinator;
import com.ashenrealms.rpg.crafting.TransactionCoordinator.DeliveryResult;
import com.ashenrealms.rpg.database.CraftingBalances;
import com.ashenrealms.rpg.database.UpgradeQuote;
import com.ashenrealms.rpg.database.ItemTransactionLedger;
import com.ashenrealms.rpg.items.EquipmentManager;
import com.ashenrealms.rpg.items.EquipmentSlot;
import com.ashenrealms.rpg.items.ItemInstance;
import com.ashenrealms.rpg.items.ItemRegistry;
import com.ashenrealms.rpg.items.ItemTemplate;
import com.ashenrealms.rpg.items.MaterialDefinition;
import com.ashenrealms.rpg.items.RuneDefinition;
import com.ashenrealms.rpg.items.EquipmentStatProvider;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.items.Rarity;
import com.ashenrealms.rpg.listeners.PaperAssetResolver;
import com.ashenrealms.rpg.listeners.PaperAssetResolver.DeliveryPresence;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.stats.StatType;
import com.ashenrealms.rpg.utils.ItemBuilder;
import com.ashenrealms.rpg.utils.MessageUtils;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextColor;
import net.kyori.adventure.text.format.TextDecoration;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.entity.Player;
import org.bukkit.event.inventory.ClickType;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemFlag;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.PersistentDataType;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * High Fantasy Blacksmith GUI (#49352D) with server-side slot authority,
 * anti-duplicate-click protection, and non-mutating Stat Preview.
 */
public final class BlacksmithGui {

    public static final int INVENTORY_SIZE = 54;
    public static final int ACTION_SLOT = 40;
    static final int FIRST_PREVIEW = 38;
    static final int SECOND_PREVIEW = 42;
    public static final TextColor HEADER_HEX = TextColor.color(0x49352D);
    public static final TextColor GOLD_ACCENT = EquipmentLabel.GOLD;

    public enum Tab {
        CRAFT_T1(0, "Rèn T1", Material.ANVIL),
        TIER_UPGRADE(1, "Nâng bậc", Material.SMITHING_TABLE),
        REPAIR(2, "Sửa chữa", Material.GRINDSTONE),
        RUNE_INFUSION(3, "Khảm rune", Material.ENCHANTING_TABLE),
        STONE_FUSION(4, "Ghép đá 5:1", Material.AMETHYST_CLUSTER),
        STAT_PREVIEW(5, "Xem chỉ số", Material.SPYGLASS);

        private final int slot;
        private final String label;
        private final Material icon;

        Tab(int slot, String label, Material icon) {
            this.slot = slot;
            this.label = label;
            this.icon = icon;
        }

        public int slot() {
            return slot;
        }

        public String label() {
            return label;
        }

        public Material icon() {
            return icon;
        }
    }

    public static final class SessionState {
        private long generation;
        private long epoch;
        private Tab activeTab = Tab.CRAFT_T1;
        private String selectedRecipeId;
        private String selectedToken;
        private String selectedRuneId;
        private Tier selectedFusionSourceTier = Tier.T1;
        private String feedback;
        private UUID lastAction;

        // Main thread only. One wallet read per open menu at a time. A → B → A is three selections.
        private Object priceVersion = new Object();
        private record PriceRead(Object selection) {}
        private PriceRead readingPrice;
        private CraftingBalances balances;
        private boolean priceUnavailable;

        private void invalidatePrice() {
            priceVersion = new Object();
            balances = null;
            priceUnavailable = false;
        }

        Object startOverviewRead() {
            if (activeTab != Tab.TIER_UPGRADE || selectedToken != null || readingPrice != null || lastAction != null)
                return null;
            readingPrice = new PriceRead(priceVersion);
            return readingPrice;
        }

        Object startPriceRead() {
            boolean selected = activeTab == Tab.CRAFT_T1 && selectedRecipeId != null
                    || activeTab == Tab.TIER_UPGRADE && selectedToken != null
                    || activeTab == Tab.STONE_FUSION && !selectedFusionSourceTier.isMax();
            if (readingPrice != null || lastAction != null || !selected)
                return null;
            readingPrice = new PriceRead(priceVersion);
            return readingPrice;
        }

        boolean consumePriceRead(Object version) {
            if (version == null || version != readingPrice) return false;
            boolean current = readingPrice.selection() == priceVersion;
            readingPrice = null;
            return current;
        }

        boolean finishPriceRead(Object version, CraftingBalances result) {
            if (!consumePriceRead(version)) return false;
            balances = result;
            priceUnavailable = result == null;
            return true;
        }

        void beginAction(UUID id) { invalidatePrice(); lastAction = id; }
        boolean acceptFeedback(SessionState visible, UUID id) {
            if (this != visible || id == null || !id.equals(lastAction)) return false;
            lastAction = null;
            return true;
        }

        public Tab activeTab() { return activeTab; }
        public void setActiveTab(Tab tab) {
            invalidatePrice();
            selectedToken = null;
            selectedRuneId = null;
            lastAction = null;
            this.activeTab = Objects.requireNonNull(tab);
        }
        public String selectedRecipeId() { return selectedRecipeId; }
        public void setSelectedRecipeId(String id) { invalidatePrice(); this.selectedRecipeId = id; }
        static String token(ItemInstance item) {
            return "item:" + item.instanceId() + ":" + item.revision() + ":" + item.generation();
        }

        ItemInstance resolve(UUID owner, Map<EquipmentSlot, ItemInstance> slots) {
            if (selectedToken == null) return null;
            ItemInstance match = null;
            for (ItemInstance item : slots.values()) {
                if (!selectedToken.equals(token(item))) continue;
                if (match != null || !item.isOwnedBy(owner) || item.generation() != generation) {
                    selectedToken = null;
                    return null;
                }
                match = item;
            }
            if (match == null) selectedToken = null;
            return match;
        }

        public String selectedRuneId() { return selectedRuneId; }
        public void setSelectedRuneId(String id) { this.selectedRuneId = id; }
        public Tier selectedFusionSourceTier() { return selectedFusionSourceTier; }
        public void setSelectedFusionSourceTier(Tier tier) {
            invalidatePrice();
            this.selectedFusionSourceTier = Objects.requireNonNull(tier);
        }
        public String feedback() { return feedback; }
        public void setFeedback(String feedback) { this.feedback = feedback; }
    }

    private static final int[] CONTENT_SLOTS = {
            10, 11, 12, 13, 14, 15, 16,
            19, 20, 21, 22, 23, 24, 25,
            28, 29, 30, 31, 32, 33, 34
    };

    private final AshenRPG plugin;
    private final CharacterManager characterManager;
    private final ItemRegistry itemRegistry;
    private final CraftingRecipeRegistry recipeRegistry;
    private final EnhancementConfig enhancementConfig;
    private final EquipmentManager equipmentManager;
    private final StatManager statManager;
    private final TransactionCoordinator coordinator;
    private final DualMaterialCraftingEngine craftingEngine;
    private final TierUpgradeEngine upgradeEngine;
    private final StoneFusionEngine fusionEngine;
    private final EquipmentRepairService repairService;
    private final RuneInfusionService runeService;
    private final NamespacedKey actionKey;
    private final NamespacedKey itemInstanceKey;
    private final NamespacedKey itemTemplateKey;
    private final NamespacedKey itemRevisionKey;
    private final ForgeWindows<Player,AshenGuiHolder> windows = new ForgeWindows<>();

    public BlacksmithGui(
            AshenRPG plugin,
            CharacterManager characterManager,
            ItemRegistry itemRegistry,
            CraftingRecipeRegistry recipeRegistry,
            EnhancementConfig enhancementConfig,
            EquipmentManager equipmentManager,
            StatManager statManager,
            TransactionCoordinator coordinator,
            DualMaterialCraftingEngine craftingEngine,
            TierUpgradeEngine upgradeEngine,
            StoneFusionEngine fusionEngine,
            EquipmentRepairService repairService,
            RuneInfusionService runeService
    ) {
        this.plugin = Objects.requireNonNull(plugin);
        this.characterManager = Objects.requireNonNull(characterManager);
        this.itemRegistry = Objects.requireNonNull(itemRegistry);
        this.recipeRegistry = Objects.requireNonNull(recipeRegistry);
        this.enhancementConfig = Objects.requireNonNull(enhancementConfig);
        this.equipmentManager = Objects.requireNonNull(equipmentManager);
        this.statManager = statManager;
        this.coordinator = Objects.requireNonNull(coordinator);
        this.craftingEngine = Objects.requireNonNull(craftingEngine);
        this.upgradeEngine = Objects.requireNonNull(upgradeEngine);
        this.fusionEngine = Objects.requireNonNull(fusionEngine);
        this.repairService = Objects.requireNonNull(repairService);
        this.runeService = Objects.requireNonNull(runeService);
        this.actionKey = new NamespacedKey(plugin, "blacksmith_action");
        this.itemInstanceKey = new NamespacedKey(plugin, "item_instance_id");
        this.itemTemplateKey = new NamespacedKey(plugin, "item_template_id");
        this.itemRevisionKey = new NamespacedKey(plugin, "item_revision");
    }

    public static boolean isAllowedClick(ClickType clickType) {
        return clickType == ClickType.LEFT || clickType == ClickType.RIGHT;
    }

    public static Optional<Tab> getTabForSlot(int rawSlot) {
        for (Tab tab : Tab.values()) {
            if (tab.slot() == rawSlot) {
                return Optional.of(tab);
            }
        }
        return Optional.empty();
    }

    public static boolean isActionSlot(int rawSlot) {
        return rawSlot == ACTION_SLOT;
    }

    public static int contentSlotCount() {
        return CONTENT_SLOTS.length;
    }

    public List<String> templateIds() {
        return recipeRegistry.getRecipes().values().stream().map(CraftingRecipe::templateId).distinct().sorted().toList();
    }

    /** Only suggest a weapon if both materials come from floor 1 and its price is unambiguous. */
    static Optional<CraftingRecipe> starter(PlayerClass role, ItemRegistry items, CraftingRecipeRegistry recipes) {
        if (role == null) return Optional.empty();
        return recipes.getRecipes().values().stream()
                .filter(r -> items.findTemplate(r.templateId())
                        .filter(t -> t.slot() == EquipmentSlot.WEAPON && t.isAllowedForClass(role.getId())).isPresent())
                .filter(r -> items.findMaterial(r.materialAId()).filter(m -> m.floor() == 1).isPresent()
                        && items.findMaterial(r.materialBId()).filter(m -> m.floor() == 1).isPresent())
                .filter(r -> recipes.getRecipes().values().stream()
                        .filter(other -> r.templateId().equals(other.templateId())).limit(2).count() == 1)
                .min(java.util.Comparator.comparingLong(CraftingRecipe::goldCost).thenComparing(CraftingRecipe::id));
    }

    // Read-only preview from the current character snapshot. Crafting rechecks all balances.
    List<Component> classPreview(PlayerClass role, long gold) {
        return classPreview(role, gold, itemRegistry, recipeRegistry);
    }

    static List<Component> classPreview(PlayerClass role, long gold, ItemRegistry items,
                                        CraftingRecipeRegistry recipes) {
        return starter(role, items, recipes).map(recipe -> List.<Component>of(
                Component.text("Rèn " + items.requireTemplate(recipe.templateId()).displayName() + " [T1]",
                        NamedTextColor.AQUA),
                Component.text(costLine("Vàng", gold, recipe.goldCost()),
                        gold < recipe.goldCost() ? NamedTextColor.YELLOW : NamedTextColor.WHITE)
        )).orElseGet(List::of);
    }

    static String equipmentRestriction(ItemTemplate template, PlayerClass role) {
        if (template == null) return "Chưa xác minh lớp sử dụng.";
        if (template.slot().isAccessory()) return WeaponTooltip.accessoryPosition(template.slot());
        if (template.category() == EquipmentCategory.UNIVERSAL) return "Mọi lớp đều dùng được.";
        String names = template.allowedClasses().stream().sorted()
                .map(id -> PlayerClass.fromId(id).map(PlayerClass::getDisplayName).orElse(id))
                .collect(java.util.stream.Collectors.joining(", "));
        String prefix = role != null && !template.isAllowedForClass(role.getId())
                ? "Khác lớp của bạn • Dành cho " : "Dành cho ";
        return prefix + names;
    }

    public void showStarterCost(Player player) {
        UUID id = player.getUniqueId();
        var data = characterManager.getCached(id).orElse(null);
        if (data == null || characterManager.isLoading(id) || data.generation() != characterManager.generation(id)) {
            player.sendMessage(MessageUtils.warn("Hồ sơ chưa sẵn sàng."));
            return;
        }
        if (!data.hasPlayerClass()) {
            player.sendMessage(MessageUtils.info("Chọn lớp qua /ashen class để xem gợi ý, hoặc nhập mã trang bị sau cost."));
            return;
        }
        starter(data.getPlayerClass(), itemRegistry, recipeRegistry).ifPresentOrElse(
                recipe -> showCost(player, recipe.templateId()),
                () -> player.sendMessage(MessageUtils.warn("Chưa có gợi ý vũ khí Tầng 1. Nhấn Tab sau cost để chọn mã.")));
    }

    static String costLine(String name, long available, long needed) {
        return name + " " + available + "/" + needed
                + (available < needed ? " • thiếu " + (needed - available) : " • đủ");
    }

    /** Only a paid miss on this exact item may offer the read-only recovery links. */
    static Optional<Component> upgradeMissHint(UUID request, UUID owner, long generation, ItemInstance before,
            TransactionCoordinator.TxOutcome outcome, EnhancementConfig config, ItemRegistry items, boolean nexus) {
        if (outcome == null || outcome.status() != TransactionCoordinator.TxStatus.COMMITTED_DELIVERED
                || !request.equals(outcome.txId()) || before == null || generation <= 0
                || !before.ownerUuid().equals(owner) || before.generation() != generation
                || before.revision() == Integer.MAX_VALUE || !before.withNextRevision().equals(outcome.updatedItem()))
            return Optional.empty();
        var rule = config.findUpgradeRule(before.tier()).orElse(null);
        if (rule == null || rule.fromTier() != before.tier() || rule.successRate() >= 1) return Optional.empty();
        return items.findStone(rule.stoneTier())
                .filter(stone -> ForgeSources.huntStone(items, stone.id()).orElse(null) == rule.stoneTier())
                .map(stone -> {
                    Component line = Component.text("Không cần rèn lại. Mỗi lượt cần " + rule.goldCost()
                            + " vàng và " + rule.stoneCost() + " đá " + rule.stoneTier() + ".", NamedTextColor.GRAY);
                    line = line.append(Component.text(" [Tìm bãi]", NamedTextColor.AQUA)
                            .clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/ashen hunt " + stone.id()))
                            .hoverEvent(Component.text(ForgeSources.stoneSource(rule.stoneTier()))));
                    if (nexus) line = line.append(Component.text(" [So giá]", NamedTextColor.GOLD)
                            .clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/ah find " + stone.id())));
                    return line;
                });
    }

    static Component ingredientCost(String label,String id,long available,long needed,boolean nexus,boolean enabled){
        Component line=Component.text(costLine(label,available,needed));
        if(!enabled||available>=needed||id==null||!id.matches("mat_floor_(0[1-9]|1[0-4])"))return line;
        var hunt=Component.text(" [Tìm bãi]",NamedTextColor.AQUA)
                .clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/ashen hunt "+id))
                .hoverEvent(Component.text("Tra nguồn rơi · /ashen hunt "+id));
        line=line.append(hunt);
        if(nexus)line=line.append(Component.text(" [So giá]",NamedTextColor.GOLD)
                .clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/ah find "+id)));
        return line;
    }

    /** Does not open the smith or reconcile pending deliveries. */
    public void showCost(Player player, String templateId) {
        var recipe = recipeRegistry.findByTemplateId(templateId).orElse(null);
        if (recipe == null) {
            player.sendMessage(MessageUtils.warn("Không có công thức T1 này. Nhấn Tab để xem danh sách."));
            return;
        }
        UUID id = player.getUniqueId();
        long generation = characterManager.generation(id);
        long epoch = characterManager.sessions().currentEpoch(id);
        if (generation <= 0 || characterManager.isLoading(id)
                || !characterManager.sessions().isCurrent(id, epoch)
                || characterManager.getCached(id).filter(c -> c.generation() == generation).isEmpty()) {
            player.sendMessage(MessageUtils.warn("Hồ sơ chưa sẵn sàng."));
            return;
        }
        if (!player.isOnline() || Bukkit.getPlayer(id) != player) return;
        Object token = windows.requestCost(id,player);
        if (token == null) {
            player.sendMessage(MessageUtils.info("Đang kiểm tra nguyên liệu."));
            return;
        }
        plugin.getDatabaseManager().supplyAsync(db -> CraftingBalances.read(db, id, generation, recipe))
                .whenComplete((balances, error) -> {
                    if (!plugin.isEnabled()) return;
                    plugin.getServer().getScheduler().runTask(plugin, () -> {
                        if (!windows.finishCost(id,player,token) || !player.isOnline() || Bukkit.getPlayer(id) != player
                                || !characterManager.sessions().isCurrent(id, epoch)
                                || characterManager.generation(id) != generation || characterManager.isLoading(id)) return;
                        if (error != null || balances.isEmpty()) {
                            player.sendMessage(MessageUtils.warn("Chưa xác minh được số dư."));
                            return;
                        }
                        var balance = balances.get();
                        if (plugin.getCombat() != null) plugin.getCombat().readingProfile(player);
                        var data = characterManager.getCached(id).orElse(null);
                        if (data == null || data.generation() != generation) return;
                        var template = itemRegistry.findTemplate(templateId).orElse(null);
                        String name = template == null ? templateId : template.displayName();
                        String a = materialSource(itemRegistry,recipe.materialAId());
                        String b = materialSource(itemRegistry,recipe.materialBId());
                        player.sendMessage(MessageUtils.info(name + " [T1] • Đang có / cần"));
                        player.sendMessage(equipmentRestriction(template, data.getPlayerClass()));
                        player.sendMessage(costLine("Vàng", balance.gold(), recipe.goldCost()));
                        boolean nexus=com.ashenrealms.rpg.world.TowerPortal.HUB.equals(player.getWorld().getName());
                        boolean enabled=plugin.getCombat()!=null && plugin.getCombat().dawnwatchEnabled()
                                && player.hasPermission("ashenrpg.profile");
                        player.sendMessage(ingredientCost(a,recipe.materialAId(),balance.first(),recipe.materialAAmount(),nexus,enabled));
                        player.sendMessage(ingredientCost(b,recipe.materialBId(),balance.second(),recipe.materialBAmount(),nexus,enabled));
                        player.sendMessage("Mở /ashen blacksmith để chọn món. Chi phí sẽ được kiểm tra lại.");
                    });
                });
    }

    public boolean open(Player player) {
        UUID uuid = player.getUniqueId();
        if (!player.isOnline() || Bukkit.getPlayer(uuid) != player) return false;
        if (characterManager.isLoading(uuid)) {
            player.sendMessage(MessageUtils.warn("Dữ liệu nhân vật đang tải..."));
            return false;
        }
        SessionState state = new SessionState();
        state.generation=characterManager.generation(uuid);
        state.epoch=characterManager.sessions().currentEpoch(uuid);
        if (state.generation <= 0 || !characterManager.sessions().isCurrent(uuid,state.epoch)) return false;
        reconcilePendingDeliveriesForPlayer(player);
        Inventory inv = buildInventory(player, state);
        if (!(inv.getHolder() instanceof AshenGuiHolder holder)) return false;
        // Opening synchronously closes the previous inventory and can be cancelled or redirected.
        if (player.openInventory(inv) == null || player.getOpenInventory().getTopInventory().getHolder() != holder
                || Bukkit.getPlayer(uuid) != player || characterManager.generation(uuid) != state.generation
                || !characterManager.sessions().isCurrent(uuid,state.epoch)) return false;
        windows.opened(uuid,player,holder,state);
        return true;
    }

    public void onClose(Player player, AshenGuiHolder holder) {
        windows.close(player.getUniqueId(),player,holder);
    }

    public void onQuit(Player player) {
        windows.quit(player.getUniqueId(),player);
    }

    public boolean hasActiveSession(UUID uuid) {
        return uuid != null && windows.active(uuid);
    }

    public void handleClick(Player player, AshenGuiHolder holder, int rawSlot, ItemStack clickedItem) {
        UUID uuid = player.getUniqueId();
        SessionState state = windows.visible(uuid,player,holder);
        if (state == null || Bukkit.getPlayer(uuid) != player
                || player.getOpenInventory().getTopInventory().getHolder() != holder) return;
        if (state.generation!=characterManager.generation(uuid) ||
                state.epoch!=characterManager.sessions().currentEpoch(uuid)) return;
        if (coordinator.isPlayerBusy(uuid)) {
            player.sendMessage(MessageUtils.warn("Giao dịch trước đó đang được xử lý, vui lòng chờ..."));
            return;
        }

        Optional<Tab> tabOpt = getTabForSlot(rawSlot);
        if (tabOpt.isPresent()) {
            state.setActiveTab(tabOpt.get());
            state.setFeedback(null);
            refreshView(player, state);
            return;
        }

        if (isActionSlot(rawSlot)) {
            executeAction(player, state, rawSlot);
            return;
        }

        if (clickedItem != null && clickedItem.hasItemMeta()) {
            String selection = clickedItem.getItemMeta().getPersistentDataContainer()
                    .get(actionKey, PersistentDataType.STRING);
            if (selection != null) {
                applyContentSelection(state, selection);
                refreshView(player, state);
            }
        }
    }

    private void refreshView(Player player, SessionState state) {
        var top = player.getOpenInventory().getTopInventory();
        if (top.getHolder() instanceof AshenGuiHolder holder
                && windows.visible(player.getUniqueId(),player,holder) == state)
            populateInventory(top,player,state);
    }

    static void applyContentSelection(SessionState state, String selection) {
        state.lastAction = null;
        state.setFeedback(null);
        if (selection.startsWith("recipe:")) {
            state.setSelectedRecipeId(selection.substring("recipe:".length()));
        } else if (selection.startsWith("item:")) {
            state.invalidatePrice();
            if (!selection.equals(state.selectedToken)) state.selectedRuneId = null;
            state.selectedToken = selection;
        } else if (selection.startsWith("rune:")) {
            state.setSelectedRuneId(selection.substring("rune:".length()));
        } else if (selection.startsWith("fusion:")) {
            Tier.fromKey(selection.substring("fusion:".length())).ifPresent(state::setSelectedFusionSourceTier);
        }
    }

    private void executeAction(Player player, SessionState state, int rawSlot) {
        if (plugin.getResourceManager().isCustodyPending(player.getUniqueId())) return;
        UUID uuid = player.getUniqueId();
        UUID txId = UUID.randomUUID();
        state.beginAction(txId);
        switch (state.activeTab()) {
            case CRAFT_T1 -> {
                String recipeId = state.selectedRecipeId();
                if (recipeId == null) {
                    state.setFeedback("Hãy chọn công thức T1 trước.");
                    player.sendMessage(MessageUtils.warn(state.feedback()));
                    refreshView(player, state);
                    return;
                }
                log(Level.INFO, "[BlacksmithTx] dispatch action=CRAFT_T1 slot=" + rawSlot
                        + " recipe=" + recipeId + " txId=" + txId + " player=" + player.getName());
                craftingEngine.craft(txId, uuid, recipeId, Tier.T1, (owner, record) -> deliverCraftedItem(player, record, state.epoch))
                        .whenComplete((outcome, err) -> onTxComplete(player, state, txId, null, "CRAFT_T1", recipeId, outcome, err));
            }
            case TIER_UPGRADE -> {
                ItemInstance item = resolveSelectedEquippedItem(uuid, state);
                if (item == null) {
                    state.setFeedback("Hãy chọn trang bị đang mặc để nâng cấp Tier.");
                    player.sendMessage(MessageUtils.warn(state.feedback()));
                    refreshView(player, state);
                    return;
                }
                if (item.tier() == Tier.T7) {
                    state.setFeedback("Trang bị đã đạt MAX TIER (T7).");
                    player.sendMessage(MessageUtils.warn(state.feedback()));
                    refreshView(player, state);
                    return;
                }
                log(Level.INFO, "[BlacksmithTx] dispatch action=TIER_UPGRADE slot=" + rawSlot
                        + " item=" + item.instanceId() + " txId=" + txId + " player=" + player.getName());
                upgradeEngine.upgrade(txId, uuid, item.instanceId(), item.revision())
                        .whenComplete((outcome, err) -> onTxComplete(player, state, txId, item, "TIER_UPGRADE", item.templateId(), outcome, err));
            }
            case REPAIR -> {
                ItemInstance item = resolveSelectedEquippedItem(uuid, state);
                if (item == null) {
                    state.setFeedback("Hãy chọn trang bị đang mặc để sửa chữa.");
                    player.sendMessage(MessageUtils.warn(state.feedback()));
                    refreshView(player, state);
                    return;
                }
                if (item.durability().isFull()) {
                    player.sendMessage(MessageUtils.info("Độ bền đã đầy."));
                    return;
                }
                log(Level.INFO, "[BlacksmithTx] dispatch action=REPAIR slot=" + rawSlot
                        + " item=" + item.instanceId() + " txId=" + txId + " player=" + player.getName());
                repairService.repair(txId, uuid, item.instanceId(), item.revision())
                        .whenComplete((outcome, err) -> onTxComplete(player, state, txId, item, "REPAIR", item.templateId(), outcome, err));
            }
            case RUNE_INFUSION -> {
                ItemInstance item = resolveSelectedEquippedItem(uuid, state);
                if (item == null) {
                    state.setFeedback("Hãy chọn trang bị đang mặc.");
                    player.sendMessage(MessageUtils.warn(state.feedback()));
                    refreshView(player, state);
                    return;
                }
                if (item.sockets().brokenSockets() > 0) {
                    log(Level.INFO, "[BlacksmithTx] dispatch action=REPAIR_BROKEN_SOCKET slot=" + rawSlot
                            + " item=" + item.instanceId() + " txId=" + txId + " player=" + player.getName());
                    runeService.repairBrokenSocket(txId, uuid, item.instanceId(), item.revision())
                            .whenComplete((outcome, err) -> onTxComplete(player, state, txId, item, "REPAIR_BROKEN_SOCKET", item.templateId(), outcome, err));
                } else if (item.sockets().freeSockets() <= 0) {
                    if (!canUnlock(item)) {
                        player.sendMessage(MessageUtils.warn("Không thể mở thêm ô Rune."));
                        return;
                    }
                    log(Level.INFO, "[BlacksmithTx] dispatch action=UNLOCK_SOCKET slot=" + rawSlot
                            + " item=" + item.instanceId() + " txId=" + txId + " player=" + player.getName());
                    runeService.unlockSocket(txId, uuid, item.instanceId(), item.revision())
                            .whenComplete((outcome, err) -> onTxComplete(player, state, txId, item, "UNLOCK_SOCKET", item.templateId(), outcome, err));
                } else {
                    String runeId = state.selectedRuneId();
                    if (runeId == null) {
                        state.setFeedback("Hãy chọn Rune trước khi khảm.");
                        player.sendMessage(MessageUtils.warn(state.feedback()));
                        refreshView(player, state);
                        return;
                    }
                    log(Level.INFO, "[BlacksmithTx] dispatch action=INFUSE_RUNE slot=" + rawSlot
                            + " item=" + item.instanceId() + " rune=" + runeId + " txId=" + txId + " player=" + player.getName());
                    runeService.infuseRune(txId, uuid, item.instanceId(), item.revision(), runeId)
                            .whenComplete((outcome, err) -> onTxComplete(player, state, txId, item, "INFUSE_RUNE", runeId, outcome, err));
                }
            }
            case STONE_FUSION -> {
                Tier src = state.selectedFusionSourceTier();
                log(Level.INFO, "[BlacksmithTx] dispatch action=STONE_FUSION slot=" + rawSlot
                        + " tier=" + src + " txId=" + txId + " player=" + player.getName());
                fusionEngine.fuse(txId, uuid, src)
                        .whenComplete((outcome, err) -> onTxComplete(player, state, txId, null, "STONE_FUSION", src.name(), outcome, err));
            }
            case STAT_PREVIEW -> {
                if (plugin.getCombat() != null) plugin.getCombat().readingProfile(player);
                for (String line : previewLines(uuid, state)) player.sendMessage(MessageUtils.info(line));
                refreshView(player, state);
            }
        }
    }

    private void onTxComplete(
            Player player,
            SessionState state,
            UUID request,
            ItemInstance before,
            String actionType,
            String targetId,
            TransactionCoordinator.TxOutcome outcome,
            Throwable err
    ) {
        if (err != null) {
            log(Level.SEVERE, "[BlacksmithTx] async failure action=" + actionType + " target=" + targetId, err);
        } else if (outcome != null) {
            log(Level.INFO, "[BlacksmithTx] complete action=" + actionType + " target=" + targetId
                    + " txId=" + outcome.txId() + " status=" + outcome.status() + " msg=" + outcome.message());
        }
        if (!plugin.isEnabled()) {
            return;
        }
        plugin.getServer().getScheduler().runTask(plugin, () -> {
            if (!plugin.isEnabled() || !player.isOnline() || Bukkit.getPlayer(player.getUniqueId()) != player ||
                    characterManager.generation(player.getUniqueId())!=state.generation ||
                    !characterManager.sessions().isCurrent(player.getUniqueId(),state.epoch)) {
                return;
            }
            SmithFeedback result = SmithFeedback.describe(request, actionType, targetId, before,
                    err == null ? outcome : null);
            // Closing the menu must not hide the result of a paid roll or reopen a GUI.
            String text = "Thợ Rèn: " + result.message();
            if (plugin.getCombat() != null) plugin.getCombat().readingProfile(player);
            player.sendMessage(result.success() ? MessageUtils.success(text) : MessageUtils.warn(text));
            if (err == null && "TIER_UPGRADE".equals(actionType) && plugin.getCombat() != null
                    && plugin.getCombat().dawnwatchEnabled() && player.hasPermission(
                    com.ashenrealms.rpg.commands.AshenCommand.PERM_PROFILE)) {
                upgradeMissHint(request, player.getUniqueId(), state.generation, before, outcome,
                        enhancementConfig, itemRegistry, com.ashenrealms.rpg.world.TowerPortal.HUB.equals(player.getWorld().getName()))
                        .ifPresent(player::sendMessage);
            }
            if (result.success() && "CRAFT_T1".equals(actionType) && player.hasPermission(
                    com.ashenrealms.rpg.commands.AshenCommand.PERM_PROFILE)) {
                var recipe = recipeRegistry.getRecipes().get(targetId);
                if (recipe != null) itemRegistry.findTemplate(recipe.templateId())
                        .flatMap(template -> equipHint(template.slot())).ifPresent(player::sendMessage);
            }
            Inventory top = player.getOpenInventory().getTopInventory();
            if (top.getHolder() instanceof AshenGuiHolder holder
                    && state.acceptFeedback(windows.visible(player.getUniqueId(),player,holder), request)) {
                state.setFeedback(result.message());
                populateInventory(top, player, state);
            }
        });
    }

    public java.util.concurrent.CompletableFuture<java.util.List<UUID>> reconcilePendingDeliveriesForPlayer(Player player) {
        if (player == null || !player.isOnline()) {
            return java.util.concurrent.CompletableFuture.completedFuture(java.util.List.of());
        }
        UUID id=player.getUniqueId();
        long epoch=characterManager.sessions().currentEpoch(id);
        long life=characterManager.generation(id);
        // The delivery callback and its acknowledgement are separate. Observe the completed
        // batch without making notification success part of admission or delivery.
        List<ItemTransactionLedger.TxRecord> verified = new ArrayList<>();
        var batch = coordinator.reconcilePendingDeliveries(
                id,
                instanceId -> hasInstanceInInventory(player, instanceId.toString()),
                craftingEngine.verifiedDelivery((owner, record) -> {
                    boolean given=deliverCraftedItem(player, record, epoch);
                    if (given) verified.add(record);
                    return given;
                })
        );
        batch.thenAccept(ids -> {
            if (verified.isEmpty() || ids.isEmpty() || !plugin.isEnabled()) return;
            var templates=confirmedCrafts(id,life,verified,ids);
            if (templates.isEmpty()) return;
            plugin.getServer().getScheduler().runTask(plugin, () -> {
                if (!plugin.isEnabled() || !player.isOnline() || Bukkit.getPlayer(id)!=player
                        || !characterManager.sessions().isCurrent(id,epoch)
                        || characterManager.generation(id)!=life
                        || !player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_PROFILE)) return;
                for (String key : templates) itemRegistry.findTemplate(key).ifPresent(template ->
                        equipHint(template.slot()).ifPresent(hint -> player.sendMessage(
                                Component.text("Thợ Rèn • " + template.displayName() + " [T1] ", GOLD_ACCENT)
                                        .append(hint))));
            });
        });
        return batch;
    }

    static List<String> confirmedCrafts(UUID owner, long life, List<ItemTransactionLedger.TxRecord> verified,
                                        List<UUID> acknowledged) {
        if (life <= 0) return List.of();
        var ids=Set.copyOf(acknowledged);
        return verified.stream().filter(tx -> ids.contains(tx.txId()) && owner.equals(tx.ownerUuid())
                && tx.generation()==life && tx.attempt()!=null && !tx.attempt().isBlank()
                && tx.state()==ItemTransactionLedger.TxState.COMMITTED_PENDING_DELIVERY
                && DualMaterialCraftingEngine.ACTION_CRAFT_T1.equals(tx.action()) && tx.intact())
                .map(tx -> extractJsonField(tx.payloadJson(),"templateId"))
                .filter(Objects::nonNull).distinct().toList();
    }

    private boolean deliverCraftedItem(Player player, ItemTransactionLedger.TxRecord record,long epoch) {
        if (player == null || !player.isOnline()) {
            return false;
        }
        if (Bukkit.isPrimaryThread()) {
            return confirmed(deliverCraftedItemOnMainThread(player, record,epoch));
        }
        if (!plugin.isEnabled()) {
            return false;
        }
        CompletableFuture<DeliveryResult> future = new CompletableFuture<>();
        plugin.getServer().getScheduler().runTask(plugin, () -> {
            try {
                future.complete(deliverCraftedItemOnMainThread(player, record,epoch));
            } catch (RuntimeException ex) {
                future.completeExceptionally(ex);
            }
        });
        try {
            return confirmed(future.get(2, TimeUnit.SECONDS));
        } catch (Exception ex) {
            log(Level.WARNING, "[BlacksmithTx] Main-thread delivery wait failed txId=" + record.txId(), ex);
            throw new IllegalStateException("Delivery outcome unknown",ex);
        }
    }

    private static boolean confirmed(DeliveryResult result) {
        return switch (result) {
            case VERIFIED -> true;
            case NOT_GIVEN -> false;
            case UNKNOWN -> throw new IllegalStateException("Uncertain stack outcome. Hold reservation");
        };
    }

    private DeliveryResult deliverCraftedItemOnMainThread(Player player, ItemTransactionLedger.TxRecord record,long epoch) {
        if (!plugin.isEnabled() || player == null || !player.isOnline()) return DeliveryResult.NOT_GIVEN;
        boolean scoped = record.generation()>0;
        if (scoped && (record.attempt()==null || Bukkit.getPlayer(record.ownerUuid())!=player ||
                !characterManager.sessions().isCurrent(record.ownerUuid(),epoch) ||
                characterManager.generation(record.ownerUuid())!=record.generation() ||
                characterManager.getCached(record.ownerUuid()).filter(row->row.generation()==record.generation()).isEmpty()))
            return DeliveryResult.NOT_GIVEN;
        String json = record.payloadJson();
        String templateId = extractJsonField(json, "templateId");
        String instanceId = extractJsonField(json, "instanceId");
        if (templateId==null || instanceId==null) return DeliveryResult.UNKNOWN;
        ItemTemplate template = itemRegistry.findTemplate(templateId).orElse(null);
        if (scoped && template==null) return DeliveryResult.UNKNOWN;
        Material mat = template != null
                ? PaperAssetResolver.resolveMaterial(template.asset(), Material.IRON_SWORD)
                : Material.IRON_SWORD;
        UUID physicalId = scoped ? UUID.fromString(instanceId) : null;
        if (scoped) {
            var presence = PaperAssetResolver.deliveryPresence(player, record.ownerUuid(),
                    record.generation(), physicalId, templateId, mat);
            if (presence == DeliveryPresence.AMBIGUOUS) return DeliveryResult.UNKNOWN;
            if (presence == DeliveryPresence.VERIFIED) return DeliveryResult.VERIFIED;
        } else if (hasInstanceInInventory(player,instanceId)) return DeliveryResult.VERIFIED;
        if (player.getInventory().firstEmpty()==-1) return DeliveryResult.NOT_GIVEN;

        ItemStack stack = new ItemStack(mat);
        ItemMeta meta = stack.getItemMeta();
        if (template != null) {
            var rarity = Rarity.fromKey(extractJsonField(json,"rarity"));
            if (scoped && rarity.isEmpty()) return DeliveryResult.UNKNOWN;
            var grade = rarity.orElse(Rarity.COMMON);
            var label = WeaponTooltip.crafted(template, grade);
            meta.displayName(label.name());
            meta.lore(label.lore());
            // Keep the material's default item model for viewers without the optional pack.
        }
        meta.addItemFlags(ItemFlag.HIDE_ATTRIBUTES, ItemFlag.HIDE_ENCHANTS, ItemFlag.HIDE_ADDITIONAL_TOOLTIP);
        var pdc = meta.getPersistentDataContainer();
        if (record.generation()>0) pdc.set(new NamespacedKey(plugin,"character_generation"),
                PersistentDataType.LONG,record.generation());
        if (scoped) pdc.set(new NamespacedKey(plugin,"item_owner"), PersistentDataType.STRING,record.ownerUuid().toString());
        pdc.set(itemInstanceKey, PersistentDataType.STRING, instanceId);
        pdc.set(itemTemplateKey, PersistentDataType.STRING, templateId);
        pdc.set(itemRevisionKey, PersistentDataType.INTEGER, 0);
        stack.setItemMeta(meta);
        if (scoped && (template.slot().isWeapon() || template.slot().isWearable()))
            decorate(stack, record.ownerUuid(), record.generation(), templateId, Tier.T1);
        Map<Integer, ItemStack> leftover = player.getInventory().addItem(stack);
        boolean ok = leftover.isEmpty();
        log(Level.INFO, "[BlacksmithTx] delivery=" + (ok ? "DELIVERED" : "LEFTOVER")
                + " txId=" + record.txId() + " instanceId=" + instanceId + " template=" + templateId);
        if (!ok || (scoped && (PaperAssetResolver.deliveryPresence(player,record.ownerUuid(),
                record.generation(),physicalId,templateId,mat) != DeliveryPresence.VERIFIED ||
                !characterManager.sessions().isCurrent(record.ownerUuid(),epoch)))) return DeliveryResult.UNKNOWN;
        return DeliveryResult.VERIFIED;
    }

    private boolean hasInstanceInInventory(Player player, String instanceId) {
        for (ItemStack content : player.getInventory().getContents()) {
            if (content == null || content.getType().isAir() || !content.hasItemMeta()) {
                continue;
            }
            String existingId = content.getItemMeta().getPersistentDataContainer()
                    .get(itemInstanceKey, PersistentDataType.STRING);
            if (instanceId.equals(existingId)) {
                return true;
            }
        }
        return false;
    }

    private Inventory buildInventory(Player player, SessionState state) {
        AshenGuiHolder holder = new AshenGuiHolder(AshenGuiHolder.GuiType.BLACKSMITH, RoyalUi.ready(player));
        Inventory inv = Bukkit.createInventory(
                holder,
                INVENTORY_SIZE,
                holder.styled() ? RoyalUi.forgeTitle(RoyalUi.panel(player)) : Component.text("Lò Rèn Ashen", HEADER_HEX, TextDecoration.BOLD)
        );
        holder.setInventory(inv);
        populateInventory(inv, player, state);
        return inv;
    }

    private void populateInventory(Inventory inv, Player player, SessionState state) {
        boolean styled = inv.getHolder() instanceof AshenGuiHolder holder && holder.styled() && RoyalUi.ready(player);
        boolean forge = styled && RoyalUi.forge(player);
        if (styled) inv.clear(); else PlayerJournal.frame(inv);
        characterManager.getCached(player.getUniqueId()).ifPresent(d ->
                inv.setItem(7, ForgeIcon.button(Material.GOLD_NUGGET, forge, "coins")
                        .name(Component.text(d.getGold() + " vàng", GOLD_ACCENT))
                        .lore(List.of(Component.text("Số dư khi mở trang", NamedTextColor.WHITE))).hideFlags().build()));

        for (Tab tab : Tab.values()) {
            boolean active = tab == state.activeTab();
            String hint = switch (tab) {
                case CRAFT_T1 -> "Chọn mẫu để xem vàng và nguyên liệu.";
                case TIER_UPGRADE -> "Kiểm tra bậc đích và tỉ lệ thành công.";
                case REPAIR -> "Xem độ bền và chi phí sửa.";
                case RUNE_INFUSION -> "Kiểm tra ô rune và vật phẩm đích.";
                case STONE_FUSION -> "Ghép năm viên cùng loại thành một.";
                case STAT_PREVIEW -> "Đối chiếu chỉ số trước khi quyết định.";
            };
            var button = ItemBuilder.of(tab.icon())
                    .name(Component.text((active ? "◆ " : "") + tab.label(), active ? GOLD_ACCENT : NamedTextColor.WHITE, TextDecoration.BOLD))
                    .lore(List.of(Component.text(hint, TextColor.color(0xffeac2)),
                            Component.text(active ? "Đang xem" : "Nhấn để mở", NamedTextColor.AQUA)))
                    .hideFlags().build();
            if (styled) {
                String icon = switch (tab) {
                    case CRAFT_T1 -> "forge";
                    case TIER_UPGRADE -> "upgrade";
                    case REPAIR -> "repair";
                    case RUNE_INFUSION -> "runes";
                    case STONE_FUSION -> "fusion";
                    case STAT_PREVIEW -> "elven_focus";
                };
                button.editMeta(meta -> meta.setItemModel(org.bukkit.NamespacedKey.fromString("ashen:"+icon)));
            }
            if (active) button.editMeta(meta -> meta.setEnchantmentGlintOverride(true));
            inv.setItem(tab.slot(), button);
        }

        switch (state.activeTab()) {
            case CRAFT_T1 -> {
                renderCraftTab(inv, player.getUniqueId(), state, forge, forge && RoyalUi.foundry(player), characterManager.getCached(player.getUniqueId())
                        .map(CharacterData::getPlayerClass).orElse(null));
                requestPrice(player, inv, state);
            }
            case TIER_UPGRADE -> {
                renderEquippedItems(inv, player.getUniqueId(), state, forge);
                renderUpgradeAction(inv, player.getUniqueId(), state, null);
                requestPrice(player, inv, state);
            }
            case REPAIR -> renderRepairTab(inv, player.getUniqueId(), state, forge);
            case RUNE_INFUSION -> renderRuneTab(inv, player.getUniqueId(), state, forge);
            case STONE_FUSION -> {
                renderFusionTab(inv, state, forge && RoyalUi.foundry(player));
                requestPrice(player, inv, state);
            }
            case STAT_PREVIEW -> renderStatPreviewTab(inv, player.getUniqueId(), state, forge);
        }
    }

    static List<Component> recipeLore(CraftingRecipe recipe, String restriction, String first, String second,
                                      boolean selected) {
        return List.of(
                Component.text(restriction, NamedTextColor.YELLOW),
                Component.text(first + " ×" + recipe.materialAAmount(), NamedTextColor.WHITE),
                Component.text(second + " ×" + recipe.materialBAmount(), NamedTextColor.WHITE),
                Component.text("Chi phí: " + recipe.goldCost() + " vàng", NamedTextColor.GOLD),
                Component.text(selected ? "Đã chọn • Nhấn đe để rèn" : "Nhấn để chọn bản vẽ",
                        selected ? NamedTextColor.GREEN : NamedTextColor.AQUA));
    }

    // Base item values only. No loadout, set bonus, rune or player stat prediction.
    static List<Component> blueprintStats(CraftingRecipe recipe, ItemTemplate template) {
        if (template == null || !template.templateId().equals(recipe.templateId()) || recipe.tier()!=Tier.T1)
            return List.of();
        return WeaponTooltip.baseStats(template, recipe.tier(), recipe.rarity());
    }

    static List<Component> blueprintLore(CraftingRecipe recipe, ItemTemplate template, String restriction,
                                         String first, String second, boolean selected) {
        var lines = new ArrayList<>(recipeLore(recipe, restriction, first, second, selected));
        lines.addAll(1, blueprintStats(recipe, template));
        return List.copyOf(lines);
    }

    static String materialSource(ItemRegistry registry, String id) {
        return registry.findMaterial(id)
                .map(m -> m.displayName() + " (Tầng " + m.floor() + ")").orElse(id);
    }

    // A recommendation never sets the selected recipe or authorizes spending.
    static List<Component> craftPreview(CraftingRecipe recipe, ItemTemplate template, ItemRegistry registry,
                                        PlayerClass role, boolean selected, boolean suggested) {
        var lines = new ArrayList<>(blueprintLore(recipe, template, equipmentRestriction(template,role),
                materialSource(registry,recipe.materialAId()),materialSource(registry,recipe.materialBId()),selected));
        if (suggested && role != null)
            lines.addFirst(Component.text("★ Gợi ý Tầng 1 • " + role.getDisplayName(),GOLD_ACCENT));
        return List.copyOf(lines);
    }

    private ItemStack decorate(ItemStack icon, UUID owner, long generation, String template, Tier tier) {
        try {
            if (generation > 0) characterManager.getCached(owner)
                    .filter(row -> row.generation() == generation && row.hasRace())
                    .ifPresent(row -> WeaponArt.apply(icon, row.getRace(), row.getPlayerClass(), template, tier));
        } catch (RuntimeException ex) {
            plugin.getLogger().warning("[Atelier] visual deferred for " + template + " " + ex);
        }
        return icon;
    }

    private void renderCraftTab(Inventory inv, UUID uuid, SessionState state, boolean forge, boolean foundry, PlayerClass role) {
        List<CraftingRecipe> recipes = new ArrayList<>(recipeRegistry.getRecipes().values());
        var starterId = starter(role,itemRegistry,recipeRegistry).map(CraftingRecipe::id).orElse(null);
        for (int i = 0; i < CONTENT_SLOTS.length && i < recipes.size(); i++) {
            CraftingRecipe r = recipes.get(i);
            ItemTemplate tpl = itemRegistry.findTemplate(r.templateId()).orElse(null);
            Material mat = tpl != null ? PaperAssetResolver.resolveMaterial(tpl.asset(), Material.IRON_SWORD) : Material.IRON_SWORD;
            boolean selected = r.id().equals(state.selectedRecipeId());
            boolean suggested = r.id().equals(starterId);
            var icon = ForgeIcon.preview(ForgeIcon.button(mat, forge, r.templateId())
                    .name(Component.text((tpl != null ? tpl.displayName() : r.templateId()) + " [T1]",
                            selected ? GOLD_ACCENT : NamedTextColor.WHITE, TextDecoration.BOLD))
                    .lore(craftPreview(r,tpl,itemRegistry,role,selected,suggested))
                    .persistentString(actionKey, "recipe:" + r.id()));
            if (selected || (suggested && state.selectedRecipeId() == null))
                icon.editMeta(meta -> meta.setEnchantmentGlintOverride(true));
            inv.setItem(CONTENT_SLOTS[i], decorate(icon, uuid, state.generation, r.templateId(), Tier.T1));
        }
        renderCraftAction(inv, state, role, foundry);
    }

    private void requestPrice(Player player, Inventory inv, SessionState state) {
        if (state.generation <= 0) return;
        UUID id = player.getUniqueId();
        ItemInstance selected = state.activeTab() == Tab.TIER_UPGRADE
                ? resolveSelectedEquippedItem(id, state) : null;
        String first, second;
        boolean overview = state.activeTab() == Tab.TIER_UPGRADE && state.selectedToken == null;
        if (overview) {
            first = second = null;
        } else if (state.activeTab() == Tab.TIER_UPGRADE) {
            if (selected == null || selected.tier().isMax()) return;
            var stone = enhancementConfig.findUpgradeRule(selected.tier())
                    .flatMap(rule -> itemRegistry.findStone(rule.stoneTier()));
            if (stone.isEmpty()) return;
            first = stone.get().id();
            second = null;
        } else if (state.activeTab() == Tab.STONE_FUSION) {
            var src = state.selectedFusionSourceTier();
            var input = itemRegistry.findStone(src);
            var output = src.next().flatMap(itemRegistry::findStone);
            if (input.isEmpty() || output.isEmpty()) {
                state.priceUnavailable = true;
                fusionAction(inv,state,List.of());
                return;
            }
            first = input.get().id();
            second = output.get().id();
        } else {
            if (state.activeTab() != Tab.CRAFT_T1 || state.selectedRecipeId() == null) return;
            var recipe = recipeRegistry.findById(state.selectedRecipeId()).orElse(null);
            if (recipe == null) return;
            first = recipe.materialAId();
            second = recipe.materialBId();
        }
        Object version = overview ? state.startOverviewRead() : state.startPriceRead();
        if (version == null) return;
        long life = state.generation;
        long epoch = state.epoch;
        var holder = inv.getHolder();
        record Price(CraftingBalances balances, UpgradeQuote upgrade, Map<String,Long> stock) {}
        var db = plugin.getDatabaseManager();
        CompletableFuture<Price> read = overview
                ? db.forGeneration(id, life, c -> new Price(null, null,
                    new com.ashenrealms.rpg.database.MaterialWalletRepository(java.time.Clock.systemUTC())
                            .getAllBalances(c, id)))
                : db.supplyAsync(c -> selected != null
                    ? new Price(null, UpgradeQuote.read(c,id,life,selected,first).orElse(null), null)
                    : new Price(CraftingBalances.read(c,id,life,first,second).orElse(null), null, null));
        read
                .whenComplete((result, error) -> {
                    if (!plugin.isEnabled()) return;
                    plugin.getServer().getScheduler().runTask(plugin, () -> {
                        if (!player.isOnline() || Bukkit.getPlayer(id) != player
                                || !characterManager.sessions().isCurrent(id,epoch)
                                || characterManager.generation(id) != life || characterManager.isLoading(id)) return;
                        var top = player.getOpenInventory().getTopInventory();
                        if (!(holder instanceof AshenGuiHolder menu) || top.getHolder() != menu
                                || windows.visible(id,player,menu) != state || state.readingPrice != version) return;
                        Price price = error == null && result != null ? result : new Price(null,null,null);
                        boolean current = selected == null && !overview ? state.finishPriceRead(version, price.balances())
                                : state.consumePriceRead(version);
                        if (!current) {
                            requestPrice(player,top,state);
                            return;
                        }
                        characterManager.getCached(id).filter(c -> c.generation() == life)
                                .ifPresent(c -> {
                                    if (overview) {
                                        renderUpgradeAction(top,id,state,null,price.stock(),true);
                                    } else if (selected != null) {
                                        if (!selected.equals(resolveSelectedEquippedItem(id,state))) return;
                                        state.priceUnavailable = price.upgrade() == null;
                                        renderUpgradeAction(top,id,state,price.upgrade());
                                    } else if (state.activeTab() == Tab.STONE_FUSION) {
                                        var worn = equipmentManager.getEffectiveLoadout(id).equippedItems();
                                        fusionAction(top,state,FusionBudget.describe(id,life,worn,state.selectedFusionSourceTier(),
                                                enhancementConfig,state.balances));
                                    } else {
                                        renderCraftAction(top,state,c.getPlayerClass(),top.getHolder() instanceof AshenGuiHolder gui && gui.styled() && RoyalUi.foundry(player));
                                    }
                                });
                    });
                });
    }

    static List<Component> priceLines(CraftingRecipe recipe, String first, String second, SessionState state) {
        var b = state.balances;
        if (b == null || !recipe.id().equals(state.selectedRecipeId())) {
            return List.of(Component.text(first + " ×" + recipe.materialAAmount(), NamedTextColor.GRAY),
                    Component.text(second + " ×" + recipe.materialBAmount(), NamedTextColor.GRAY),
                    Component.text("Chi phí: " + recipe.goldCost() + " vàng", NamedTextColor.GOLD),
                    Component.text(state.priceUnavailable ? "Chưa đọc được số dư. Chọn lại mẫu." :
                            "Đang kiểm tra số dư…", NamedTextColor.YELLOW));
        }
        return List.of(Component.text("Đang có / cần • Kiểm tra lại khi rèn", NamedTextColor.GRAY),
                balanceLine(first,b.first(),recipe.materialAAmount()),
                balanceLine(second,b.second(),recipe.materialBAmount()),
                balanceLine("Vàng",b.gold(),recipe.goldCost()));
    }

    private static Component balanceLine(String label, long available, long price) {
        return Component.text(costLine(label,available,price),
                available < price ? NamedTextColor.YELLOW : NamedTextColor.GREEN);
    }

    private void showIngredient(Inventory inv, int slot, String id, long cost, Long held, boolean foundry) {
        itemRegistry.findMaterial(id).ifPresent(mat -> {
            var icon = ItemBuilder.of(PaperAssetResolver.resolveMaterial(mat.asset(),Material.IRON_NUGGET))
                    .icon(ForgeIcon.supply(foundry,id,mat.asset().modelKey()))
                    .name(Component.text(mat.displayName()+" ×"+cost,GOLD_ACCENT))
                    .lore(List.of(held == null ? Component.text("Cần "+cost,NamedTextColor.GRAY)
                                    : balanceLine("Trong ví",held,cost),
                            Component.text(ForgeSources.location(mat.floor()),NamedTextColor.GRAY)));
            inv.setItem(slot,ForgeIcon.preview(icon));
        });
    }

    private void renderCraftAction(Inventory inv, SessionState state, PlayerClass role, boolean foundry) {
        List<Component> actionLore = new ArrayList<>();
        if (state.selectedRecipeId() != null) {
            CraftingRecipe sel = recipeRegistry.getRecipes().get(state.selectedRecipeId());
            if (sel != null) {
                String name = itemRegistry.findTemplate(sel.templateId())
                        .map(ItemTemplate::displayName).orElse(sel.templateId());
                actionLore.add(Component.text("Đã chọn: " + name + " [T1]", NamedTextColor.AQUA));
                var template = itemRegistry.findTemplate(sel.templateId()).orElse(null);
                actionLore.add(Component.text(equipmentRestriction(template, role), NamedTextColor.YELLOW));
                actionLore.addAll(blueprintStats(sel, template));
                var first = itemRegistry.findMaterial(sel.materialAId()).map(MaterialDefinition::displayName).orElse(sel.materialAId());
                var second = itemRegistry.findMaterial(sel.materialBId()).map(MaterialDefinition::displayName).orElse(sel.materialBId());
                actionLore.addAll(priceLines(sel,first,second,state));
                var balance = state.balances;
                showIngredient(inv,FIRST_PREVIEW,sel.materialAId(),sel.materialAAmount(),
                        balance==null ? null : balance.first(),foundry);
                showIngredient(inv,SECOND_PREVIEW,sel.materialBId(),sel.materialBAmount(),
                        balance==null ? null : balance.second(),foundry);
                if (balance != null && balance.gold() >= sel.goldCost()
                        && balance.first() >= sel.materialAAmount() && balance.second() >= sel.materialBAmount())
                    actionLore.add(Component.text("Nhấn để rèn một lần.", NamedTextColor.GREEN));
                else actionLore.add(Component.text("Nhấn sẽ thử rèn theo số dư thực.", NamedTextColor.GRAY));
            }
        } else {
            starter(role,itemRegistry,recipeRegistry).ifPresent(recipe -> actionLore.add(Component.text(
                    "★ " + itemRegistry.requireTemplate(recipe.templateId()).displayName()
                            + " • " + recipe.goldCost() + " vàng",GOLD_ACCENT)));
            actionLore.add(Component.text("Rê chuột lên bản vẽ để xem chi phí.", NamedTextColor.AQUA));
            actionLore.add(Component.text("Chọn một công thức ở trên trước", NamedTextColor.YELLOW));
        }
        actionLore.add(Component.text("Chỉ rèn trực tiếp trang bị T1.", NamedTextColor.GRAY));
        if (state.feedback() != null) {
            actionLore.add(Component.text(state.feedback(), NamedTextColor.WHITE));
        }
        inv.setItem(ACTION_SLOT, ItemBuilder.of(Material.ANVIL)
                .name(Component.text("Rèn Trang Bị T1", NamedTextColor.GREEN, TextDecoration.BOLD))
                .lore(actionLore)
                .hideFlags()
                .build());
    }

    static List<Component> upgradePreview(ItemInstance selected, ItemRegistry registry, EnhancementConfig config) {
        return upgradePreview(selected, registry, config, null);
    }

    static List<Component> upgradePreview(ItemInstance selected, ItemRegistry registry, EnhancementConfig config,
                                          UpgradeQuote quote) {
        var template = registry.findTemplate(selected.templateId()).orElse(null);
        if (template == null) return List.of(Component.text("Không tìm thấy mẫu trang bị.", NamedTextColor.RED));
        var lore = new ArrayList<Component>();
        lore.add(Component.text(template.displayName() + " [" + selected.tier() + "] • "
                + selected.rarity().getDisplayName(), GOLD_ACCENT));
        if (selected.tier().isMax()) {
            lore.add(Component.text("Đã đạt bậc tối đa", NamedTextColor.GOLD));
            return List.copyOf(lore);
        }
        var rule = config.findUpgradeRule(selected.tier()).orElse(null);
        if (rule == null || rule.fromTier() != selected.tier()) {
            lore.add(Component.text("Chưa có quy tắc nâng bậc phù hợp.", NamedTextColor.RED));
            return List.copyOf(lore);
        }
        lore.add(Component.text("Nếu thành công • " + selected.tier() + " → " + rule.toTier(), NamedTextColor.GREEN));
        lore.add(Component.text("Chỉ số gốc • Chưa tính rune và bộ", NamedTextColor.GRAY));
        lore.addAll(WeaponTooltip.compareTiers(template, selected.tier(), rule.toTier(), selected.rarity()));
        if (selected.isBroken())
            lore.add(Component.text("Trang bị vẫn hỏng sau khi nâng bậc.", NamedTextColor.RED));
        if (quote == null) {
            lore.add(Component.text("Đá " + rule.stoneTier() + " ×" + rule.stoneCost() + " • "
                    + rule.goldCost() + " vàng", NamedTextColor.GOLD));
        } else {
            lore.add(balanceLine("Đá " + rule.stoneTier(),quote.stones(),rule.stoneCost()));
            lore.add(balanceLine("Vàng",quote.gold(),rule.goldCost()));
        }
        lore.add(Component.text(ForgeSources.stoneSource(rule.stoneTier()),NamedTextColor.AQUA));
        registry.findStone(rule.stoneTier()).filter(s->ForgeSources.huntStone(registry,s.id()).isPresent())
                .ifPresent(s->lore.add(Component.text("Tìm bãi · /ashen hunt "+s.id(),NamedTextColor.AQUA)));
        boolean guaranteed = quote != null && quote.failures() >= rule.pityThreshold();
        if (guaranteed) {
            lore.add(Component.text("Lượt kế lên " + rule.toTier() + " • 100% nếu đủ chi phí", NamedTextColor.GREEN));
        } else {
            lore.add(Component.text("Tỉ lệ cơ bản: " + SmithFeedback.percent(rule.successRate()), NamedTextColor.YELLOW));
        }
        if (quote != null && rule.successRate() < 1) {
            lore.add(Component.text("Trượt " + quote.failures() + "/" + rule.pityThreshold()
                    + " • Chung mọi món lên " + rule.toTier(), NamedTextColor.AQUA));
            lore.add(Component.text("Thành công đặt lại bộ đếm bậc này.", NamedTextColor.GRAY));
        }
        if (!guaranteed && rule.successRate() < 1) {
            lore.add(Component.text("Thất bại giữ bậc, mất vàng và đá.", NamedTextColor.RED));
            lore.add(Component.text("Sau " + rule.pityThreshold() + " lần trượt lên " + rule.toTier()
                    + ", lần kế chắc chắn thành công.", NamedTextColor.GRAY));
        }
        return List.copyOf(lore);
    }

    static List<String> stockLines(Map<String,Long> stock, ItemRegistry registry) {
        if (stock == null) return List.of("Chưa đọc được ví. Thử /ashen hunt wallet");
        var lines = new ArrayList<String>();
        for (int start : List.of(1, 5)) {
            var row = new ArrayList<String>();
            for (int i=start; i<=Math.min(7, start+3); i++)
                row.add("T"+i+" ×"+stock.getOrDefault("stone_t"+i,0L));
            lines.add("Đá  " + String.join("  ·  ",row));
        }
        // The suffix identifies the material, not its floor. Use the same source as quest hints.
        var floors = new java.util.TreeMap<Integer,List<String>>();
        registry.getMaterials().values().stream().sorted(java.util.Comparator.comparing(MaterialDefinition::id))
                .forEach(material -> {
                    long n = stock.getOrDefault(material.id(),0L);
                    if (n>0) floors.computeIfAbsent(material.floor(),k -> new ArrayList<>())
                            .add(material.displayName()+" ×"+n);
                });
        if (floors.isEmpty()) lines.add("Chưa có nguyên liệu tầng.");
        floors.forEach((floor,items) -> {
            String pair = String.join(" · ",items);
            if (pair.length()<=43) lines.add("Tầng "+floor+" · "+pair);
            else for (String item : items) lines.add("Tầng "+floor+" · "+item);
        });
        return List.copyOf(lines);
    }

    private void renderUpgradeAction(Inventory inv, UUID uuid, SessionState state, UpgradeQuote quote) {
        renderUpgradeAction(inv, uuid, state, quote, null, false);
    }

    private void renderUpgradeAction(Inventory inv, UUID uuid, SessionState state, UpgradeQuote quote,
                                     Map<String,Long> stock, boolean loaded) {
        ItemInstance selected = resolveSelectedEquippedItem(uuid, state);
        List<Component> lore = new ArrayList<>();
        if (selected != null) {
            lore.addAll(upgradePreview(selected, itemRegistry, enhancementConfig, quote));
            if (state.priceUnavailable && !selected.tier().isMax())
                lore.add(Component.text("Chưa đọc được ví và số lần trượt.", NamedTextColor.YELLOW));
        } else {
            selectionHint(uuid, false).forEach(s -> lore.add(Component.text(s, NamedTextColor.GRAY)));
            if (loaded) {
                lore.add(Component.text("Ví vật liệu", GOLD_ACCENT));
                for (String line : stockLines(stock,itemRegistry))
                    lore.add(Component.text(line, stock == null ? NamedTextColor.YELLOW : NamedTextColor.AQUA));
            } else lore.add(Component.text("Xem ví: /ashen hunt wallet", NamedTextColor.AQUA));
        }
        appendUnconfirmedArmorHint(uuid, lore);
        if (state.feedback() != null) {
            lore.add(Component.text(state.feedback(), NamedTextColor.WHITE));
        }
        inv.setItem(ACTION_SLOT, ItemBuilder.of(Material.SMITHING_TABLE)
                .name(Component.text("Nâng bậc trang bị", GOLD_ACCENT, TextDecoration.BOLD))
                .lore(lore)
                .hideFlags()
                .build());
    }

    private void renderRepairTab(Inventory inv, UUID uuid, SessionState state, boolean forge) {
        renderEquippedItems(inv, uuid, state, forge);
        ItemInstance selected = resolveSelectedEquippedItem(uuid, state);
        List<Component> lore = new ArrayList<>();
        if (selected != null) {
            int missing = selected.durability().max() - selected.durability().current();
            long cost = enhancementConfig.getRepair().calculateCost(missing);
            lore.add(Component.text("Độ bền: " + selected.durability().current() + "/" + selected.durability().max(), NamedTextColor.AQUA));
            lore.add(Component.text(missing == 0 ? "Độ bền đã đầy." : "Chi phí sửa: " + cost + " vàng", NamedTextColor.GOLD));
            if (selected.sockets().brokenSockets() > 0) {
                lore.add(Component.text("Ô rune hỏng (" + selected.sockets().brokenSockets() + "): sửa ở tab Rune.", NamedTextColor.RED));
            }
        } else {
            selectionHint(uuid, false).forEach(s -> lore.add(Component.text(s, NamedTextColor.GRAY)));
        }
        appendUnconfirmedArmorHint(uuid, lore);
        if (state.feedback() != null) {
            lore.add(Component.text(state.feedback(), NamedTextColor.WHITE));
        }
        inv.setItem(ACTION_SLOT, ItemBuilder.of(Material.GRINDSTONE)
                .name(Component.text("Sửa Chữa Trang Bị", NamedTextColor.GREEN, TextDecoration.BOLD))
                .lore(lore)
                .hideFlags()
                .build());
    }

    private boolean canUnlock(ItemInstance item) {
        return itemRegistry.findTemplate(item.templateId()).filter(t ->
                (long) item.sockets().unlockedSockets() + item.sockets().brokenSockets() < t.maxSockets()).isPresent();
    }

    static List<Component> runePreview(RuneDefinition rune, ItemInstance item) {
        // Infusion inserts the bare rune ID. The provider treats this as level one.
        var rarity = item == null ? Rarity.COMMON : item.rarity();
        var bonus = new EquipmentStatProvider.RuneBonus(rune, 1, rarity);
        List<Component> lines = new ArrayList<>();
        lines.add(Component.text(item == null ? "Cấp 1 • Chỉ số gốc" :
                "Cấp 1 • " + rarity.getDisplayName() + " • Nếu khảm thành công", NamedTextColor.GRAY));
        lines.add(Component.text(WeaponTooltip.runeValues(bonus), NamedTextColor.LIGHT_PURPLE));
        if (item == null) {
            lines.add(Component.text("Chọn trang bị để xem chỉ số theo độ hiếm.", NamedTextColor.YELLOW));
        } else {
            if (item.isBroken())
                lines.add(Component.text("Trang bị hỏng không nhận chỉ số.", NamedTextColor.RED));
            if (item.sockets().brokenSockets() > 0)
                lines.add(Component.text("Cần sửa ô rune trước.", NamedTextColor.YELLOW));
            else if (item.sockets().freeSockets() == 0)
                lines.add(Component.text("Chưa có ô rune trống.", NamedTextColor.YELLOW));
        }
        return List.copyOf(lines);
    }

    private void renderRuneTab(Inventory inv, UUID uuid, SessionState state, boolean forge) {
        renderEquippedItems(inv, uuid, state, forge);
        ItemInstance selectedItem = resolveSelectedEquippedItem(uuid, state);
        List<RuneDefinition> runes = new ArrayList<>(itemRegistry.getRunes().values());
        for (int i = 0; i < 6 && i < runes.size(); i++) {
            RuneDefinition rune = runes.get(i);
            boolean selected = rune.id().equals(state.selectedRuneId());
            var details = new ArrayList<>(runePreview(rune, selectedItem));
            details.add(Component.text(selected ? "◆ Đang chọn" : "Nhấn để chọn rune",
                    selected ? NamedTextColor.GREEN : NamedTextColor.GRAY));
            inv.setItem(28 + i, ForgeIcon.button(PaperAssetResolver.resolveMaterial(rune.asset(), Material.DIAMOND), forge, rune.id())
                    .name(Component.text(rune.displayName(), selected ? GOLD_ACCENT : NamedTextColor.WHITE, TextDecoration.BOLD))
                    .lore(details)
                    .persistentString(actionKey, "rune:" + rune.id())
                    .hideFlags()
                    .build());
        }
        List<Component> lore = new ArrayList<>();
        String actionName = "Chọn trang bị";
        if (selectedItem != null) {
            lore.add(Component.text(itemRegistry.findTemplate(selectedItem.templateId()).map(t -> t.displayName()).orElse("Trang bị")
                    + " [" + selectedItem.tier() + "]", GOLD_ACCENT));
            if (selectedItem.sockets().brokenSockets() > 0) {
                actionName = "Sửa ô rune hỏng";
                lore.add(Component.text("Sửa ô rune hỏng (" + enhancementConfig.getRuneInfusion().repairBrokenSocketGoldCost() + "g)", NamedTextColor.RED));
            } else if (selectedItem.sockets().freeSockets() <= 0) {
                actionName = canUnlock(selectedItem) ? "Mở ô rune" : "Đã hết ô rune";
                lore.add(Component.text(canUnlock(selectedItem)
                        ? "Mở ô Rune (" + enhancementConfig.getRuneInfusion().unlockSocketGoldCost() + "g)"
                        : "Không thể mở thêm ô Rune.", NamedTextColor.YELLOW));
            } else {
                var rule = enhancementConfig.getRuneInfusion();
                var rune = state.selectedRuneId() == null ? null : itemRegistry.findRune(state.selectedRuneId()).orElse(null);
                actionName = rune == null ? "Chọn rune" : "Khảm rune";
                lore.add(Component.text(rune == null ? "Chọn Rune để khảm." : rune.displayName(), NamedTextColor.AQUA));
                if (rune != null) lore.addAll(runePreview(rune, selectedItem));
                lore.add(Component.text("Khảm: " + rule.infusionGoldCost() + "g • "
                        + SmithFeedback.percent(rule.infusionSuccessRate()), NamedTextColor.GREEN));
                if (rule.infusionSuccessRate() < 1)
                    lore.add(Component.text(rule.brokenSocketOnFail()
                            ? "Thất bại vẫn tốn phí và hỏng một ô Rune."
                            : "Thất bại vẫn tốn phí, ô Rune còn nguyên.", NamedTextColor.RED));
            }
        } else {
            selectionHint(uuid, true).forEach(s -> lore.add(Component.text(s, NamedTextColor.GRAY)));
        }
        if (state.feedback() != null) {
            lore.add(Component.text(state.feedback(), NamedTextColor.WHITE));
        }
        inv.setItem(ACTION_SLOT, ItemBuilder.of(Material.ENCHANTING_TABLE)
                .name(Component.text(actionName, GOLD_ACCENT, TextDecoration.BOLD))
                .lore(lore)
                .hideFlags()
                .build());
    }

    static Material fusionIcon(ItemRegistry registry, Tier source) {
        return registry.findStone(source)
                .map(stone -> PaperAssetResolver.resolveMaterial(stone.asset(), Material.AMETHYST_SHARD))
                .orElse(Material.AMETHYST_SHARD);
    }

    private ItemBuilder stoneCard(Tier tier, boolean foundry) {
        var icon=ItemBuilder.of(fusionIcon(itemRegistry,tier));
        itemRegistry.findStone(tier).ifPresent(stone ->
                icon.icon(ForgeIcon.supply(foundry,stone.id(),stone.asset().modelKey())));
        return icon;
    }

    private void renderFusionTab(Inventory inv, SessionState state, boolean foundry) {
        Tier[] tiers = {Tier.T1, Tier.T2, Tier.T3, Tier.T4, Tier.T5, Tier.T6};
        for (int i = 0; i < tiers.length; i++) {
            Tier t = tiers[i];
            boolean selected = t == state.selectedFusionSourceTier();
            inv.setItem(CONTENT_SLOTS[i], stoneCard(t,foundry)
                    .name(Component.text("5x " + t.name() + " -> 1x " + t.next().orElse(Tier.T7).name(),
                            selected ? GOLD_ACCENT : NamedTextColor.WHITE, TextDecoration.BOLD))
                    .lore(fusionLore(t,selected))
                    .persistentString(actionKey, "fusion:" + t.name())
                    .hideFlags()
                    .build());
        }
        Tier src = state.selectedFusionSourceTier();
        src.next().ifPresent(dest -> {
            inv.setItem(FIRST_PREVIEW,ForgeIcon.preview(stoneCard(src,foundry)
                    .name(Component.text("Cần 5 đá "+src.name(),GOLD_ACCENT))));
            inv.setItem(SECOND_PREVIEW,ForgeIcon.preview(stoneCard(dest,foundry)
                    .name(Component.text("Nhận 1 đá "+dest.name(),NamedTextColor.GREEN))));
        });
        fusionAction(inv,state,List.of());
    }

    private void fusionAction(Inventory inv, SessionState state, List<Component> budget) {
        Tier src = state.selectedFusionSourceTier();
        List<Component> lore = new ArrayList<>();
        lore.add(Component.text("Dung hợp: 5x " + src.name() + " -> 1x " + src.next().orElse(Tier.T7).name(), NamedTextColor.AQUA));
        lore.add(Component.text("Chi phí: " + enhancementConfig.getStoneFusion().goldCost() + " vàng", NamedTextColor.GOLD));
        if (state.priceUnavailable) lore.add(Component.text("Chưa xác minh được ví.",NamedTextColor.YELLOW));
        else if (budget.isEmpty()) lore.add(Component.text("Đang kiểm tra ví…",NamedTextColor.GRAY));
        else lore.addAll(budget);
        lore.addAll(fusionLore(src,null));
        if (state.feedback() != null) {
            lore.add(Component.text(state.feedback(), NamedTextColor.WHITE));
        }
        inv.setItem(ACTION_SLOT, ItemBuilder.of(Material.AMETHYST_CLUSTER)
                .name(Component.text("Dung Hợp Đá 5:1", GOLD_ACCENT, TextDecoration.BOLD))
                .lore(lore)
                .hideFlags()
                .build());
    }

    private List<Component> fusionLore(Tier tier,Boolean selected){
        List<Component> lines=new ArrayList<>();
        for(String hint:ForgeSources.fusionAdvice(tier,enhancementConfig))
            lines.add(Component.text(hint,lines.isEmpty()?NamedTextColor.AQUA:NamedTextColor.YELLOW));
        if(selected!=null)lines.add(Component.text(selected?">> Đang chọn <<":"Nhấn để chọn",
                selected?NamedTextColor.GREEN:NamedTextColor.GRAY));
        return lines;
    }

    private List<String> previewLines(UUID uuid, SessionState state) {
        ItemInstance selected = resolveSelectedEquippedItem(uuid, state);
        if (selected == null) return selectionHint(uuid, false);
        var character = characterManager.getCached(uuid).orElse(null);
        var lines = new ArrayList<>(compareTier(character, selected, equipmentManager, statManager));
        if (character != null) lines.addAll(setPreview(character, equipmentManager));
        return List.copyOf(lines);
    }

    static List<String> setPreview(CharacterData character, EquipmentManager equipment) {
        var registry = equipment.getRegistry();
        var counts = new java.util.TreeMap<String, Integer>();
        var current = equipment.getEffectiveLoadout(character.getUuid());
        for (var item : current.equippedItems()) {
            if (item.isBroken() || !item.isOwnedBy(character.getUuid()) || item.generation() != character.generation()) continue;
            registry.findTemplate(item.templateId()).map(ItemTemplate::setId)
                    .ifPresent(id -> counts.merge(id, 1, Integer::sum));
        }
        var lines = new ArrayList<String>();
        counts.forEach((id, count) -> registry.findSet(id).ifPresent(set -> {
            lines.add(set.displayName() + " • " + count + "/" + set.pieceTemplateIds().size());
            for (int threshold : List.of(2, 4, 6)) {
                var values = switch (threshold) {
                    case 2 -> set.bonus2();
                    case 4 -> set.bonus4();
                    default -> set.bonus6();
                };
                if (values.isEmpty()) continue;
                var labels = new java.util.StringJoiner("  ");
                values.forEach((stat, value) -> labels.add(stat.name() + " " + (value > 0 ? "+" : "")
                        + java.math.BigDecimal.valueOf(value).stripTrailingZeros().toPlainString()));
                lines.add(threshold + " món " + (count >= threshold ? "đang dùng" : "chưa đủ") + " • " + labels);
            }
        }));
        return List.copyOf(lines);
    }

    static List<String> compareTier(CharacterData character, ItemInstance item, EquipmentManager equipment, StatManager stats) {
        if (character == null || stats == null || item.isBroken()) return List.of("Trang bị chưa sẵn sàng.");
        var current = equipment.getEffectiveLoadout(character.getUuid());
        var template = equipment.getRegistry().findTemplate(item.templateId()).orElse(null);
        if (template == null || !current.get(template.slot()).filter(item::equals).isPresent())
            return List.of("Trang bị chưa có hiệu lực. Hãy chọn lại.");
        if (item.tier() == Tier.T7) return List.of("Đã đạt bậc tối đa T7.");
        ItemInstance next = item.withTier(item.tier().next().orElseThrow());
        try {
            equipment.validateEquip(character, template.slot(), next);
        } catch (IllegalArgumentException unavailable) {
            return List.of("Chưa đủ điều kiện sử dụng bậc tiếp theo.");
        }
        CharacterStats a = equipment.previewWithLoadout(character, current, stats);
        CharacterStats b = equipment.previewWithLoadout(character, current.withEquipped(template.slot(), next), stats);
        List<String> lines = new ArrayList<>();
        lines.add(template.displayName() + " • " + item.tier() + " → " + next.tier() + " nếu thành công");
        if (template.slot() == EquipmentSlot.WEAPON)
            delta(lines, "Sức mạnh vũ khí", template.scaledWeaponPower(item.tier(), item.rarity()),
                    template.scaledWeaponPower(next.tier(), next.rarity()));
        for (StatType type : StatType.values()) delta(lines, type.name(), a.getFinal(type), b.getFinal(type));
        for (ResourceType type : ResourceType.values())
            delta(lines, type.name() + " tối đa", a.getMaxResource(type), b.getMaxResource(type));
        if (lines.size() == 1) lines.add("Không đổi chỉ số ở độ chính xác hiển thị.");
        return List.copyOf(lines);
    }

    private static void delta(List<String> lines, String label, double current, double next) {
        String a = String.format(java.util.Locale.ROOT, "%.2f", current);
        String b = String.format(java.util.Locale.ROOT, "%.2f", next);
        if (!a.equals(b)) lines.add(label + "  " + a + " → " + b);
    }

    private void renderStatPreviewTab(Inventory inv, UUID uuid, SessionState state, boolean forge) {
        renderEquippedItems(inv, uuid, state, forge);
        List<Component> lore = new ArrayList<>();
        for (String line : previewLines(uuid, state)) lore.add(Component.text(line, NamedTextColor.AQUA));
        if (resolveSelectedEquippedItem(uuid, state) != null) lore.add(Component.text("Nhấn để đọc trong chat", NamedTextColor.GRAY));
        inv.setItem(ACTION_SLOT, ItemBuilder.of(Material.SPYGLASS)
                .name(Component.text("Xem trước chỉ số", GOLD_ACCENT, TextDecoration.BOLD))
                .lore(lore)
                .hideFlags()
                .build());
    }

    // Suggest only. The player must wear the item and submit the command in the current session.
    static Optional<Component> equipHint(EquipmentSlot slot) {
        String step = switch (slot) {
            case HELMET -> "Đội mũ";
            case CHESTPLATE -> "Mặc áo giáp";
            case LEGGINGS -> "Mặc quần giáp";
            case BOOTS -> "Mang giày";
            case WEAPON -> "Cầm vũ khí";
            case RING, AMULET -> "Đặt " + WeaponTooltip.accessoryPosition(slot);
        };
        String command = slot.isWearable() ? "/ashen equip " + slot.name().toLowerCase(java.util.Locale.ROOT) : "/ashen equip";
        return Optional.of(Component.text(step + " rồi nhập ", NamedTextColor.GRAY)
                .append(Component.text(command, NamedTextColor.GOLD)
                        .clickEvent(net.kyori.adventure.text.event.ClickEvent.suggestCommand(command))
                        .hoverEvent(Component.text("Bấm để điền lệnh vào chat", NamedTextColor.AQUA))));
    }

    static List<String> selectionHint(boolean empty, boolean rune) {
        if (empty) return List.of("Chưa có trang bị RPG đang dùng.",
                "Mặc đúng món rồi nhập lệnh tương ứng.",
                "Mũ • /ashen equip helmet",
                "Áo • /ashen equip chestplate",
                "Quần • /ashen equip leggings",
                "Giày • /ashen equip boots",
                WeaponTooltip.accessoryPosition(EquipmentSlot.RING) + " • /ashen equip ring",
                WeaponTooltip.accessoryPosition(EquipmentSlot.AMULET) + " • /ashen equip amulet",
                "Cầm vũ khí • /ashen equip");
        return rune ? List.of("Chọn trang bị ở trên.", "Chọn rune nếu còn ô trống.")
                : List.of("Chọn trang bị ở trên.");
    }

    private List<String> selectionHint(UUID uuid, boolean rune) {
        return selectionHint(equipmentManager.getLoadout(uuid).isEmpty(), rune);
    }

    /** Menu-only footer. The physical item retains its equip instructions and custody metadata. */
    static List<Component> forgeLore(ItemTemplate template, ItemInstance item, ItemRegistry registry,
                                     Tab tab, boolean selected, EnhancementConfig config) {
        var lines = new ArrayList<>(WeaponTooltip.of(template, item, registry).lore());
        if (!item.isBroken()) lines.removeLast();
        if (tab == Tab.REPAIR) {
            var wear = item.durability();
            if (wear.isFull()) {
                lines.add(Component.text("Độ bền đã đầy.", NamedTextColor.GREEN));
                return List.copyOf(lines);
            }
            long cost = config.getRepair().calculateCost(wear.max() - wear.current());
            lines.add(Component.text("Chi phí sửa: " + cost + " vàng", NamedTextColor.GOLD));
        }
        lines.add(Component.text(selected ? "Đang chọn" : "Nhấn để chọn",
                selected ? NamedTextColor.GREEN : NamedTextColor.GRAY));
        return List.copyOf(lines);
    }

    private void appendUnconfirmedArmorHint(UUID uuid, List<Component> lore) {
        Player p = org.bukkit.Bukkit.getPlayer(uuid);
        if (p == null) return;
        var loadout = equipmentManager.getLoadout(uuid);
        var inv = p.getInventory();
        var missing = new ArrayList<String>();
        checkUnconfirmedArmor(inv.getHelmet(), EquipmentSlot.HELMET, "helmet", loadout, missing);
        checkUnconfirmedArmor(inv.getChestplate(), EquipmentSlot.CHESTPLATE, "chestplate", loadout, missing);
        checkUnconfirmedArmor(inv.getLeggings(), EquipmentSlot.LEGGINGS, "leggings", loadout, missing);
        checkUnconfirmedArmor(inv.getBoots(), EquipmentSlot.BOOTS, "boots", loadout, missing);
        if (!missing.isEmpty()) lore.add(Component.text("Giáp đang mặc chưa xác nhận", NamedTextColor.YELLOW));
        for (String slot : missing) lore.add(Component.text("/ashen equip " + slot, NamedTextColor.AQUA));
    }

    private void checkUnconfirmedArmor(ItemStack worn, EquipmentSlot slot, String cmdName,
                                       com.ashenrealms.rpg.items.EquipmentLoadout loadout, List<String> missing) {
        if (worn == null || worn.getType().isAir() || !worn.hasItemMeta()) return;
        var pdc = worn.getItemMeta().getPersistentDataContainer();
        if (!pdc.has(itemTemplateKey,PersistentDataType.STRING) || !pdc.has(itemInstanceKey,PersistentDataType.STRING)) return;
        String tpl = pdc.get(itemTemplateKey,PersistentDataType.STRING);
        if (tpl == null || !tpl.startsWith("armor_ashen_")) return;
        String instance = pdc.get(itemInstanceKey,PersistentDataType.STRING);
        if (loadout.get(slot).filter(i -> i.instanceId().toString().equals(instance)).isEmpty()) missing.add(cmdName);
    }

    private void renderEquippedItems(Inventory inv, UUID uuid, SessionState state, boolean forge) {
        Map<EquipmentSlot, ItemInstance> slots = equipmentManager.getLoadout(uuid).slots();
        ItemInstance chosen = state.resolve(uuid, slots);
        if (slots.isEmpty()) {
            inv.setItem(13, ItemBuilder.of(Material.PAPER)
                    .name(Component.text("Hướng dẫn trang bị", GOLD_ACCENT))
                    .lore(selectionHint(true, false).stream()
                            .map(s -> (Component) Component.text(s, NamedTextColor.WHITE)).toList())
                    .hideFlags().build());
            return;
        }
        int idx = 0;
        for (Map.Entry<EquipmentSlot, ItemInstance> entry : slots.entrySet()) {
            if (idx >= 7) {
                break;
            }
            ItemInstance item = entry.getValue();
            ItemTemplate tpl = itemRegistry.findTemplate(item.templateId()).orElse(null);
            Material mat = tpl != null ? PaperAssetResolver.resolveMaterial(tpl.asset(), Material.IRON_CHESTPLATE) : Material.IRON_CHESTPLATE;
            boolean selected = item.equals(chosen);
            inv.setItem(CONTENT_SLOTS[idx++], decorate(ForgeIcon.preview(ForgeIcon.button(mat, forge, item.templateId())
                    .name(Component.text((tpl != null ? tpl.displayName() : item.templateId())
                                    + " [" + item.tier().name() + "]",
                            selected ? GOLD_ACCENT : NamedTextColor.AQUA, TextDecoration.BOLD))
                    .lore(tpl != null ? forgeLore(tpl, item, itemRegistry, state.activeTab(), selected, enhancementConfig) : List.of(
                            Component.text("Slot: " + entry.getKey().name(), NamedTextColor.GRAY),
                            Component.text("Độ bền: " + item.durability().current() + "/" + item.durability().max(), NamedTextColor.WHITE),
                            Component.text("Sockets: " + item.sockets().socketedRunes().size() + "/"
                                    + item.sockets().unlockedSockets() + " (Broken: " + item.sockets().brokenSockets() + ")", NamedTextColor.YELLOW)
                    ))
                    .persistentString(actionKey, SessionState.token(item))), uuid, state.generation, item.templateId(), item.tier()));
        }
    }

    private ItemInstance resolveSelectedEquippedItem(UUID uuid, SessionState state) {
        Map<EquipmentSlot, ItemInstance> slots = equipmentManager.getLoadout(uuid).slots();
        return state.resolve(uuid, slots);
    }

    private static String extractJsonField(String json, String field) {
        if (json == null) {
            return null;
        }
        String key = "\"" + field + "\":\"";
        int start = json.indexOf(key);
        if (start < 0) {
            return null;
        }
        int valStart = start + key.length();
        int end = json.indexOf('"', valStart);
        return end > valStart ? json.substring(valStart, end) : null;
    }

    private void log(Level level, String msg) {
        Logger logger = plugin.getLogger();
        if (logger != null) {
            logger.log(level, msg);
        }
    }

    private void log(Level level, String msg, Throwable ex) {
        Logger logger = plugin.getLogger();
        if (logger != null) {
            logger.log(level, msg, ex);
        }
    }
}
