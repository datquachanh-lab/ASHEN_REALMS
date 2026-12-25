package com.ashenrealms.rpg.commands;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.BasicStats;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.CharacterManager;
import com.ashenrealms.rpg.character.SelectionResult;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import com.ashenrealms.rpg.gui.GuiManager;
import com.ashenrealms.rpg.gui.TowerDirectory;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.resources.ResourceManager;
import com.ashenrealms.rpg.resources.ResourceOperationResult;
import com.ashenrealms.rpg.resources.ResourceSnapshot;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.stats.CharacterStats;
import com.ashenrealms.rpg.stats.StatManager;
import com.ashenrealms.rpg.utils.MessageUtils;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.Bukkit;
import org.bukkit.OfflinePlayer;
import org.bukkit.command.Command;
import org.bukkit.command.CommandExecutor;
import org.bukkit.command.CommandSender;
import org.bukkit.command.TabCompleter;
import org.bukkit.entity.Player;
import org.jetbrains.annotations.NotNull;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.logging.Level;

/**
 * Handles {@code /ashen} subcommands: {@code profile}, {@code race}, {@code class}, and {@code admin}.
 */
public final class AshenCommand implements CommandExecutor, TabCompleter {
    static com.ashenrealms.rpg.items.EquipmentSlot wearableSlot(String value) {
        for (var slot : com.ashenrealms.rpg.items.EquipmentSlot.values())
            if (slot.isWearable() && slot.name().equalsIgnoreCase(value)) return slot;
        return null;
    }


    public static final String PERM_PROFILE = "ashenrpg.profile";
    public static final String PERM_RACE = "ashenrpg.race";
    public static final String PERM_CLASS = "ashenrpg.class";
    public static final String PERM_BLACKSMITH = "ashenrpg.blacksmith";
    public static final String PERM_ADMIN = "ashenrpg.admin";

    public static final int MAX_ADMIN_LEVEL = 1000;
    private static final long RESET_CONFIRM_WINDOW_MS = 30_000L;

    private static final List<String> ADMIN_SUBCOMMANDS = List.of(
            "help", "info", "tutorial", "setrace", "setclass", "setlevel", "openrace", "openclass", "resource", "reset"
    );

    @FunctionalInterface
    public interface TargetResolver {
        TargetPlayer resolve(String name);
    }

    public record TargetPlayer(UUID uuid, String name) {
    }

    private record PendingReset(UUID targetUuid, String targetName, long generation, long expiresAtMillis, CharacterManager.ResetReview review) {
    }

    private final AshenRPG plugin;
    private final CharacterManager characterManager;
    private final GuiManager guiManager;
    private final StatManager statManager;
    private final ResourceManager resourceManager;
    private final TargetResolver targetResolver;
    private volatile BlacksmithGui blacksmithGui;
    private final Map<String, PendingReset> pendingResets = new ConcurrentHashMap<>();

    public AshenCommand(AshenRPG plugin, CharacterManager characterManager, GuiManager guiManager) {
        this(plugin, characterManager, guiManager, null, null, AshenCommand::resolveOnlineOrCachedTarget);
    }

    public AshenCommand(
            AshenRPG plugin,
            CharacterManager characterManager,
            GuiManager guiManager,
            StatManager statManager,
            ResourceManager resourceManager
    ) {
        this(plugin, characterManager, guiManager, statManager, resourceManager, AshenCommand::resolveOnlineOrCachedTarget);
    }

    public AshenCommand(
            AshenRPG plugin,
            CharacterManager characterManager,
            GuiManager guiManager,
            TargetResolver targetResolver
    ) {
        this(plugin, characterManager, guiManager, null, null, targetResolver);
    }

    public AshenCommand(
            AshenRPG plugin,
            CharacterManager characterManager,
            GuiManager guiManager,
            StatManager statManager,
            ResourceManager resourceManager,
            TargetResolver targetResolver
    ) {
        this.plugin = plugin;
        this.characterManager = characterManager;
        this.guiManager = guiManager;
        this.statManager = statManager;
        this.resourceManager = resourceManager;
        this.targetResolver = targetResolver != null ? targetResolver : AshenCommand::resolveOnlineOrCachedTarget;
    }

    public void attachBlacksmithGui(BlacksmithGui blacksmithGui) {
        this.blacksmithGui = blacksmithGui;
    }

    @Override
    public boolean onCommand(
            @NotNull CommandSender sender,
            @NotNull Command command,
            @NotNull String label,
            @NotNull String[] args
    ) {
        if (args.length == 0) {
            if (sender instanceof Player player && characterManager != null) {
                UUID id = player.getUniqueId();
                SelectionResult state = SelectionResult.CHARACTER_NOT_LOADED;
                boolean genderMissing = false;
                if (!characterManager.isLoading(id)) {
                    var data = characterManager.getCached(id).orElse(null);
                    state = characterManager.canSelectClass(data);
                    genderMissing = data != null && data.gender() == null;
                }
                var access = new AdventureMenu.Access(player.hasPermission(PERM_RACE), player.hasPermission(PERM_CLASS),
                        player.hasPermission(PERM_PROFILE), player.hasPermission(PERM_BLACKSMITH),
                        plugin != null && plugin.getCombat() != null && plugin.getCombat().dawnwatchEnabled());
                player.sendMessage(AdventureMenu.render(access, state, genderMissing,
                        com.ashenrealms.rpg.world.TowerPortal.HUB.equals(player.getWorld().getName())));
            } else sendUsage(sender);
            return true;
        }

        String sub = args[0].toLowerCase(Locale.ROOT);
        return switch (sub) {
            case "help" -> {
                sendUsage(sender);
                yield true;
            }
            case "equip", "unequip" -> {
                boolean remove = sub.equals("unequip");
                if (!(sender instanceof Player p) || !sender.hasPermission(PERM_PROFILE)) {
                    sender.sendMessage(MessageUtils.warn("Cần quyền truy cập hồ sơ nhân vật."));
                } else if (!remove && args.length==2 && wearableSlot(args[1])!=null) {
                    plugin.getWeapons().command(p,false,wearableSlot(args[1]));
                } else if (remove ? args.length != 2 || !args[1].equalsIgnoreCase("weapon") : args.length != 1) {
                    sender.sendMessage(MessageUtils.info("/ashen equip [helmet|chestplate|leggings|boots|ring|amulet] | /ashen unequip weapon"));
                } else {
                    plugin.getWeapons().command(p, remove);
                }
                yield true;
            }
            case "reputation" -> {
                if(!(sender instanceof Player p) || !p.hasPermission(PERM_PROFILE) || plugin==null
                        || plugin.getCombat()==null || !plugin.getCombat().dawnwatchEnabled())
                    sender.sendMessage(MessageUtils.warn("Chưa mở danh vọng phe phái."));
                else if(args.length!=1)sender.sendMessage(MessageUtils.warn("Dùng /ashen reputation để xem danh vọng của bạn."));
                else plugin.getCombat().reputation(p);
                yield true;
            }
            case "guild" -> {
                if(!(sender instanceof Player p) || !p.hasPermission(PERM_PROFILE) || plugin==null
                        || plugin.getCombat()==null || !plugin.getCombat().dawnwatchEnabled())
                    sender.sendMessage(MessageUtils.warn("Chưa mở bang hội Thất Giới."));
                else plugin.getCombat().guild(p,args);
                yield true;
            }
            case "party" -> {
                if(!(sender instanceof Player p) || !p.hasPermission(PERM_PROFILE) || plugin==null
                        || plugin.getCombat()==null || !plugin.getCombat().dawnwatchEnabled())
                    sender.sendMessage(MessageUtils.warn("Chưa mở tổ đội Thất Giới."));
                else plugin.getCombat().party(p,args);
                yield true;
            }
            case "quest" -> {
                if(!(sender instanceof Player p) || !p.hasPermission(PERM_PROFILE)
                        || plugin==null || plugin.getCombat()==null || !plugin.getCombat().dawnwatchEnabled())
                    sender.sendMessage(MessageUtils.warn("Chưa mở sổ nhiệm vụ."));
                else if(args.length==1)plugin.getCombat().quest(p);
                else if(args.length==2 && args[1].equalsIgnoreCase("guide"))plugin.getCombat().questGuide(p);
                else if(args[1].equalsIgnoreCase("relics") && (args.length==2 || args.length==3 && args[2].matches("[1-7]")))
                    plugin.getCombat().relics(p,args.length==2?0:Integer.parseInt(args[2]));
                else if(args[1].equalsIgnoreCase("rewards") && (args.length==2 || args.length==3 && args[2].matches("[1-7]")))
                    plugin.getCombat().questRewards(p,args.length==2?0:Integer.parseInt(args[2]));
                else if(args[1].equalsIgnoreCase("boss") && args.length==2)plugin.getCombat().guardianReceipts(p,null);
                else if(args[1].equalsIgnoreCase("boss") && args.length==3
                        && args[2].matches("(?i)[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"))
                    plugin.getCombat().guardianReceipts(p,UUID.fromString(args[2]));
                else sender.sendMessage(MessageUtils.warn("Dùng /ashen quest, /ashen quest guide, /ashen quest relics [1-7], /ashen quest rewards [1-7] hoặc /ashen quest boss [mã trận]."));
                yield true;
            }
            case "hunt" -> {
                if(!(sender instanceof Player p) || !p.hasPermission(PERM_PROFILE)
                        || plugin==null || plugin.getCombat()==null || !plugin.getCombat().dawnwatchEnabled())
                    sender.sendMessage(MessageUtils.warn("Chưa mở bảng bãi săn."));
                else if(args.length==1)plugin.getCombat().hunt(p,null,-1);
                else if(args.length==2 && args[1].equalsIgnoreCase("keys"))plugin.getCombat().huntKeys(p,-1);
                else if((args.length==2 || args.length==3) && args[1].equalsIgnoreCase("open")){
                    if(args.length==3 && !currentHuntFloor(p,args[2]))p.sendMessage("§eĐã đổi tầng. Mở lại /ashen hunt keys.");
                    else plugin.getCombat().huntKeys(p,5);
                }
                else if((args.length==3 || args.length==4) && args[1].equalsIgnoreCase("bind") && args[2].matches("(?i)boss|[1-4]")){
                    if(args.length==4 && !currentHuntFloor(p,args[3]))p.sendMessage("§eĐã đổi tầng. Mở lại /ashen hunt keys.");
                    else plugin.getCombat().huntKeys(p,args[2].equalsIgnoreCase("boss")?0:Integer.parseInt(args[2]));
                }
                else if(args.length==2 && args[1].equalsIgnoreCase("guide"))plugin.getCombat().hunt(p,null,22);
                else if(args.length==2 && args[1].equalsIgnoreCase("party"))plugin.getCombat().huntParty(p);
                else if(args.length==2 && args[1].equalsIgnoreCase("history"))plugin.getCombat().huntHistory(p);
                else if(args.length==2 && args[1].equalsIgnoreCase("wallet"))plugin.getCombat().huntWallet(p);
                else if(args.length==2 && args[1].equalsIgnoreCase("join"))plugin.getCombat().joinGuardian(p);
                else if(args.length==2 && args[1].equalsIgnoreCase("endless"))plugin.getCombat().guideEndless(p);
                else if(args.length==2 && args[1].toLowerCase(Locale.ROOT).matches("mat_floor_(0[1-9]|1[0-4])|stone_t[1-6]"))
                    plugin.getCombat().huntMaterial(p,args[1].toLowerCase(Locale.ROOT));
                else sender.sendMessage(MessageUtils.warn("/ashen hunt [mã nguyên liệu hoặc đá T1–T6] · keys xem mảnh · open mở hòm · guide tìm bãi · party kiểm đội · history xem thưởng · wallet xem ví · endless tìm ô Vô Tận · join đăng ký tại sân."));
                yield true;
            }
            case "map" -> {
                if(!(sender instanceof Player p) || !p.hasPermission(PERM_PROFILE)
                        || plugin==null || plugin.getCombat()==null || !plugin.getCombat().dawnwatchEnabled())
                    sender.sendMessage(MessageUtils.warn("Chưa mở bản đồ khu vực."));
                else if(args.length<=2)plugin.getCombat().localMap(p,args.length==1?"":args[1].toLowerCase(Locale.ROOT));
                else sender.sendMessage(MessageUtils.warn("Gõ /ashen map rồi chọn một mốc."));
                yield true;
            }
            case "tower" -> {
                if(!(sender instanceof Player p) || !p.hasPermission(PERM_PROFILE)
                        || plugin==null || plugin.getCombat()==null || !plugin.getCombat().dawnwatchEnabled())
                    sender.sendMessage(MessageUtils.warn("Chưa mở bảng Cổng Tháp Thất Giới."));
                else if(args.length==1)plugin.getCombat().towerDirectory(p);
                else if(args.length==2 && TowerDirectory.DESTINATIONS.contains(args[1].toLowerCase(Locale.ROOT)))
                    plugin.getCombat().towerDirectory(p,args[1].toLowerCase(Locale.ROOT));
                else sender.sendMessage(MessageUtils.warn("/ashen tower [1–7 | eternal | next]"));
                yield true;
            }
            case "dawnwatch" -> {
                if (args.length != 1 || !(sender instanceof Player p) || !p.hasPermission(PERM_PROFILE)
                        || plugin == null || plugin.getCombat() == null || !plugin.getCombat().dawnwatchEnabled()) {
                    sender.sendMessage(MessageUtils.warn("Không thể dùng cổng Dawnwatch."));
                } else plugin.getCombat().enterDawnwatch(p);
                yield true;
            }
            case "valthera" -> {
                if (args.length != 1 || !(sender instanceof Player p) || !p.hasPermission(PERM_PROFILE)
                        || plugin == null || plugin.getCombat() == null || !plugin.getCombat().trainingGateEnabled()) {
                    sender.sendMessage(MessageUtils.warn("Không thể dùng cổng hướng dẫn Valthera."));
                } else plugin.getCombat().enterTraining(p);
                yield true;
            }
            case "profile" -> handleProfile(sender, args.length == 2 && args[1].equalsIgnoreCase("gear")
                    ? "gear" : args.length == 2 && args[1].equalsIgnoreCase("gui") ? "profile" : "");
            case "effects" -> {
                if(!(sender instanceof Player p) || !p.hasPermission(PERM_PROFILE)
                        || plugin==null || plugin.getCombat()==null)
                    sender.sendMessage(MessageUtils.warn("Chưa thể tùy chỉnh hiệu ứng."));
                else plugin.getCombat().effects(p,args);
                yield true;
            }
            case "skills" -> handleProfile(sender, "skills");
            case "race" -> handleRace(sender);
            case "gender" -> {
                if (sender instanceof Player player && player.hasPermission(PERM_RACE)) {
                    guiManager.openGenderSelection(player);
                } else sender.sendMessage(MessageUtils.warn("Chỉ người chơi có quyền chọn tộc mới dùng được lệnh này."));
                yield true;
            }
            case "class" -> handleClass(sender);
            case "blacksmith" -> handleBlacksmith(sender, args);
            case "admin" -> handleAdmin(sender, Arrays.copyOfRange(args, 1, args.length));
            default -> {
                sendUsage(sender);
                yield true;
            }
        };
    }

    private boolean handleBlacksmith(CommandSender sender, String[] args) {
        if (!(sender instanceof Player player)) {
            sender.sendMessage(MessageUtils.error("Lệnh /ashen blacksmith chỉ dành cho người chơi trong game."));
            return true;
        }
        if (!sender.hasPermission(PERM_BLACKSMITH)) {
            sender.sendMessage(MessageUtils.error("Bạn không có quyền sử dụng lệnh này."));
            return true;
        }
        BlacksmithGui gui = this.blacksmithGui != null ? this.blacksmithGui : (plugin != null ? plugin.getBlacksmithGui() : null);
        if (gui == null) {
            player.sendMessage(MessageUtils.error("Hệ thống Thợ Rèn chưa sẵn sàng."));
            return true;
        }
        if (args.length == 1) gui.open(player);
        else if (args.length == 2 && args[1].equalsIgnoreCase("cost")) gui.showStarterCost(player);
        else if (args.length == 3 && args[1].equalsIgnoreCase("cost"))
            gui.showCost(player, args[2].toLowerCase(Locale.ROOT));
        else player.sendMessage(MessageUtils.info("/ashen blacksmith cost [mã trang bị] • Bỏ mã để xem vũ khí theo lớp."));
        return true;
    }

    private void showTrainingHint(Player player) {
        if (plugin == null || plugin.getCombat() == null) return;
        String hint = plugin.getCombat().trainingHint(player);
        if (hint != null) player.sendMessage(MessageUtils.info(hint));
    }

    private boolean handleProfile(CommandSender sender, String page) {
        if (!(sender instanceof Player player)) {
            sender.sendMessage(MessageUtils.error("Lệnh /ashen profile chỉ dành cho người chơi trong game."));
            return true;
        }
        if (!sender.hasPermission(PERM_PROFILE)) {
            sender.sendMessage(MessageUtils.error("Bạn không có quyền sử dụng lệnh này."));
            return true;
        }
        if (characterManager == null) {
            sender.sendMessage(MessageUtils.error("Hệ thống nhân vật chưa sẵn sàng."));
            return true;
        }
        if (characterManager.isLoading(player.getUniqueId())) {
            player.sendMessage(MessageUtils.warn(SelectionResult.CHARACTER_NOT_LOADED.getMessage()));
            return true;
        }

        Optional<CharacterData> cached = characterManager.getCached(player.getUniqueId());
        if (cached.isEmpty()) {
            player.sendMessage(MessageUtils.warn("Bạn chưa có hồ sơ nhân vật. Hãy gõ /ashen race để chọn Chủng tộc."));
            return true;
        }

        CharacterData data = cached.get();
        if ("gear".equals(page) && guiManager != null) {
            guiManager.openGear(player,data);
            return true;
        }
        if (!page.isEmpty()) {
            if (guiManager != null) guiManager.openJournal(player, data, page.equals("skills"));
            return true;
        }
        if (plugin != null && plugin.getCombat() != null) plugin.getCombat().readingProfile(player);
        sendFormattedProfile(player, data);
        if (plugin != null && plugin.getWeapons() != null) {
            plugin.getWeapons().profileWeapon(player,data)
                    .map(com.ashenrealms.rpg.gui.WeaponTooltip::profileLine).ifPresent(player::sendMessage);
            var set = plugin.getWeapons().profileSet(player, data);
            if (!set.isEmpty()) player.sendMessage(com.ashenrealms.rpg.gui.ProfileSet.summary(set));
        }
        showTrainingHint(player);
        player.sendMessage(MessageUtils.info("Giới tính: " +
                (data.gender()==null ? "Chưa chọn" : data.gender().label) + " • /ashen gender"));
        player.sendMessage(journalLinks(player.hasPermission(PERM_BLACKSMITH))
                .append(Component.space()).append(link("Trang bị", "/ashen profile gear")));
        return true;
    }

    // Each click goes through the normal command checks in the player's current session.
    static Component journalLinks(boolean mayReadPrices) {
        Component links = Component.empty()
                .append(link("Chỉ số", "/ashen profile gui"))
                .append(Component.space())
                .append(link("Kỹ năng", "/ashen skills"));
        // Opening the forge can reconcile pending items. Only request a read-only quote here.
        return mayReadPrices ? links.append(Component.space())
                .append(link("Giá rèn", "/ashen blacksmith cost")) : links;
    }

    private static Component link(String label, String command) {
        return Component.text("[" + label + "]", NamedTextColor.GOLD)
                .hoverEvent(Component.text(command, NamedTextColor.YELLOW))
                .clickEvent(ClickEvent.runCommand(command));
    }

    private boolean handleRace(CommandSender sender) {
        if (!(sender instanceof Player player)) {
            sender.sendMessage(MessageUtils.error("Lệnh /ashen race chỉ dành cho người chơi trong game."));
            return true;
        }
        if (!sender.hasPermission(PERM_RACE)) {
            sender.sendMessage(MessageUtils.error("Bạn không có quyền sử dụng lệnh này."));
            return true;
        }
        if (guiManager == null || characterManager == null) {
            sender.sendMessage(MessageUtils.error("Hệ thống GUI chưa sẵn sàng."));
            return true;
        }
        if (characterManager.isLoading(player.getUniqueId())) {
            player.sendMessage(MessageUtils.warn(SelectionResult.CHARACTER_NOT_LOADED.getMessage()));
            return true;
        }
        guiManager.openRaceSelection(player);
        return true;
    }

    private boolean handleClass(CommandSender sender) {
        if (!(sender instanceof Player player)) {
            sender.sendMessage(MessageUtils.error("Lệnh /ashen class chỉ dành cho người chơi trong game."));
            return true;
        }
        if (!sender.hasPermission(PERM_CLASS)) {
            sender.sendMessage(MessageUtils.error("Bạn không có quyền sử dụng lệnh này."));
            return true;
        }
        if (guiManager == null || characterManager == null) {
            sender.sendMessage(MessageUtils.error("Hệ thống GUI chưa sẵn sàng."));
            return true;
        }
        if (characterManager.isLoading(player.getUniqueId())) {
            player.sendMessage(MessageUtils.warn(SelectionResult.CHARACTER_NOT_LOADED.getMessage()));
            return true;
        }
        if (!guiManager.openClassSelection(player)) showTrainingHint(player);
        return true;
    }

    private boolean handleAdmin(CommandSender sender, String[] args) {
        if (!sender.hasPermission(PERM_ADMIN)) {
            sender.sendMessage(MessageUtils.error("Bạn không có quyền quản trị (ashenrpg.admin) để dùng lệnh này."));
            return true;
        }
        if (args.length == 0 || args[0].equalsIgnoreCase("help")) {
            sendAdminHelp(sender);
            return true;
        }
        if (characterManager == null) {
            sender.sendMessage(MessageUtils.error("Hệ thống nhân vật chưa sẵn sàng."));
            return true;
        }

        String action = args[0].toLowerCase(Locale.ROOT);
        switch (action) {
            case "info" -> handleAdminInfo(sender, args);
            case "tutorial" -> handleAdminTutorial(sender, args);
            case "setrace" -> handleAdminSetRace(sender, args);
            case "setclass" -> handleAdminSetClass(sender, args);
            case "setlevel" -> handleAdminSetLevel(sender, args);
            case "openrace" -> handleAdminOpenGui(sender, args, true);
            case "openclass" -> handleAdminOpenGui(sender, args, false);
            case "resource" -> handleAdminResource(sender, args);
            case "reset" -> handleAdminReset(sender, args);
            default -> sendAdminHelp(sender);
        }
        return true;
    }

    private void handleAdminInfo(CommandSender sender, String[] args) {
        if (args.length < 2) {
            sender.sendMessage(MessageUtils.warn("Cú pháp: /ashen admin info <player>"));
            return;
        }
        TargetPlayer target = targetResolver.resolve(args[1]);
        if (target == null) {
            sender.sendMessage(MessageUtils.error("Không tìm thấy người chơi: " + args[1]));
            return;
        }

        characterManager.findCharacter(target.uuid()).whenComplete((opt, err) -> {
            if (err != null) {
                runSync(() -> {
                    logAsyncError("admin info", err);
                    sender.sendMessage(MessageUtils.error("Lỗi SQLite khi tra cứu dữ liệu nhân vật."));
                });
                return;
            }
            if (opt == null || opt.isEmpty()) {
                runSync(() -> sender.sendMessage(
                        MessageUtils.warn("Người chơi " + target.name() + " chưa tạo nhân vật trong SQLite.")));
                return;
            }

            CharacterData data = opt.get();
            if (statManager != null) {
                try {
                    CharacterStats stats = statManager.getStats(data.getUuid())
                            .orElseGet(() -> statManager.calculateSnapshotOnly(data));
                    if (resourceManager != null) {
                        resourceManager.findPersistedSnapshot(data.getUuid(), stats)
                                .whenComplete((snapOpt, snapErr) -> runSync(() -> {
                                    if (snapErr != null) {
                                        logAsyncError("admin info resources", snapErr);
                                    }
                                    ResourceSnapshot snap = (snapOpt != null && snapOpt.isPresent())
                                            ? snapOpt.get() : null;
                                    MessageUtils.buildProfileComponents(data, stats, snap)
                                            .forEach(sender::sendMessage);
                                }));
                    } else {
                        runSync(() -> MessageUtils.buildProfileComponents(data, stats, null)
                                .forEach(sender::sendMessage));
                    }
                } catch (RuntimeException ex) {
                    runSync(() -> {
                        logAsyncError("admin info stats", ex);
                        sender.sendMessage(MessageUtils.error("Không thể tính chỉ số nhân vật lúc này."));
                    });
                }
                return;
            }
            runSync(() -> sendFormattedProfile(sender, data));
        });
    }

    private void handleAdminTutorial(CommandSender sender, String[] args) {
        if (args.length < 3) {
            sender.sendMessage(MessageUtils.warn("Cú pháp: /ashen admin tutorial <player> <true|false>"));
            return;
        }
        TargetPlayer target = targetResolver.resolve(args[1]);
        if (target == null) {
            sender.sendMessage(MessageUtils.error("Không tìm thấy người chơi: " + args[1]));
            return;
        }
        Boolean completed = parseBooleanStrict(args[2]);
        if (completed == null) {
            sender.sendMessage(MessageUtils.error("Giá trị phải là true hoặc false."));
            return;
        }

        characterManager.setTutorialCompleted(target.uuid(), completed).whenComplete((updated, err) ->
                runSync(() -> {
                    if (err != null) {
                        logAsyncError("admin tutorial", err);
                        sender.sendMessage(MessageUtils.error("Lỗi SQLite khi cập nhật trạng thái hướng dẫn."));
                        return;
                    }
                    if (Boolean.TRUE.equals(updated)) {
                        sender.sendMessage(MessageUtils.success(
                                "Đã đặt trạng thái hoàn thành hướng dẫn Tầng 1 của " + target.name() + " = " + completed));
                    } else {
                        sender.sendMessage(MessageUtils.warn(
                                "Người chơi " + target.name() + " chưa có nhân vật (cần chọn Chủng tộc trước)."));
                    }
                })
        );
    }

    private void handleAdminSetRace(CommandSender sender, String[] args) {
        if (args.length < 3) {
            sender.sendMessage(MessageUtils.warn("Cú pháp: /ashen admin setrace <player> <race>"));
            return;
        }
        TargetPlayer target = targetResolver.resolve(args[1]);
        if (target == null) {
            sender.sendMessage(MessageUtils.error("Không tìm thấy người chơi: " + args[1]));
            return;
        }
        Optional<Race> raceOpt = Race.fromId(args[2]);
        if (raceOpt.isEmpty()) {
            sender.sendMessage(MessageUtils.error("Race không hợp lệ: " + args[2]));
            return;
        }

        Race race = raceOpt.get();
        characterManager.adminSetRace(target.uuid(), target.name(), race).whenComplete((ok, err) ->
                runSync(() -> {
                    if (err != null) {
                        logAsyncError("admin setrace", err);
                        sender.sendMessage(MessageUtils.error("Lỗi SQLite khi cập nhật Race."));
                        return;
                    }
                    if (Boolean.TRUE.equals(ok)) {
                        syncAndPersistAfterRace(target.uuid());
                        if (plugin != null && plugin.getIdentity()!=null) {
                            Player online = plugin.getServer().getPlayer(target.uuid());
                            if (online != null) plugin.getIdentity().loaded(online);
                        }
                        sender.sendMessage(MessageUtils.success(
                                "Đã cập nhật Race của " + target.name() + " thành " + race.getDisplayName()));
                    } else {
                        sender.sendMessage(MessageUtils.error("Không thể cập nhật Race cho " + target.name()));
                    }
                })
        );
    }

    private void handleAdminSetClass(CommandSender sender, String[] args) {
        if (args.length < 3) {
            sender.sendMessage(MessageUtils.warn("Cú pháp: /ashen admin setclass <player> <class>"));
            return;
        }
        TargetPlayer target = targetResolver.resolve(args[1]);
        if (target == null) {
            sender.sendMessage(MessageUtils.error("Không tìm thấy người chơi: " + args[1]));
            return;
        }
        Optional<PlayerClass> classOpt = PlayerClass.fromId(args[2]);
        if (classOpt.isEmpty()) {
            sender.sendMessage(MessageUtils.error("Class không hợp lệ: " + args[2]));
            return;
        }

        PlayerClass playerClass = classOpt.get();
        characterManager.adminSetClass(target.uuid(), playerClass).whenComplete((ok, err) ->
                runSync(() -> {
                    if (err != null) {
                        logAsyncError("admin setclass", err);
                        sender.sendMessage(MessageUtils.error("Lỗi SQLite khi cập nhật Class."));
                        return;
                    }
                    if (Boolean.TRUE.equals(ok)) {
                        syncStatsIfLoaded(target.uuid());
                        if (plugin!=null && plugin.getIdentity()!=null) {
                            Player online=plugin.getServer().getPlayer(target.uuid());
                            if (online!=null) plugin.getIdentity().loaded(online);
                        }
                        sender.sendMessage(MessageUtils.success(
                                "Đã cập nhật Class của " + target.name() + " thành " + playerClass.getDisplayName()));
                    } else {
                        sender.sendMessage(MessageUtils.warn(
                                "Không thể đặt Class vì " + target.name() + " chưa tạo nhân vật hoặc chưa có Chủng tộc."));
                    }
                })
        );
    }

    private void handleAdminSetLevel(CommandSender sender, String[] args) {
        if (args.length < 3) {
            sender.sendMessage(MessageUtils.warn("Cú pháp: /ashen admin setlevel <player> <level>"));
            return;
        }
        TargetPlayer target = targetResolver.resolve(args[1]);
        if (target == null) {
            sender.sendMessage(MessageUtils.error("Không tìm thấy người chơi: " + args[1]));
            return;
        }
        int level;
        try {
            level = Integer.parseInt(args[2]);
        } catch (NumberFormatException ex) {
            sender.sendMessage(MessageUtils.error("Level phải là số nguyên dương."));
            return;
        }
        if (level < 1 || level > MAX_ADMIN_LEVEL) {
            sender.sendMessage(MessageUtils.error("Level phải nằm trong khoảng 1 đến " + MAX_ADMIN_LEVEL + "."));
            return;
        }

        characterManager.adminSetLevel(target.uuid(), level).whenComplete((ok, err) ->
                runSync(() -> {
                    if (err != null) {
                        logAsyncError("admin setlevel", err);
                        sender.sendMessage(MessageUtils.error("Lỗi SQLite khi cập nhật Level."));
                        return;
                    }
                    if (Boolean.TRUE.equals(ok)) {
                        syncStatsIfLoaded(target.uuid());
                        sender.sendMessage(MessageUtils.success(
                                "Đã cập nhật Level của " + target.name() + " thành " + level));
                    } else {
                        sender.sendMessage(MessageUtils.warn(
                                "Người chơi " + target.name() + " chưa có nhân vật trong SQLite."));
                    }
                })
        );
    }

    private void handleAdminOpenGui(CommandSender sender, String[] args, boolean raceGui) {
        if (args.length < 2) {
            sender.sendMessage(MessageUtils.warn(
                    raceGui ? "Cú pháp: /ashen admin openrace <player>" : "Cú pháp: /ashen admin openclass <player>"));
            return;
        }
        if (guiManager == null) {
            sender.sendMessage(MessageUtils.error("Hệ thống GUI chưa sẵn sàng."));
            return;
        }
        Player target = Bukkit.getPlayerExact(args[1]);
        if (target == null) {
            sender.sendMessage(MessageUtils.error("Người chơi " + args[1] + " hiện không online."));
            return;
        }

        if (raceGui) {
            if (guiManager.openRaceSelection(target)) {
                sender.sendMessage(MessageUtils.success("Đã mở GUI chọn Chủng tộc cho " + target.getName()));
            } else {
                sender.sendMessage(MessageUtils.warn(
                        "Không thể mở GUI chọn Chủng tộc cho " + target.getName() + " (đã chọn Race hoặc đang tải)."));
            }
        } else {
            if (guiManager.openClassSelection(target)) {
                sender.sendMessage(MessageUtils.success("Đã mở GUI chọn Class cho " + target.getName()));
            } else {
                sender.sendMessage(MessageUtils.warn(
                        "Không thể mở GUI chọn Class cho " + target.getName() + " (chưa đủ điều kiện progression)."));
            }
        }
    }

    private void handleAdminReset(CommandSender sender, String[] args) {
        if (args.length < 2) {
            sender.sendMessage(MessageUtils.warn("Cú pháp: /ashen admin reset <player> [confirm]"));
            return;
        }
        TargetPlayer target = targetResolver.resolve(args[1]);
        if (target == null) {
            sender.sendMessage(MessageUtils.error("Không tìm thấy người chơi: " + args[1]));
            return;
        }

        String senderId = senderKey(sender);
        long now = System.currentTimeMillis();
        boolean confirmed = args.length >= 3 && "confirm".equalsIgnoreCase(args[2]);

        if (!confirmed) {
            long life=characterManager.generation(target.uuid());
            var request=new PendingReset(target.uuid(),target.name(),life,now+RESET_CONFIRM_WINDOW_MS,null);
            pendingResets.put(senderId,request);
            if (life!=0) {
                characterManager.reviewReset(target.uuid()).whenComplete((review,error)->runSync(()->{
                    if (pendingResets.get(senderId)!=request) return;
                    if (error!=null || review==null || review.generation()!=life || review.blocked()) {
                        pendingResets.remove(senderId,request);
                        if(review!=null && review.guildMember()){
                            sender.sendMessage(MessageUtils.warn("Chặn reset. Nhân vật cần rời bang hội trước."));
                            return;
                        }
                        sender.sendMessage(MessageUtils.warn("Chặn reset. Cần nhân vật offline, không còn đồ RPG hoặc giao dịch chưa đối soát."
                                +(review==null?"":" Số món "+review.instances()+", giao dịch "+review.unresolved()+".")));
                        return;
                    }
                    pendingResets.put(senderId,new PendingReset(target.uuid(),target.name(),life,
                            System.currentTimeMillis()+RESET_CONFIRM_WINDOW_MS,review));
                    sender.sendMessage(MessageUtils.warn("Reset "+target.name()+" đời "+life+" sẽ mất "+review.gold()
                            +" vàng. Nguyên liệu (ID hex và số lượng) "+java.util.Objects.toString(review.balances(),"—")
                            +", pity "+java.util.Objects.toString(review.pity(),"—")+". Không có món RPG hay giao dịch chờ."
                            +" Gõ /ashen admin reset "+target.name()+" confirm trong vòng 30 giây."));
                }));
                return;
            }
            sender.sendMessage(MessageUtils.warn(
                    "Xác nhận xóa toàn bộ dữ liệu nhân vật của " + target.name()
                            + "? Gõ /ashen admin reset " + target.name() + " confirm trong vòng 30 giây."));
            return;
        }

        PendingReset pending = pendingResets.get(senderId);
        if (pending == null || (pending.generation()!=0 && pending.review()==null) || pending.expiresAtMillis() < now || !pending.targetUuid().equals(target.uuid())) {
            pendingResets.remove(senderId);
            sender.sendMessage(MessageUtils.warn(
                    "Yêu cầu reset chưa được khởi tạo hoặc đã hết hạn. Hãy chạy /ashen admin reset " + target.name() + " trước."));
            return;
        }
        pendingResets.remove(senderId);

        if (characterManager.isOnlineSession(target.uuid()) && pending.generation()!=0
                || resourceManager!=null && resourceManager.hasPendingRetry(target.uuid())) {
            sender.sendMessage(MessageUtils.warn("Tạm chặn reset khi còn phiên hoặc dữ liệu đang chờ lưu."));
            return;
        }
        characterManager.resetConfirmed(target.uuid(),pending.generation(),pending.review()).whenComplete((deleted, err) ->
                runSync(() -> {
                    if (err != null) {
                        logAsyncError("admin reset", err);
                        sender.sendMessage(MessageUtils.error("Reset bị chặn. Kiểm tra quyền sở hữu, đời nhân vật và trạng thái SQLite."));
                        return;
                    }
                    if (Boolean.TRUE.equals(deleted)) {
                        if (characterManager.isOnlineSession(target.uuid())
                                || characterManager.generation(target.uuid())!=-pending.generation()) return;
                        if (statManager != null) {
                            statManager.invalidate(target.uuid());
                        }
                        if (resourceManager != null) {
                            resourceManager.retireAfterReset(target.uuid(),pending.generation());
                        }

                        sender.sendMessage(MessageUtils.success("Đã xóa dữ liệu nhân vật của " + target.name()));
                    } else {
                        sender.sendMessage(MessageUtils.warn("Dữ liệu đã thay đổi hoặc hồ sơ không tồn tại. Kiểm tra lại " + target.name()));
                    }
                })
        );
    }

    @Override
    public @NotNull List<String> onTabComplete(
            @NotNull CommandSender sender,
            @NotNull Command command,
            @NotNull String alias,
            @NotNull String[] args
    ) {
        if (args.length == 1) {
            List<String> options = new ArrayList<>(List.of("profile", "race", "class", "blacksmith", "equip", "unequip"));
            if (plugin != null && plugin.getCombat() != null && plugin.getCombat().trainingGateEnabled()
                    && sender.hasPermission(PERM_PROFILE)) options.add("valthera");
            if (sender.hasPermission(PERM_PROFILE)) options.add("skills");
            if (sender.hasPermission(PERM_PROFILE) && plugin!=null && plugin.getCombat()!=null) options.add("effects");
            if (plugin != null && plugin.getCombat() != null && plugin.getCombat().dawnwatchEnabled()
                    && sender.hasPermission(PERM_PROFILE)) options.addAll(List.of("dawnwatch","tower","map","hunt","quest","party","guild","reputation"));
            if (sender.hasPermission(PERM_RACE)) options.add("gender");
            if (sender.hasPermission(PERM_ADMIN)) {
                options.add("admin");
            }
            return filterPrefix(options, args[0]);
        }

        if(args.length==2 && args[0].equalsIgnoreCase("effects") && sender.hasPermission(PERM_PROFILE)
                && plugin!=null && plugin.getCombat()!=null)
            return filterPrefix(List.of("full","solo","light"),args[1]);
        if(args.length==2 && args[0].equalsIgnoreCase("guild") && sender.hasPermission(PERM_PROFILE)
                && plugin!=null && plugin.getCombat()!=null && plugin.getCombat().dawnwatchEnabled())
            return filterPrefix(List.of("create","invite","accept","decline","leave","list","reputation","chat","vault","kick"),args[1]);
        if(args.length==2 && args[0].equalsIgnoreCase("party") && sender.hasPermission(PERM_PROFILE)
                && plugin!=null && plugin.getCombat()!=null && plugin.getCombat().dawnwatchEnabled())
            return filterPrefix(List.of("create","invite","accept","decline","rejoin","leave","promote","kick","list","chat","rally","ready","endless","aetherion"),args[1]);
        if (args.length >= 2 && args[0].equalsIgnoreCase("blacksmith")
                && sender instanceof Player && sender.hasPermission(PERM_BLACKSMITH)) {
            if (args.length == 2) return filterPrefix(List.of("cost"), args[1]);
            var smith = blacksmithGui != null ? blacksmithGui : plugin == null ? null : plugin.getBlacksmithGui();
            if (args.length == 3 && args[1].equalsIgnoreCase("cost") && smith != null)
                return filterPrefix(smith.templateIds(), args[2]);
        }

        if(args.length==2 && args[0].equalsIgnoreCase("tower") && sender instanceof Player
                && sender.hasPermission(PERM_PROFILE) && plugin!=null && plugin.getCombat()!=null
                && plugin.getCombat().dawnwatchEnabled())return filterPrefix(TowerDirectory.DESTINATIONS,args[1]);
        if(args.length==2 && args[0].equalsIgnoreCase("hunt") && sender.hasPermission(PERM_PROFILE)
                && plugin!=null && plugin.getCombat()!=null && plugin.getCombat().dawnwatchEnabled())
            {
                var names=new java.util.ArrayList<>(List.of("guide","join","endless","history","party","wallet","keys","open"));
                var items=plugin.getItemRegistry();
                if(items!=null)items.getMaterials().keySet().stream()
                        .filter(id->id.matches("mat_floor_(0[1-9]|1[0-4])")).sorted().forEach(names::add);
                if(items!=null)items.getStonesByTier().values().stream().map(s->s.id())
                        .filter(id->com.ashenrealms.rpg.gui.ForgeSources.huntStone(items,id).isPresent())
                        .sorted().forEach(names::add);
                return filterPrefix(names,args[1]);
            }
        if(args.length==2 && args[0].equalsIgnoreCase("quest") && sender.hasPermission(PERM_PROFILE)
                && plugin!=null && plugin.getCombat()!=null && plugin.getCombat().dawnwatchEnabled())
            return filterPrefix(List.of("boss","guide","relics","rewards"),args[1]);
        if(args.length==3 && args[0].equalsIgnoreCase("quest") && (args[1].equalsIgnoreCase("rewards") || args[1].equalsIgnoreCase("relics"))
                && sender.hasPermission(PERM_PROFILE) && plugin!=null && plugin.getCombat()!=null && plugin.getCombat().dawnwatchEnabled())
            return filterPrefix(List.of("1","2","3","4","5","6","7"),args[2]);
        if (args.length == 2 && args[0].equalsIgnoreCase("profile") && sender.hasPermission(PERM_PROFILE))
            return filterPrefix(List.of("gui","gear"), args[1]);
        if (args.length == 2 && args[0].equalsIgnoreCase("equip") && sender.hasPermission(PERM_PROFILE))
            return filterPrefix(List.of("helmet","chestplate","leggings","boots","ring","amulet"), args[1]);
        if (args.length == 2 && args[0].equalsIgnoreCase("unequip"))
            return filterPrefix(List.of("weapon"), args[1]);

        if (args.length >= 2 && args[0].equalsIgnoreCase("admin") && sender.hasPermission(PERM_ADMIN)) {
            if (args.length == 2) {
                return filterPrefix(ADMIN_SUBCOMMANDS, args[1]);
            }
            if (args.length == 3) {
                return filterPrefix(
                        Bukkit.getOnlinePlayers().stream().map(Player::getName).toList(),
                        args[2]
                );
            }
            if (args.length == 4) {
                return switch (args[1].toLowerCase(Locale.ROOT)) {
                    case "setrace" -> filterPrefix(Arrays.stream(Race.values()).map(Race::getId).toList(), args[3]);
                    case "setclass" -> filterPrefix(Arrays.stream(PlayerClass.values()).map(PlayerClass::getId).toList(), args[3]);
                    case "tutorial" -> filterPrefix(List.of("true", "false"), args[3]);
                    case "resource" -> filterPrefix(List.of("consume", "restore"), args[3]);
                    case "reset" -> filterPrefix(List.of("confirm"), args[3]);
                    default -> List.of();
                };
            }
            if (args.length == 5 && "resource".equalsIgnoreCase(args[1])) {
                return filterPrefix(Arrays.stream(ResourceType.values()).map(ResourceType::getKey).toList(), args[4]);
            }
        }
        return List.of();
    }

    private void handleAdminResource(CommandSender sender, String[] args) {
        if (args.length < 5) {
            sender.sendMessage(MessageUtils.warn(
                    "Cú pháp: /ashen admin resource <player> <consume|restore> <hp|mp|sta|poise> <amount>"));
            return;
        }
        if (resourceManager == null) {
            sender.sendMessage(MessageUtils.error("Hệ thống tài nguyên chưa sẵn sàng."));
            return;
        }
        TargetPlayer target = targetResolver.resolve(args[1]);
        if (target == null) {
            sender.sendMessage(MessageUtils.error("Không tìm thấy người chơi: " + args[1]));
            return;
        }
        String mode = args[2].toLowerCase(Locale.ROOT);
        if (!"consume".equals(mode) && !"restore".equals(mode)) {
            sender.sendMessage(MessageUtils.error("Thao tác không hợp lệ (chỉ chấp nhận consume hoặc restore)."));
            return;
        }
        Optional<ResourceType> typeOpt = ResourceType.fromKey(args[3]);
        if (typeOpt.isEmpty()) {
            sender.sendMessage(MessageUtils.error("Loại tài nguyên không hợp lệ: " + args[3]));
            return;
        }
        double amount;
        try {
            amount = Double.parseDouble(args[4]);
        } catch (NumberFormatException ex) {
            sender.sendMessage(MessageUtils.error("Số lượng phải là số dương hợp lệ."));
            return;
        }
        if (!Double.isFinite(amount) || amount <= 0.0) {
            sender.sendMessage(MessageUtils.error("Số lượng phải là số hữu hạn lớn hơn 0."));
            return;
        }
        if (resourceManager.getResources(target.uuid()).isEmpty()) {
            sender.sendMessage(MessageUtils.warn(
                    "Tài nguyên của " + target.name() + " chưa được nạp trong phiên hiện tại (người chơi cần online)."));
            return;
        }

        ResourceType type = typeOpt.get();
        ResourceOperationResult result = "consume".equals(mode)
                ? resourceManager.consume(target.uuid(), type, amount)
                : resourceManager.restore(target.uuid(), type, amount);

        if (!result.isSuccess()) {
            sender.sendMessage(MessageUtils.warn("Không thể cập nhật " + type.getDisplayName()
                    + " cho " + target.name() + " (" + result.name() + ")."));
            return;
        }
        ResourceSnapshot updated = resourceManager.getSnapshot(target.uuid()).orElseThrow();
        sender.sendMessage(MessageUtils.success("Đã " + ("consume".equals(mode) ? "tiêu hao" : "hồi phục")
                + " " + amount + " " + type.getDisplayName() + " của " + target.name()
                + " -> " + updated.getCurrentRounded(type) + "/" + updated.getMaxRounded(type)));
    }

    private void syncAndPersistAfterRace(UUID uuid) {
        if (statManager == null) {
            return;
        }
        Optional<CharacterData> cached = characterManager.getCached(uuid);
        if (cached.isEmpty()) {
            statManager.invalidate(uuid);
            return;
        }
        CharacterStats stats = statManager.recalculate(cached.get());
        if (resourceManager != null) {
            resourceManager.markPersistedAndSaveAsync(uuid, stats,cached.get().generation());
        }
    }

    private void sendFormattedProfile(CommandSender recipient, CharacterData data) {
        var world=recipient instanceof Player p && data.getUuid().equals(p.getUniqueId())?p.getWorld():null;
        var place=com.ashenrealms.rpg.world.TowerPortal.place(world==null?null:world.getName());
        if (statManager != null) {
            CharacterStats stats = statManager.getOrCalculate(data);
            ResourceSnapshot resources = resourceManager != null
                    ? resourceManager.getSnapshot(data.getUuid()).orElse(null)
                    : null;
            MessageUtils.buildProfileComponents(data, stats, resources,place).forEach(recipient::sendMessage);
            return;
        }
        BasicStats basic = characterManager.computeBasicStats(data);
        MessageUtils.basicProfileAt(data,basic,place).forEach(recipient::sendMessage);
    }

    private void syncStatsIfLoaded(UUID uuid) {
        if (statManager == null) {
            return;
        }
        Optional<CharacterData> cached = characterManager.getCached(uuid);
        if (cached.isEmpty()) {
            statManager.invalidate(uuid);
            return;
        }
        CharacterStats stats = statManager.recalculate(cached.get());
        if (resourceManager != null) {
            resourceManager.initializeOrSync(uuid, stats);
            if (resourceManager.isDirty(uuid)) {
                resourceManager.savePlayerAsync(uuid);
            }
        }
    }

    private void sendUsage(CommandSender sender) {
        sender.sendMessage(MessageUtils.info("Lệnh AshenRPG: /ashen <profile [gui|gear]|skills|effects|race|class|blacksmith|equip|unequip weapon"
                + (plugin!=null && plugin.getCombat()!=null && plugin.getCombat().dawnwatchEnabled()
                    && sender.hasPermission(PERM_PROFILE) ? "|tower|map|hunt|quest|party|guild|reputation" : "")
                + (sender.hasPermission(PERM_RACE) ? "|gender" : "")
                + (sender.hasPermission(PERM_ADMIN) ? "|admin" : "") + ">"));
    }

    private void sendAdminHelp(CommandSender sender) {
        sender.sendMessage(MessageUtils.info("=== AshenRPG Admin Commands ==="));
        sender.sendMessage(MessageUtils.info("/ashen admin info <player> - Xem dữ liệu nhân vật"));
        sender.sendMessage(MessageUtils.info("/ashen admin tutorial <player> <true|false> - Đặt trạng thái hướng dẫn Tầng 1"));
        sender.sendMessage(MessageUtils.info("/ashen admin setrace <player> <race> - Gán chủng tộc"));
        sender.sendMessage(MessageUtils.info("/ashen admin setclass <player> <class> - Gán Class"));
        sender.sendMessage(MessageUtils.info("/ashen admin setlevel <player> <level> - Đặt cấp độ (1-" + MAX_ADMIN_LEVEL + ")"));
        sender.sendMessage(MessageUtils.info("/ashen admin openrace <player> - Mở GUI chọn Race (theo điều kiện)"));
        sender.sendMessage(MessageUtils.info("/ashen admin openclass <player> - Mở GUI chọn Class (theo điều kiện)"));
        sender.sendMessage(MessageUtils.info("/ashen admin resource <player> <consume|restore> <hp|mp|sta|poise> <amount> - Kiểm thử tài nguyên"));
        sender.sendMessage(MessageUtils.info("/ashen admin reset <player> [confirm] - Xóa dữ liệu nhân vật (cần xác nhận)"));
    }

    private void runSync(Runnable task) {
        if (plugin == null) {
            task.run();
            return;
        }
        if (!plugin.isEnabled()) {
            return;
        }
        plugin.getServer().getScheduler().runTask(plugin, () -> {
            if (plugin.isEnabled()) {
                task.run();
            }
        });
    }

    private void logAsyncError(String action, Throwable err) {
        if (plugin != null) {
            plugin.getLogger().log(Level.SEVERE, "Error executing " + action, err);
        }
    }

    private static String senderKey(CommandSender sender) {
        if (sender instanceof Player player) {
            return player.getUniqueId().toString();
        }
        return "CONSOLE:" + sender.getName();
    }

    private static TargetPlayer resolveOnlineOrCachedTarget(String name) {
        Player online = Bukkit.getPlayerExact(name);
        if (online != null) {
            return new TargetPlayer(online.getUniqueId(), online.getName());
        }
        OfflinePlayer cached = Bukkit.getOfflinePlayerIfCached(name);
        if (cached != null) {
            String resolvedName = cached.getName() != null ? cached.getName() : name;
            return new TargetPlayer(cached.getUniqueId(), resolvedName);
        }
        return null;
    }

    private static Boolean parseBooleanStrict(String raw) {
        if ("true".equalsIgnoreCase(raw)) {
            return Boolean.TRUE;
        }
        if ("false".equalsIgnoreCase(raw)) {
            return Boolean.FALSE;
        }
        return null;
    }

    private static List<String> filterPrefix(List<String> candidates, String prefix) {
        String lower = prefix.toLowerCase(Locale.ROOT);
        return candidates.stream()
                .filter(c -> c.toLowerCase(Locale.ROOT).startsWith(lower))
                .toList();
    }

    private static boolean currentHuntFloor(Player p,String value){
        int floor=com.ashenrealms.rpg.world.TowerPortal.FLOORS.indexOf(p.getWorld().getName())+1;
        return floor>0 && value.equals(Integer.toString(floor));
    }
}
