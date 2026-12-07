package com.ashenrealms.r5harness;

import kr.toxicity.model.api.bukkit.platform.BukkitAdapter;
import kr.toxicity.model.api.platform.PlatformPlayer;
import kr.toxicity.model.api.tracker.EntityTracker;
import kr.toxicity.model.api.tracker.EntityTrackerRegistry;
import kr.toxicity.model.api.tracker.TrackerUpdateAction;
import kr.toxicity.model.api.util.function.BonePredicate;
import org.bukkit.Bukkit;
import org.bukkit.World;
import org.bukkit.command.Command;
import org.bukkit.command.CommandExecutor;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.plugin.java.JavaPlugin;

import java.util.*;

public final class AshenR5SandboxHarness extends JavaPlugin implements CommandExecutor, Listener {

    private final Map<UUID, Set<String>> mockEquipped = new HashMap<>();
    private final Set<UUID> selfHidePlayers = new HashSet<>();
    private final Map<UUID, double[]> lastPlayerPos = new HashMap<>();
    private final Map<UUID, String> lastAnimState = new HashMap<>();

    @Override
    public void onEnable() {
        Objects.requireNonNull(getCommand("r5cam")).setExecutor(this);
        Objects.requireNonNull(getCommand("r5armor")).setExecutor(this);
        Objects.requireNonNull(getCommand("r5perf")).setExecutor(this);
        Objects.requireNonNull(getCommand("r5exec")).setExecutor(this);
        Objects.requireNonNull(getCommand("r5slot")).setExecutor(this);
        Objects.requireNonNull(getCommand("r5clear")).setExecutor(this);
        Objects.requireNonNull(getCommand("r5state")).setExecutor(this);
        Bukkit.getPluginManager().registerEvents(this, this);
        Bukkit.getScheduler().runTaskTimer(this, this::tickPlayerLocomotion, 2L, 2L);
        getLogger().info("AshenR5SandboxHarness enabled (ISOLATED SANDBOX ONLY).");
    }

    private void tickPlayerLocomotion() {
        for (Player p : Bukkit.getOnlinePlayers()) {
            EntityTrackerRegistry reg = EntityTrackerRegistry.registry(p.getUniqueId());
            if (reg == null || reg.trackers().isEmpty()) {
                lastPlayerPos.remove(p.getUniqueId());
                lastAnimState.remove(p.getUniqueId());
                continue;
            }
            var loc = p.getLocation();
            double[] prev = lastPlayerPos.get(p.getUniqueId());
            double horizDist = 0.0;
            if (prev != null) {
                double dx = loc.getX() - prev[0];
                double dz = loc.getZ() - prev[1];
                horizDist = Math.hypot(dx, dz);
            }
            lastPlayerPos.put(p.getUniqueId(), new double[]{loc.getX(), loc.getZ()});

            String nextState;
            if (!p.isOnGround() && p.getVelocity().getY() > 0.05) {
                nextState = "jump";
            } else if (p.isSneaking()) {
                nextState = "sneak";
            } else if (horizDist > 0.04) {
                nextState = p.isSprinting() ? "run" : "walk";
            } else {
                nextState = "idle";
            }

            String prevState = lastAnimState.getOrDefault(p.getUniqueId(), "idle");
            if (!nextState.equals(prevState)) {
                lastAnimState.put(p.getUniqueId(), nextState);
                for (EntityTracker tr : reg.trackers()) {
                    if (!prevState.equals("idle")) {
                        tr.stopAnimation(b -> true, prevState);
                    }
                    tr.animate(nextState);
                }
            }
        }
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent event) {
        Player p = event.getPlayer();
        Bukkit.getScheduler().runTaskLater(this, () -> {
            if (mockEquipped.containsKey(p.getUniqueId())) {
                applyArmorState(p);
            }
            if (selfHidePlayers.contains(p.getUniqueId())) {
                setSelfHide(p, true);
            }
        }, 10L);
    }

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        String name = command.getName().toLowerCase(Locale.ROOT);
        if (name.equals("r5perf")) {
            return handlePerf(sender);
        }
        if (name.equals("r5cam")) {
            return handleCam(sender, args);
        }
        if (name.equals("r5armor")) {
            return handleArmor(sender, args);
        }
        if (name.equals("r5exec")) {
            if (args.length < 2) return true;
            Player p = Bukkit.getPlayerExact(args[0]);
            if (p == null) { sender.sendMessage("[R5EXEC] Player not found: " + args[0]); return true; }
            String cmdLine = String.join(" ", Arrays.copyOfRange(args, 1, args.length));
            boolean ok = p.performCommand(cmdLine);
            sender.sendMessage("[R5EXEC] " + p.getName() + " /" + cmdLine + " -> " + ok);
            return true;
        }
        if (name.equals("r5slot")) {
            if (args.length < 2) return true;
            Player p = Bukkit.getPlayerExact(args[0]);
            if (p != null) {
                int slot = Math.max(0, Math.min(8, Integer.parseInt(args[1])));
                p.getInventory().setHeldItemSlot(slot);
                sender.sendMessage("[R5SLOT] " + p.getName() + " slot=" + slot);
            }
            return true;
        }
        if (name.equals("r5state")) {
            return handleState(sender, args);
        }
        if (name.equals("r5clear")) {
            int closed = 0, killed = 0;
            for (EntityTrackerRegistry reg : new ArrayList<>(EntityTrackerRegistry.registries())) {
                if (Bukkit.getPlayer(reg.uuid()) == null) {
                    reg.close(kr.toxicity.model.api.tracker.Tracker.CloseReason.REMOVE);
                    closed++;
                }
            }
            for (World w : Bukkit.getWorlds()) {
                for (Entity e : new ArrayList<>(w.getEntities())) {
                    if (!(e instanceof Player)) {
                        e.remove();
                        killed++;
                    }
                }
            }
            sender.sendMessage("[R5CLEAR] closedTrackers=" + closed + " removedEntities=" + killed);
            return true;
        }
        return false;
    }

    private boolean handlePerf(CommandSender sender) {
        double[] tps = Bukkit.getTPS();
        double mspt = Bukkit.getAverageTickTime();
        Runtime rt = Runtime.getRuntime();
        long usedMb = (rt.totalMemory() - rt.freeMemory()) / (1024 * 1024);
        long maxMb = rt.maxMemory() / (1024 * 1024);
        int registries = EntityTrackerRegistry.registries().size();
        int trackers = 0;
        for (EntityTrackerRegistry reg : EntityTrackerRegistry.registries()) {
            trackers += reg.trackers().size();
        }
        int entities = 0;
        for (World w : Bukkit.getWorlds()) {
            entities += w.getEntities().size();
        }
        String msg = String.format(Locale.US,
                "[R5PERF] TPS=%.2f,%.2f,%.2f | MSPT=%.2fms | Heap=%d/%dMB | Registries=%d | Trackers=%d | WorldEntities=%d",
                tps[0], tps[1], tps[2], mspt, usedMb, maxMb, registries, trackers, entities);
        getLogger().info(msg);
        sender.sendMessage(msg);
        return true;
    }

    private Player resolvePlayer(CommandSender sender, String[] args, int idx) {
        if (args.length > idx) {
            return Bukkit.getPlayerExact(args[idx]);
        }
        return (sender instanceof Player p) ? p : Bukkit.getOnlinePlayers().stream().findFirst().orElse(null);
    }

    private boolean handleCam(CommandSender sender, String[] args) {
        if (args.length < 1) {
            sender.sendMessage("Usage: /r5cam <selfhide|hidehead|status> [on|off] [player]");
            return true;
        }
        String mode = args[0].toLowerCase(Locale.ROOT);
        Player target = resolvePlayer(sender, args, 2);
        if (target == null) {
            sender.sendMessage("[R5CAM] No target player online.");
            return true;
        }
        if (mode.equals("status")) {
            EntityTrackerRegistry reg = EntityTrackerRegistry.registry(target.getUniqueId());
            int cnt = reg == null ? 0 : reg.trackers().size();
            sender.sendMessage("[R5CAM] player=" + target.getName() + " trackers=" + cnt + " selfHide=" + selfHidePlayers.contains(target.getUniqueId()));
            return true;
        }
        boolean enable = args.length < 2 || args[1].equalsIgnoreCase("on") || args[1].equalsIgnoreCase("true");
        if (mode.equals("selfhide")) {
            if (enable) selfHidePlayers.add(target.getUniqueId()); else selfHidePlayers.remove(target.getUniqueId());
            int updated = setSelfHide(target, enable);
            String msg = "[R5CAM] selfhide=" + enable + " updatedTrackers=" + updated + " player=" + target.getName();
            getLogger().info(msg);
            sender.sendMessage(msg);
            return true;
        }
        if (mode.equals("hidehead")) {
            EntityTrackerRegistry reg = EntityTrackerRegistry.registry(target.getUniqueId());
            if (reg == null) {
                sender.sendMessage("[R5CAM] No active tracker registry for " + target.getName());
                return true;
            }
            TrackerUpdateAction.TogglePart action = enable ? TrackerUpdateAction.TogglePart.FALSE : TrackerUpdateAction.TogglePart.TRUE;
            BonePredicate pred = BonePredicate.name("head").withChildren();
            int updated = 0;
            for (EntityTracker tr : reg.trackers()) {
                tr.update(action, pred);
                updated++;
            }
            String msg = "[R5CAM] hidehead=" + enable + " updatedTrackers=" + updated;
            getLogger().info(msg);
            sender.sendMessage(msg);
            return true;
        }
        return true;
    }

    private int setSelfHide(Player p, boolean hide) {
        EntityTrackerRegistry reg = EntityTrackerRegistry.registry(p.getUniqueId());
        if (reg == null) return 0;
        PlatformPlayer pp = BukkitAdapter.adapt(p);
        int updated = 0;
        for (EntityTracker tr : reg.trackers()) {
            if (hide) tr.hide(pp); else tr.show(pp);
            updated++;
        }
        return updated;
    }

    private boolean handleArmor(CommandSender sender, String[] args) {
        if (args.length < 1) {
            sender.sendMessage("Usage: /r5armor <init|equip|unequip|status> [piece|all] [player]");
            return true;
        }
        String sub = args[0].toLowerCase(Locale.ROOT);
        Player target = resolvePlayer(sender, args, sub.equals("init") || sub.equals("status") ? 1 : 2);
        if (target == null) {
            sender.sendMessage("[R5ARMOR] No target player online.");
            return true;
        }
        Set<String> eq = mockEquipped.computeIfAbsent(target.getUniqueId(), k -> new LinkedHashSet<>());
        if (sub.equals("init")) {
            eq.clear();
            int n = applyArmorState(target);
            sender.sendMessage("[R5ARMOR] Initialized bare state (0 armor, full hair) on " + n + " trackers.");
            return true;
        }
        if (sub.equals("status")) {
            sender.sendMessage("[R5ARMOR] Equipped=" + eq);
            return true;
        }
        String piece = args.length > 1 ? args[1].toLowerCase(Locale.ROOT) : "all";
        if (sub.equals("equip")) {
            if (piece.equals("helmet_t1")) { eq.remove("helmet_t7"); eq.add("helmet_t1"); }
            else if (piece.equals("helmet_t7")) { eq.remove("helmet_t1"); eq.add("helmet_t7"); }
            else if (piece.equals("all")) { eq.addAll(List.of("helmet_t1", "chest_t1", "leggings_t1", "boots_t1")); }
            else { eq.add(piece); }
        } else if (sub.equals("unequip")) {
            if (piece.equals("all")) eq.clear();
            else if (piece.equals("helmet")) { eq.remove("helmet_t1"); eq.remove("helmet_t7"); }
            else eq.remove(piece);
        }
        int updated = applyArmorState(target);
        String msg = "[R5ARMOR] " + sub + " " + piece + " -> equipped=" + eq + " trackers=" + updated;
        getLogger().info(msg);
        sender.sendMessage(msg);
        return true;
    }

    private boolean handleState(CommandSender sender, String[] args) {
        Player p = resolvePlayer(sender, args, 0);
        if (p == null) {
            sender.sendMessage("[R5STATE] No target player online.");
            return true;
        }
        EntityTrackerRegistry reg = EntityTrackerRegistry.registry(p.getUniqueId());
        List<String> trInfo = new ArrayList<>();
        if (reg != null) {
            PlatformPlayer pp = BukkitAdapter.adapt(p);
            for (EntityTracker tr : reg.trackers()) {
                trInfo.add(tr.name() + "(bones=" + tr.bones().size() + ",hide=" + tr.isHide(pp) + ",spawned=" + tr.isSpawned(pp) + ")");
            }
        }
        var loc = p.getLocation();
        String animState = lastAnimState.getOrDefault(p.getUniqueId(), "idle");
        String msg = String.format(Locale.US,
                "[R5STATE] %s pos=(%.2f,%.2f,%.2f) yaw=%.1f pitch=%.1f sprint=%s sneak=%s onGround=%s animState=%s trackers=%s",
                p.getName(), loc.getX(), loc.getY(), loc.getZ(), loc.getYaw(), loc.getPitch(),
                p.isSprinting(), p.isSneaking(), p.isOnGround(), animState, trInfo);
        getLogger().info(msg);
        sender.sendMessage(msg);
        return true;
    }

    private int applyArmorState(Player p) {
        Set<String> eq = mockEquipped.getOrDefault(p.getUniqueId(), Collections.emptySet());
        List<EntityTracker> targets = new ArrayList<>();
        EntityTrackerRegistry selfReg = EntityTrackerRegistry.registry(p.getUniqueId());
        if (selfReg != null) targets.addAll(selfReg.trackers());
        for (Entity nearby : p.getNearbyEntities(12, 6, 12)) {
            EntityTrackerRegistry nr = EntityTrackerRegistry.registry(nearby.getUniqueId());
            if (nr != null) targets.addAll(nr.trackers());
        }
        for (EntityTracker tr : targets) {
            toggle(tr, "armor_t1_helmet", eq.contains("helmet_t1"));
            toggle(tr, "armor_t7_helmet", eq.contains("helmet_t7"));
            boolean anyHelmet = eq.contains("helmet_t1") || eq.contains("helmet_t7");
            toggle(tr, "hair_crown", !anyHelmet);
            toggle(tr, "hair_side_r", !anyHelmet);
            toggle(tr, "hair_side_l", !anyHelmet);
            toggle(tr, "hair_back", !anyHelmet);
            toggle(tr, "hair_fringe", !anyHelmet);
            toggle(tr, "armor_t1_chest", eq.contains("chest_t1"));
            toggle(tr, "armor_t1_arm_l", eq.contains("chest_t1"));
            toggle(tr, "armor_t1_arm_r", eq.contains("chest_t1"));
            toggle(tr, "armor_t1_leg_l", eq.contains("leggings_t1"));
            toggle(tr, "armor_t1_leg_r", eq.contains("leggings_t1"));
            toggle(tr, "armor_t1_boot_l", eq.contains("boots_t1"));
            toggle(tr, "armor_t1_boot_r", eq.contains("boots_t1"));
        }
        return targets.size();
    }

    private void toggle(EntityTracker tr, String boneName, boolean visible) {
        TrackerUpdateAction.TogglePart act = visible
                ? TrackerUpdateAction.TogglePart.TRUE
                : TrackerUpdateAction.TogglePart.FALSE;
        tr.update(act, BonePredicate.name(boneName).withChildren());
    }
}
