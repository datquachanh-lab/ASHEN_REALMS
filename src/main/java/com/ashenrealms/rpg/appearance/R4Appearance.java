package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.appearance.R4Roster.Gender;
import com.ashenrealms.rpg.appearance.R4Roster.Look;
import com.ashenrealms.rpg.character.AppearanceSink;
import com.ashenrealms.rpg.utils.MessageUtils;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import java.io.IOException;
import java.util.*;
import java.util.logging.Level;

/** All player state is confined to the Paper thread. The HTTP handler sees only a published ZIP. */
public final class R4Appearance implements Listener, AutoCloseable, AppearanceSink {
    private final AshenRPG plugin;
    private final R4Pack pack;
    private final Map<UUID, Optional<Look>> online = new HashMap<>();
    private final Map<UUID, UUID> sent = new HashMap<>();
    private final Set<UUID> declined = new HashSet<>();
    private final Set<UUID> warned = new HashSet<>();
    private Map<Integer,Look> published = Map.of();
    private R4Pack.Revision active;
    private boolean scheduled;

    public static R4Appearance start(AshenRPG plugin) {
        var file=plugin.getDataFolder().toPath().resolve("AshenRoyalRegalia.zip");
        boolean regalia=plugin.getServer().getServerResourcePack()==null
                && java.nio.file.Files.isRegularFile(file,java.nio.file.LinkOption.NOFOLLOW_LINKS)
                && plugin.getConfig().getBoolean("r4-local.regalia",true);
        if (!plugin.getConfig().getBoolean("r4-local.enabled", false) && !regalia) return null;
        if (!"127.0.0.1".equals(plugin.getServer().getIp()) || plugin.getServer().getOnlineMode()) {
            plugin.getLogger().warning("R4 local requires an offline server bound to 127.0.0.1. Skipping.");
            return null;
        }
        try {
            var service = new R4Appearance(plugin,regalia ? loadRegalia(file) : null);
            plugin.getServer().getPluginManager().registerEvents(service, plugin);
            plugin.getLogger().info("R4 local enabled, 28 skins loaded");
            return service;
        } catch (IOException | RuntimeException | java.security.NoSuchAlgorithmException failure) {
            plugin.getLogger().log(Level.WARNING, "R4 local unavailable, keeping default skins", failure);
            return null;
        }
    }

    public String regaliaUrl() { return pack.regaliaUrl(); }

    private final String regaliaSha1;

    public String regaliaSha1() { return regaliaSha1; }

    static String approvedRegaliaHash(byte[] data) throws IOException, java.security.NoSuchAlgorithmException {
        String hash = HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-1").digest(data));
        if (!com.ashenrealms.rpg.gui.RoyalUi.REGALIA_SHA1.equals(hash)
                && !"ea5afb2274fa8098632a7dd942c723b10ba6ddb8".equals(hash)
                && !"1cf05c6a6451608ff6654910b1de2f90148323a5".equals(hash)
                && !"3f6a95b25d8127be8eccb8ad5b9c763a52e0e71c".equals(hash)
                && !"8fa17ed8439cf0670fd81ca0e9395d96d4f95b62".equals(hash)
                && !"df31c8fdb3448d748763d2b05965515feaa1807f".equals(hash)
                && !"f3f69e88bbb2974dc6d2a1417c4b2f77f122fec2".equals(hash)
                && !"74a7fa6d3cbb9142939a10b358f5f9bad9c73baa".equals(hash)
                && !"0d89809e6446bc5da7e154ff09d424e105ef43de".equals(hash)
                && !"3a9e30e6698526bf76b3456e95d5e4450e34d526".equals(hash)
                && !"8cc86a994a57606812835ae7316ae42a3759fba4".equals(hash)
                && !"cf9116d1836b1ae502ab226ae4f585616e365ac3".equals(hash)
                && !"3cc5d114c502fcb82b258d78302d143a63e3ac64".equals(hash)
                && !"dc6fc85ebf606c2efa07945d8b8584fbca1fa252".equals(hash)
                && !"147157e4abc942a3ab07a4ddfedc4b796ab130c6".equals(hash)
                && !"ccd055edd7b0b962dd98b8134f374eece4866f38".equals(hash))
            throw new IOException("Unexpected Regalia SHA-1");
        return hash;
    }

    // Size is a pre-allocation guard. Only an exact digest match admits a large archive.
    private static final java.util.Map<Long,String> LARGE_REGALIA = java.util.Map.of(
            74_892_938L, "f92a975c717d9a71cdcc3d20426ddf1aa5044e89b54efc8b30d812685b9555ed", // Grip09 + Compass88
            74_844_835L, "598b2e50abaa7476aa8091b59c2ec575a25f590f15af1cfd69d73f9294bf8bdf", // Slate
            74_853_264L, "c98a337853c6562fc835e523fc98496f32d1a27492af944df8bcf66e8cc103fa", // Grip06
            74_865_783L, "eb305504a5d7abb46db28f24b3e0b12266b2fee7474236e69553b2962e02e1c7", // Grip07
            74_865_777L, "66f696d994b573e5ce8966e2046a26aede5b58ba3f73cf59d487bdeaaa0a7a21", // Grip08
            74_865_829L, "9bf1f28849485195ee3825d5d695aa92d8bdf8f8aeda2a100f85f93acfc58c10"  // Grip09
    );

    record Archive(byte[] bytes, String sha1) {}

    // Keep the previous limit for all other files. Verify the very bytes we serve.
    static Archive loadRegalia(java.nio.file.Path path) throws IOException, java.security.NoSuchAlgorithmException {
        byte[] bytes;
        try (var input = java.nio.channels.FileChannel.open(path,
                java.nio.file.StandardOpenOption.READ, java.nio.file.LinkOption.NOFOLLOW_LINKS)) {
            long length = input.size();
            if (length > 32L * 1024 * 1024 && !LARGE_REGALIA.containsKey(length))
                throw new IOException("Large Regalia archive");
            bytes = new byte[(int) length];
            var buffer = java.nio.ByteBuffer.wrap(bytes);
            while (buffer.hasRemaining()) {
                if (input.read(buffer) <= 0) throw new IOException("Incomplete Regalia archive");
            }
            if (input.size() != length) throw new IOException("Regalia size changed during read");
        }
        String expected = LARGE_REGALIA.get((long) bytes.length);
        if (expected != null) {
            var digest = java.security.MessageDigest.getInstance("SHA-256").digest(bytes);
            if (!expected.equals(HexFormat.of().formatHex(digest)))
                throw new IOException("Unexpected Regalia SHA-256");
        }
        return new Archive(bytes, approvedRegaliaHash(bytes));
    }

    private R4Appearance(AshenRPG plugin,Archive data) throws IOException {
        regaliaSha1 = data == null ? null : data.sha1();
        this.plugin = plugin;
        pack = new R4Pack(plugin.getConfig().getInt("r4-local.port", 25644),data == null ? null : data.bytes());
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void join(PlayerJoinEvent e) {
        if(!plugin.guardedLogin())admit(e.getPlayer());
    }
    public void admit(Player player) {
        if(!plugin.authenticated(player))return;
        online.put(player.getUniqueId(), Optional.empty());
        refresh();
    }

    @EventHandler
    public void quit(PlayerQuitEvent e) {
        UUID id = e.getPlayer().getUniqueId();
        online.remove(id);
        snapshots.remove(id);
        sent.remove(id);
        declined.remove(id);
        warned.remove(id);
        refresh();
    }

    private final Map<UUID, View> snapshots = new HashMap<>();

    @Override public void accept(View view) {
        if (!online.containsKey(view.id())) return;
        View old = snapshots.get(view.id());
        if (old!=null && old.revision()>=view.revision()) return;
        snapshots.put(view.id(),view);
        Player player=plugin.getServer().getPlayer(view.id());
        if (player!=null && plugin.getWeapons()!=null) plugin.getWeapons().identityChanged(player);
        online.put(view.id(),Optional.ofNullable(view.gender()).map(g -> new Look(view.race(),Gender.valueOf(g.name()),view.role())));
        refresh();
    }

    @Override public void withdraw(View view) {
        if (snapshots.remove(view.id(),view) && online.containsKey(view.id())) {
            online.put(view.id(),Optional.empty());
            refresh();
        }
    }

    private void refresh() {
        if (scheduled) return;
        scheduled = true;
        plugin.getServer().getScheduler().runTaskLater(plugin, () -> {
            scheduled = false;
            R4Roster roster = R4Roster.resolve(online);
            if (!roster.canReuse(published,online.keySet())) {
                try {
                    active = pack.publish(roster);
                    published = roster.slots();
                } catch (IOException ex) {
                    active = null;
                    published = Map.of();
                    plugin.getLogger().log(Level.WARNING, "R4 pack unavailable", ex);
                }
            }
            for (Player player : plugin.getServer().getOnlinePlayers()) {
                if (online.containsKey(player.getUniqueId()) && plugin.authenticated(player)) sync(player, roster);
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
        if (plugin.getServer().getPlayer(id)!=p || !e.getID().equals(sent.get(id))) return;
        switch (e.getStatus()) {
            case ACCEPTED, DOWNLOADED -> { return; }
            case SUCCESSFULLY_LOADED -> p.sendMessage(MessageUtils.info("Đã nạp gói ngoại hình R4 HD."));
            default -> {
                sent.remove(id);
                declined.add(id);
                p.removeResourcePack(e.getID());
                p.sendMessage(MessageUtils.warn("Chưa nạp gói R4. Bạn vẫn có thể chơi."));
            }
        }
        plugin.getLogger().info("R4 viewer slot " + R4Roster.slot(id) + " " + e.getStatus() + " " + published);
    }

    @Override
    public void close() {
        try {
            sent.forEach((id, revision) -> {
                Player p = plugin.getServer().getPlayer(id);
                if (p != null) p.removeResourcePack(revision);
            });
        } finally {
            pack.close();
        }
    }
}
