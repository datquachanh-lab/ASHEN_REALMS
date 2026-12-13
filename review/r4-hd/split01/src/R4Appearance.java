package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.appearance.R4Roster.Gender;
import com.ashenrealms.rpg.appearance.R4Roster.Look;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.utils.MessageUtils;
import org.bukkit.NamespacedKey;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.persistence.PersistentDataType;
import java.io.IOException;
import java.util.*;
import java.util.logging.Level;

/** All player state is confined to the Paper thread. The HTTP handler sees only a published ZIP. */
public final class R4Appearance implements Listener, AutoCloseable {
    private final AshenRPG plugin;
    private final R4Pack pack;
    private final NamespacedKey key;
    private final Map<UUID, Optional<Look>> online = new HashMap<>();
    private final Map<UUID, UUID> sent = new HashMap<>();
    private final Set<UUID> declined = new HashSet<>();
    private final Set<UUID> warned = new HashSet<>();
    private final Map<UUID, Long> changed = new HashMap<>();
    private final Map<UUID,DisplayChannel> views = new LinkedHashMap<>();
    private final Map<UUID,R4Roster> published = new HashMap<>();
    private final Map<UUID,R4Pack.Revision> revisions = new HashMap<>();
    private boolean scheduled;

    public static R4Appearance start(AshenRPG plugin) {
        if (!plugin.getConfig().getBoolean("r4-local.enabled", false)) return null;
        if (!"127.0.0.1".equals(plugin.getServer().getIp()) || plugin.getServer().getOnlineMode()) {
            plugin.getLogger().warning("R4 local requires an offline server bound to 127.0.0.1. Skipping.");
            return null;
        }
        if (!plugin.getConfig().getBoolean("r4-local.split-slots",false)
                || !plugin.getServer().getMinecraftVersion().equals("1.21.4")
                || plugin.getServer().getMaxPlayers()>18 || !plugin.getServer().getOnlinePlayers().isEmpty()) {
            plugin.getLogger().warning("R4 split requires opt-in, Paper 1.21.4, empty server at startup, <=18 seats");
            return null;
        }
        try {
            var service = new R4Appearance(plugin);
            plugin.getServer().getPluginManager().registerEvents(service, plugin);
            plugin.getLogger().info("R4 local enabled, 28 skins loaded");
            return service;
        } catch (IOException | RuntimeException failure) {
            plugin.getLogger().log(Level.WARNING, "R4 local unavailable, keeping default skins", failure);
            return null;
        }
    }

    private R4Appearance(AshenRPG plugin) throws IOException {
        this.plugin = plugin;
        key = new NamespacedKey(plugin, "r4_gender");
        pack = new R4Pack(plugin.getConfig().getInt("r4-local.port", 25644));
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void join(PlayerJoinEvent e) {
        Player p = e.getPlayer();
        UUID id = p.getUniqueId();
        if (!id.equals(UUID.nameUUIDFromBytes(("OfflinePlayer:"+p.getName()).getBytes(java.nio.charset.StandardCharsets.UTF_8)))
                || views.containsKey(id) || views.size()>=18) {
            p.kickPlayer("R4 local: unsupported session");
            return;
        }
        var view = new DisplayChannel(id);
        for (UUID remote : views.keySet()) view.slots.add(remote);
        view.publish();
        try {
            view.attach(p);
        } catch (RuntimeException ex) {
            plugin.getLogger().log(Level.WARNING,"R4 split hook unavailable",ex);
            p.kickPlayer("R4 local: unsupported pipeline");
            return;
        }
        for (var existing : views.values()) {
            existing.slots.add(id);
            existing.publish();
        }
        views.put(id,view);
        online.put(id,Optional.empty());
        refresh();
    }

    @EventHandler
    public void quit(PlayerQuitEvent e) {
        UUID id = e.getPlayer().getUniqueId();
        var leaving = views.remove(id);
        if (leaving != null) leaving.detach();
        for (var existing : views.values()) {
            existing.slots.remove(id);
            existing.publish();
        }
        online.remove(id);
        revisions.remove(id);
        published.remove(id);
        pack.forget(id);
        sent.remove(id);
        declined.remove(id);
        warned.remove(id);
        changed.remove(id);
        refresh();
    }

    private CharacterData character(Player p) {
        var manager = plugin.getCharacterManager();
        UUID id = p.getUniqueId();
        if (!p.isOnline() || !online.containsKey(id) || manager.isLoading(id)
                || plugin.getServer().getPlayer(id) != p) return null;
        return manager.getCached(id).filter(CharacterData::hasRace).orElse(null);
    }

    public Optional<Gender> gender(Player p) {
        var data = character(p);
        if (data == null) return Optional.empty();
        return Gender.stored(p.getPersistentDataContainer().get(key, PersistentDataType.STRING), data.getCreatedAt());
    }

    public void loaded(Player p, boolean created) {
        var data = character(p);
        if (data == null) return;
        if (created) p.getPersistentDataContainer().remove(key);
        var chosen = gender(p);
        online.put(p.getUniqueId(), chosen.map(g -> new Look(data.getRace(), g)));
        refresh();
        if (chosen.isEmpty()) {
            plugin.getServer().getScheduler().runTaskLater(plugin, () -> {
                var latest = character(p);
                if (latest == null || latest.getCreatedAt() != data.getCreatedAt()
                        || latest.getRace() != data.getRace() || gender(p).isPresent()) return;
                if (p.getOpenInventory().getType() == org.bukkit.event.inventory.InventoryType.CRAFTING) {
                    plugin.getGuiManager().openGenderSelection(p);
                } else p.sendMessage(MessageUtils.info("Gõ /ashen gender để chọn giới tính."));
            }, 10L);
        }
    }

    public void reset(Player p) {
        p.getPersistentDataContainer().remove(key);
        if (online.containsKey(p.getUniqueId())) online.put(p.getUniqueId(), Optional.empty());
        changed.remove(p.getUniqueId());
        refresh();
    }

    public void select(Player p, Gender gender) {
        CharacterData data = character(p);
        if (data == null) return;
        UUID id = p.getUniqueId();
        var look = new Look(data.getRace(), gender);
        long now = System.nanoTime();
        if (!online.get(id).equals(Optional.of(look)) && changed.containsKey(id)
                && now - changed.get(id) < 30_000_000_000L) {
            p.sendMessage(MessageUtils.warn("Chờ 30 giây giữa hai lần đổi ngoại hình."));
            return;
        }
        if (!online.get(id).equals(Optional.of(look))) changed.put(id, now);
        p.getPersistentDataContainer().set(key, PersistentDataType.STRING, gender.encode(data.getCreatedAt()));
        online.put(id, Optional.of(look));
        declined.remove(id);
        warned.remove(id);
        p.sendMessage(MessageUtils.success("Đã chọn " + data.getRace().getDisplayName() + " • " + gender.label));
        refresh();
    }

    private void refresh() {
        if (scheduled) return;
        scheduled = true;
        plugin.getServer().getScheduler().runTaskLater(plugin, () -> {
            scheduled = false;
            for (Player player : plugin.getServer().getOnlinePlayers()) {
                UUID id = player.getUniqueId();
                DisplayChannel view = views.get(id);
                if (view == null) continue;
                R4Roster roster = view.slots.roster(online);
                if (!roster.equals(published.get(id))) {
                    try {
                        R4Pack.Revision rev = pack.publish(id,roster);
                        if (rev==null) revisions.remove(id);
                        else revisions.put(id,rev);
                        published.put(id,roster);
                    } catch (IOException ex) {
                        pack.forget(id);
                        revisions.remove(id);
                        published.remove(id);
                        plugin.getLogger().log(Level.WARNING,"R4 pack unavailable",ex);
                    }
                }
                sync(player,roster);
            }
        }, 3L);
    }

    private void sync(Player p, R4Roster roster) {
        UUID id = p.getUniqueId();
        int slot = R4Roster.slot(id);
        if (roster.conflicts().contains(slot)) {
            if (warned.add(id)) p.sendMessage(MessageUtils.warn("Trùng ô skin R4 #" + slot
                    + ". Tạm dùng skin mặc định cho ô này. Lựa chọn của bạn vẫn được lưu."));
        } else if (warned.remove(id)) {
            p.sendMessage(MessageUtils.info("Ô skin R4 đã hết xung đột."));
        }
        var active = revisions.get(id);
        UUID previous = sent.get(id);
        if (previous != null && (active == null || !previous.equals(active.id()))) {
            sent.remove(id);
            p.removeResourcePack(previous);
        }
        if (active == null || sent.containsKey(id) || declined.contains(id)) return;
        sent.put(id, active.id());
        p.addResourcePack(active.id(), active.url(), active.hash(), "ASHEN REALMS • Ngoại hình R4 HD", false);
    }

    @EventHandler
    public void status(PlayerResourcePackStatusEvent e) {
        Player p = e.getPlayer();
        UUID id = p.getUniqueId();
        if (!e.getID().equals(sent.get(id))) return;
        switch (e.getStatus()) {
            case ACCEPTED, DOWNLOADED -> { return; }
            case SUCCESSFULLY_LOADED -> p.sendMessage(MessageUtils.info("Đã nạp gói ngoại hình R4 HD."));
            default -> {
                sent.remove(id);
                declined.add(id);
                p.removeResourcePack(e.getID());
                p.sendMessage(MessageUtils.warn("Chưa nạp gói R4. Bạn vẫn có thể chơi. Dùng /ashen gender để thử lại."));
            }
        }
        plugin.getLogger().info("R4 viewer slot " + R4Roster.slot(id) + " " + e.getStatus() + " " + published.get(id));
    }

    @Override
    public void close() {
        try {
            sent.forEach((id, revision) -> {
                Player p = plugin.getServer().getPlayer(id);
                if (p != null) p.removeResourcePack(revision);
            });
        } finally {
            views.values().forEach(DisplayChannel::detach);
            pack.close();
        }
    }
}
