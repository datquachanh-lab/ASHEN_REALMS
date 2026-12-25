package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.AshenRPG;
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
    private final R4Visits<Player> visits = new R4Visits<>();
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
                && !com.ashenrealms.rpg.gui.RoyalUi.ATLAS_SHA1.equals(hash)
                && !com.ashenrealms.rpg.gui.RoyalUi.NDC_SHA1.equals(hash)
                && !com.ashenrealms.rpg.gui.RoyalUi.HUNT_SHA1.equals(hash)
                && !"b5579a527d03028dbd76ea433d2737432947e5d3".equals(hash)
                && !"4bb094fabb1a6aa7afb32ea6b4dac512ae1bd9ca".equals(hash)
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
                && !"8448dd4fc31e21e3a7494e71a7a78092f5485c2c".equals(hash)
                && !"ccd055edd7b0b962dd98b8134f374eece4866f38".equals(hash))
            throw new IOException("Unexpected Regalia SHA-1");
        return hash;
    }

    // Size is a pre-allocation guard. Only an exact digest match admits a large archive.
    private static final java.util.Map<Long,String> LARGE_REGALIA = java.util.Map.ofEntries(
            java.util.Map.entry(76_821_868L, "744351111447f6d748535d4f8ec378d093bf6be7e89d726574ec61ec890ebad8"), // Hunt NDC
            java.util.Map.entry(76_821_854L, "17ebd541986714aedd9e1277e2e513af5362b57a86a6f0a849f607768fa6a158"), // Hunt
            java.util.Map.entry(76_289_396L, "1dc4d4dee9134965a0bc95f80224fddd9704fb025f65a92190e70a76648c7888"), // Tower atlas
            java.util.Map.entry(76_283_244L, "39041947bb4414e4c84236dc5d94ad998358f6c92cd98c4b800c7430afaa71d2"), // Character steps
            java.util.Map.entry(75_088_474L, "6fc47b47226823e856203473f5cdb9c3a049907be0e49f83fde678ef34146809"), // Seven origins
            java.util.Map.entry(74_903_057L, "c7d2fdd3cf108f05bfde49c49a07e89d19afdeae57e7df608ceae14da36adb29"), // Nexus landmarks
            java.util.Map.entry(74_892_938L, "f92a975c717d9a71cdcc3d20426ddf1aa5044e89b54efc8b30d812685b9555ed"), // Grip09 + Compass88
            java.util.Map.entry(74_844_835L, "598b2e50abaa7476aa8091b59c2ec575a25f590f15af1cfd69d73f9294bf8bdf"), // Slate
            java.util.Map.entry(74_853_264L, "c98a337853c6562fc835e523fc98496f32d1a27492af944df8bcf66e8cc103fa"), // Grip06
            java.util.Map.entry(74_865_783L, "eb305504a5d7abb46db28f24b3e0b12266b2fee7474236e69553b2962e02e1c7"), // Grip07
            java.util.Map.entry(74_865_777L, "66f696d994b573e5ce8966e2046a26aede5b58ba3f73cf59d487bdeaaa0a7a21"), // Grip08
            java.util.Map.entry(74_865_829L, "9bf1f28849485195ee3825d5d695aa92d8bdf8f8aeda2a100f85f93acfc58c10")  // Grip09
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
        Player player=e.getPlayer();
        visits.join(player.getUniqueId(),player);
        if(!plugin.guardedLogin())admit(player);
        refresh();
    }
    public void admit(Player player) {
        if(plugin.authenticated(player) && visits.admit(player.getUniqueId(),player))refresh();
    }

    @EventHandler
    public void quit(PlayerQuitEvent e) {
        if(visits.quit(e.getPlayer().getUniqueId(),e.getPlayer()))refresh();
    }

    @Override public void accept(View view) {
        Player player=plugin.getServer().getPlayer(view.id());
        if(player==null || !plugin.authenticated(player))return;
        var current=plugin.getIdentity().current(player);
        if(current==null || !visits.accept(player,view,current.appearance()))return;
        refresh();
        if(plugin.getWeapons()!=null)plugin.getWeapons().identityChanged(player);
    }

    @Override public void withdraw(View view) {
        if(visits.withdraw(view))refresh();
    }

    private void refresh() {
        if (scheduled) return;
        scheduled = true;
        plugin.getServer().getScheduler().runTaskLater(plugin, () -> {
            scheduled = false;
            var online=visits.roster(plugin::authenticated);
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
                var visit=visits.viewer(player.getUniqueId(),player);
                if (visit!=null && plugin.authenticated(player)) sync(player, roster,visit);
            }
        }, 3L);
    }

    private void sync(Player p, R4Roster roster, R4Visits.Visit<Player> visit) {
        UUID id = p.getUniqueId();
        int slot = R4Roster.slot(id);
        if (roster.conflicts().contains(slot)) {
            if (!visit.warned) p.sendMessage(MessageUtils.warn("Trùng ô skin R4 #" + slot
                    + ". Tạm dùng skin mặc định cho ô này. Lựa chọn của bạn vẫn được lưu."));
            visit.warned=true;
        } else if (visit.warned) {
            visit.warned=false;
            p.sendMessage(MessageUtils.info("Ô skin R4 đã hết xung đột."));
        }
        UUID previous = visit.sent;
        if (previous != null && (active == null || !previous.equals(active.id()))) {
            visit.sent=null;
            p.removeResourcePack(previous);
        }
        if (active == null || visit.sent!=null || visit.declined) return;
        visit.sent=active.id();
        p.addResourcePack(active.id(), active.url(), active.hash(), "ASHEN REALMS • Ngoại hình R4 HD", false);
    }

    @EventHandler
    public void status(PlayerResourcePackStatusEvent e) {
        Player p = e.getPlayer();
        UUID id = p.getUniqueId();
        var visit=visits.viewer(id,p);
        if (visit==null || plugin.getServer().getPlayer(id)!=p || !e.getID().equals(visit.sent)
                || !plugin.authenticated(p)) return;
        switch (e.getStatus()) {
            case ACCEPTED, DOWNLOADED -> { return; }
            case SUCCESSFULLY_LOADED -> p.sendMessage(MessageUtils.info("Đã nạp gói ngoại hình R4 HD."));
            default -> {
                visit.sent=null;
                visit.declined=true;
                p.removeResourcePack(e.getID());
                p.sendMessage(MessageUtils.warn("Chưa nạp gói R4. Bạn vẫn có thể chơi."));
            }
        }
        plugin.getLogger().info("R4 viewer slot " + R4Roster.slot(id) + " " + e.getStatus() + " " + published);
    }

    @Override
    public void close() {
        try {
            for(Player p:plugin.getServer().getOnlinePlayers()){
                var visit=visits.viewer(p.getUniqueId(),p);
                if(visit!=null && visit.sent!=null)p.removeResourcePack(visit.sent);
            }
        } finally {
            pack.close();
        }
    }
}
