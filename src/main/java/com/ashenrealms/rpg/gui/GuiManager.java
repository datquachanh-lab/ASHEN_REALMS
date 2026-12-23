package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.CharacterGender;
import com.ashenrealms.rpg.character.IdentitySnapshot;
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

    private com.ashenrealms.rpg.skills.SkillCatalog journalCatalog;

    public void attachSkillCatalog(com.ashenrealms.rpg.skills.SkillCatalog catalog) {
        journalCatalog = catalog;
    }

    public void openJournal(org.bukkit.entity.Player player, com.ashenrealms.rpg.character.CharacterData data,
                            boolean skills) {
        var id = player.getUniqueId();
        if (!id.equals(data.getUuid())) return;
        if (skills) {
            if (journalCatalog != null && statManager != null) {
                boolean confirmed = resourceManager != null && !resourceManager.isCustodyPending(id);
                PlayerJournal.skills(player, data, journalCatalog, new SkillReadout(data, statManager, confirmed));
            }
            else player.sendMessage("Sổ kỹ năng chưa sẵn sàng.");
            return;
        }
        if (resourceManager == null || statManager == null || resourceManager.isCustodyPending(id)) {
            player.sendMessage("Đang đối soát trang bị. Hãy mở lại hồ sơ sau.");
            return;
        }
        var stats = statManager.getStats(id).orElse(null);
        var pool = resourceManager.getSnapshot(id).orElse(null);
        if (stats == null || pool == null || !id.equals(stats.getOwnerUuid()) || !id.equals(pool.getOwnerUuid())) {
            player.sendMessage("Chỉ số chưa sẵn sàng.");
            return;
        }
        var world=player.getWorld();
        var place=com.ashenrealms.rpg.world.TowerPortal.place(world==null?null:world.getName());
        PlayerJournal.profile(player, data, stats, pool, place, plugin.getWeapons() == null
                ? java.util.Optional.empty() : plugin.getWeapons().profileWeapon(player, data),
                plugin.getWeapons() == null ? java.util.List.of() : plugin.getWeapons().profileSet(player, data));
    }

    public void openGear(Player player, CharacterData data) {
        if (!player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_PROFILE)
                || !player.getUniqueId().equals(data.getUuid())) return;
        if (plugin.getWeapons()!=null) {
            var sheet=plugin.getWeapons().gearSheet(player,data);
            if (sheet.isPresent()) {
                PlayerJournal.gear(player,data,sheet.get());
                return;
            }
        }
        player.sendMessage(MessageUtils.warn("Chưa xác minh được trang bị. Hãy mở lại bảng sau."));
    }

    public void pointProfile(Player player, AshenGuiHolder holder, int slot, boolean rightClick) {
        if (plugin.getWeapons()==null || !(holder.styled() ? ProfileSet.portrait(slot) : slot==50)) return;
        var id = player.getUniqueId();
        long epoch = characterManager.sessions().currentEpoch(id);
        long generation = characterManager.generation(id);
        plugin.getServer().getScheduler().runTask(plugin, () -> {
            if (!player.isOnline() || !characterManager.sessions().isCurrent(id,epoch)
                    || characterManager.generation(id) != generation
                    || player.getOpenInventory().getTopInventory().getHolder(false) != holder
                    || !player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_PROFILE)) return;
            characterManager.getCached(id).ifPresent(data -> {
                if (!holder.styled() || rightClick) {
                    openGear(player,data);
                    return;
                }
                var set = plugin.getWeapons().profileSet(player, data);
                if (set.isEmpty()) return;
                player.closeInventory();
                set.forEach(line -> player.sendMessage(MessageUtils.info(line)));
            });
        });
    }

    private final AshenRPG plugin;
    private final CharacterManager characterManager;
    private final StatManager statManager;
    private final ResourceManager resourceManager;
    private final NamespacedKey raceKey;
    private final NamespacedKey genderKey;
    private final NamespacedKey classKey;
    private final Map<UUID,Long> pendingSelections = new ConcurrentHashMap<>();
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
        if (pendingSelections.containsKey(uuid)) {
            player.sendMessage(MessageUtils.info("Yêu cầu chọn Chủng tộc của bạn đang được xử lý..."));
            return false;
        }

        Optional<CharacterData> cached = characterManager.getCached(uuid);
        if (cached.isPresent() && cached.get().hasRace()) {
            player.sendMessage(MessageUtils.warn("Bạn đã chọn Chủng tộc ("
                    + cached.get().getRace().getDisplayName() + ") trước đó."));
            return false;
        }

        var inventory=RaceSelectionGui.create(raceKey,originsReady(player));
        if(player.openInventory(inventory)==null
                || player.getOpenInventory().getTopInventory().getHolder(false)!=inventory.getHolder(false))return false;
        openGuis.put(uuid, AshenGuiHolder.GuiType.RACE_SELECTION);
        return true;
    }

    private boolean originsReady(Player p){
        var appearance=plugin.getAppearance();
        return RoyalUi.regalia(p) && appearance!=null && (RoyalUi.ORIGINS_SHA1.equals(appearance.regaliaSha1())
                || RoyalUi.STEPS_SHA1.equals(appearance.regaliaSha1()));
    }

    private boolean stepsReady(Player p){
        var appearance=plugin.getAppearance();
        return RoyalUi.regalia(p) && appearance!=null && RoyalUi.STEPS_SHA1.equals(appearance.regaliaSha1());
    }

    public void upgradeRacePanel(Player p){
        if(!(p.getOpenInventory().getTopInventory().getHolder(false) instanceof AshenGuiHolder old)
                || old.getGuiType()!=AshenGuiHolder.GuiType.RACE_SELECTION || old.styled())return;
        plugin.getServer().getScheduler().runTask(plugin,()->{
            if(!p.isOnline() || plugin.getServer().getPlayer(p.getUniqueId())!=p || !plugin.authenticated(p)
                    || !originsReady(p) || !isValidOpenGui(p,AshenGuiHolder.GuiType.RACE_SELECTION)
                    || p.getOpenInventory().getTopInventory().getHolder(false)!=old
                    || old.racePreview.current()!=null)return;
            old.refreshing();
            openRaceSelection(p);
        });
    }

    private record Choice(AshenGuiHolder holder, IdentitySnapshot token) {}
    private final Map<UUID,Choice> choices = new ConcurrentHashMap<>();

    public void pointHunt(Player p,AshenGuiHolder holder,int slot){
        var guide=holder.hunt();
        if(guide==null || !guide.pointsTo(slot))return;
        plugin.getServer().getScheduler().runTask(plugin,()->{
            if(!p.isOnline() || p.getOpenInventory().getTopInventory().getHolder(false)!=holder)return;
            p.closeInventory();
            if(plugin.getCombat()!=null)plugin.getCombat().hunt(p,guide,slot);
        });
    }

    public void pointTower(Player player,AshenGuiHolder holder,int slot){
        var choice=TowerDirectory.select(holder,slot);
        if(choice==null)return;
        plugin.getServer().getScheduler().runTask(plugin,()->{
            if(!player.isOnline() || player.getOpenInventory().getTopInventory().getHolder(false)!=holder)return;
            if(choice.warning()!=null){
                player.closeInventory();
                player.sendMessage("§e"+choice.warning());
                return;
            }
            player.closeInventory();
            if(plugin.getCombat()!=null)plugin.getCombat().pointTower(player,choice.target());
        });
    }

    public void openGenderSelection(Player player) {
        if (!player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_RACE)) return;
        var s=plugin.getIdentity().current(player);
        if (s==null || pendingSelections.containsKey(player.getUniqueId())) {
            player.sendMessage(MessageUtils.warn("Cần tải nhân vật và chọn tộc trước bằng /ashen race."));
            return;
        }
        var inventory=OriginSteps.genders(genderKey,s.race(),s.gender(),stepsReady(player));
        var holder=(AshenGuiHolder)inventory.getHolder(false);
        if(player.openInventory(inventory)==null || player.getOpenInventory().getTopInventory().getHolder(false)!=holder)return;
        openGuis.put(s.id(),AshenGuiHolder.GuiType.GENDER_SELECTION);
        choices.put(s.id(),new Choice(holder,s));
    }

    public void handleGenderClick(Player player,int slot,ItemStack item) {
        var id=player.getUniqueId();
        var menu=choices.get(id);
        if(menu==null || item==null || !item.hasItemMeta())return;
        var holder=menu.holder();
        if(player.getOpenInventory().getTopInventory().getHolder(false)!=holder || holder.styled() && !stepsReady(player))return;
        var tag=item.getItemMeta().getPersistentDataContainer().get(genderKey,PersistentDataType.STRING);
        var option=OriginSteps.gender(slot,holder.styled());
        if(option!=null){
            if(!holder.stepChoice.select(option.name(),tag))return;
            OriginSteps.button(holder.getInventory(),genderKey,tag,option.label);
            return;
        }
        if(!holder.stepChoice.confirms(slot,tag))return;
        var gender=CharacterGender.valueOf(tag);
        plugin.getServer().getScheduler().runTask(plugin,()->{
            if (!isValidOpenGui(player,AshenGuiHolder.GuiType.GENDER_SELECTION)
                    || player.getOpenInventory().getTopInventory().getHolder()!=menu.holder()
                    || !holder.stepChoice.confirms(slot,tag) || !choices.remove(id,menu)) return;
            player.closeInventory();
            plugin.getIdentity().choose(player,menu.token(),gender);
        });
    }

    public boolean openClassSelection(Player player) {
        UUID uuid = player.getUniqueId();
        if (characterManager.isLoading(uuid)) {
            player.sendMessage(MessageUtils.warn(SelectionResult.CHARACTER_NOT_LOADED.getMessage()));
            return false;
        }
        if (pendingSelections.containsKey(uuid)) {
            player.sendMessage(MessageUtils.info("Yêu cầu chọn Class của bạn đang được xử lý..."));
            return false;
        }

        Optional<CharacterData> cached = characterManager.getCached(uuid);
        SelectionResult eligibility = characterManager.canSelectClass(cached.orElse(null));
        if (!eligibility.isSuccess()) {
            player.sendMessage(MessageUtils.warn(eligibility.getMessage()));
            if(eligibility==SelectionResult.TUTORIAL_NOT_COMPLETED && plugin.getCombat()!=null){
                String hint=plugin.getCombat().trainingHint(player);
                if(hint!=null && !hint.isBlank())player.sendMessage(MessageUtils.info(hint));
            }
            return false;
        }
        BlacksmithGui smith = player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_BLACKSMITH)
                ? plugin.getBlacksmithGui() : null;
        CharacterData profile = cached.orElseThrow();
        var inventory=ClassSelectionGui.create(classKey,smith,profile.getGold(),profile.getRace(),stepsReady(player));
        if(player.openInventory(inventory)==null || player.getOpenInventory().getTopInventory().getHolder(false)!=inventory.getHolder(false))return false;
        openGuis.put(uuid,AshenGuiHolder.GuiType.CLASS_SELECTION);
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

        if (!(player.getOpenInventory().getTopInventory().getHolder(false) instanceof AshenGuiHolder holder)
                || holder.styled() && !originsReady(player)
                || clickedItem==null || !clickedItem.hasItemMeta())return;
        String raceId=clickedItem.getItemMeta().getPersistentDataContainer().get(raceKey,PersistentDataType.STRING);
        if(raceId==null)return;
        Race chosenRace=Race.fromId(raceId).orElse(null);
        if(holder.racePreview.choose(rawSlot,holder.styled(),chosenRace)){
            RaceSelectionGui.preview(holder,raceKey,chosenRace);
            player.sendMessage(MessageUtils.info(chosenRace.getDisplayName()+" · "+chosenRace.homelandLabel()
                    +" · Nhấn ngọc lục bảo để xác nhận."));
            return;
        }
        if(!holder.racePreview.confirms(rawSlot,chosenRace)){
            player.sendMessage(MessageUtils.error(SelectionResult.INVALID_SELECTION.getMessage()));
            return;
        }

        Optional<CharacterData> cached = characterManager.getCached(uuid);
        if (cached.isPresent() && cached.get().hasRace()) {
            player.closeInventory();
            player.sendMessage(MessageUtils.warn(SelectionResult.ALREADY_SELECTED.getMessage()));
            return;
        }

        long epoch=characterManager.sessions().currentEpoch(uuid);
        if (epoch<=0 || pendingSelections.putIfAbsent(uuid,epoch)!=null) {
            return;
        }

        openGuis.remove(uuid);
        player.closeInventory();
        player.sendMessage(MessageUtils.info("Đang lưu lựa chọn Chủng tộc " + chosenRace.getDisplayName() + "..."));

        characterManager.selectRace(uuid, player.getName(), chosenRace).whenComplete((result, throwable) -> {
            pendingSelections.remove(uuid,epoch);
            if (!plugin.isEnabled()) {
                return;
            }
            plugin.getServer().getScheduler().runTask(plugin, () -> {
                if (!plugin.isEnabled() || !player.isOnline() || !characterManager.sessions().isCurrent(uuid,epoch)) {
                    return;
                }
                if (throwable != null || result == null) {
                    plugin.getLogger().log(Level.SEVERE, "Async race selection failed for " + uuid, throwable);
                    player.sendMessage(MessageUtils.error(SelectionResult.DATABASE_ERROR.getMessage()));
                    return;
                }
                if (result.isSuccess()) {
                    recalculateAndSavePersistedResources(uuid);
                    plugin.getIdentity().loaded(player);
                    player.sendMessage(MessageUtils.success(
                            "Bạn đã chọn Chủng tộc " + chosenRace.getDisplayName()
                                    + " (" + chosenRace.homelandLabel() + ")."));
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

        if(!(player.getOpenInventory().getTopInventory().getHolder(false) instanceof AshenGuiHolder holder)
                || holder.styled() && !stepsReady(player) || clickedItem==null || !clickedItem.hasItemMeta())return;
        var role=OriginSteps.role(rawSlot,holder.styled());
        String classId=clickedItem.getItemMeta().getPersistentDataContainer().get(classKey,PersistentDataType.STRING);
        if(role!=null){
            if(!holder.stepChoice.select(role.getId(),classId))return;
            OriginSteps.button(holder.getInventory(),classKey,classId,role.getDisplayName());
            return;
        }
        if(!holder.stepChoice.confirms(rawSlot,classId))return;
        PlayerClass chosenClass=PlayerClass.fromId(classId).orElseThrow();

        SelectionResult preCheck = characterManager.canSelectClass(characterManager.getCached(uuid).orElse(null));
        if (!preCheck.isSuccess()) {
            player.closeInventory();
            player.sendMessage(MessageUtils.warn(preCheck.getMessage()));
            return;
        }

        long epoch=characterManager.sessions().currentEpoch(uuid);
        if (epoch<=0 || pendingSelections.putIfAbsent(uuid,epoch)!=null) {
            return;
        }


        openGuis.remove(uuid);
        player.closeInventory();
        player.sendMessage(MessageUtils.info("Đang lưu lựa chọn Class " + chosenClass.getDisplayName() + "..."));

        characterManager.selectClass(uuid, chosenClass).whenComplete((result, throwable) -> {
            pendingSelections.remove(uuid,epoch);
            if (!plugin.isEnabled()) {
                return;
            }
            plugin.getServer().getScheduler().runTask(plugin, () -> {
                if (!plugin.isEnabled() || !player.isOnline() || !characterManager.sessions().isCurrent(uuid,epoch)) {
                    return;
                }
                if (throwable != null || result == null) {
                    plugin.getLogger().log(Level.SEVERE, "Async class selection failed for " + uuid, throwable);
                    player.sendMessage(MessageUtils.error(SelectionResult.DATABASE_ERROR.getMessage()));
                    return;
                }
                if (result.isSuccess()) {
                    recalculateAndSavePersistedResources(uuid);
                    plugin.getIdentity().loaded(player);
                    player.sendMessage(MessageUtils.success(
                            "Bạn đã gia nhập Class " + chosenClass.getDisplayName()
                                    + " (" + chosenClass.getArchetype() + ")."));
                    if (plugin.getCombat()!=null && plugin.getCombat().dawnwatchEnabled()
                            && player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_PROFILE)) {
                        var next=com.ashenrealms.rpg.listeners.JourneyNotice.afterClass(player.getWorld().getName());
                        if (next!=null) player.sendMessage(next);
                    }
                    if (player.hasPermission(com.ashenrealms.rpg.commands.AshenCommand.PERM_BLACKSMITH) && plugin.getBlacksmithGui() != null)
                        player.sendMessage(MessageUtils.info("Vũ khí Tầng 1 và nguyên liệu còn thiếu: /ashen blacksmith cost"));
                    player.sendMessage(MessageUtils.info("Gõ /ashen profile để kiểm tra thông tin nhân vật."));
                } else {
                    player.sendMessage(MessageUtils.error(result.getMessage()));
                }
            });
        });
    }

    public void onGuiClosed(UUID uuid) {
        if (uuid != null) {
            choices.remove(uuid);
            openGuis.remove(uuid);
        }
    }

    public boolean isSelectionPending(UUID uuid) {
        return uuid != null && pendingSelections.containsKey(uuid);
    }

    public void clearPending(UUID uuid) {
        if (uuid != null) {
            choices.remove(uuid);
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
            resourceManager.markPersistedAndSaveAsync(uuid, stats, latest.map(CharacterData::generation).orElse(0L));
        }
    }
}
