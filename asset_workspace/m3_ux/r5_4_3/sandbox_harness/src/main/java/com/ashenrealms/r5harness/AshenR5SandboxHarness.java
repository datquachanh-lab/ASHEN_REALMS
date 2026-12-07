package com.ashenrealms.r5harness;

import kr.toxicity.model.api.BetterModel;
import kr.toxicity.model.api.animation.AnimationIterator;
import kr.toxicity.model.api.animation.AnimationModifier;
import kr.toxicity.model.api.animation.RunningAnimation;
import kr.toxicity.model.api.bone.RenderedBone;
import kr.toxicity.model.api.bukkit.platform.BukkitAdapter;
import kr.toxicity.model.api.data.renderer.ModelRenderer;
import kr.toxicity.model.api.platform.PlatformPlayer;
import kr.toxicity.model.api.tracker.EntityTracker;
import kr.toxicity.model.api.tracker.EntityTrackerRegistry;
import kr.toxicity.model.api.tracker.Tracker;
import kr.toxicity.model.api.tracker.TrackerUpdateAction;
import kr.toxicity.model.api.util.function.BonePredicate;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.command.Command;
import org.bukkit.command.CommandExecutor;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.Entity;
import org.bukkit.entity.EntityType;
import org.bukkit.entity.Player;
import org.bukkit.entity.Villager;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerChangedWorldEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.player.PlayerRespawnEvent;
import org.bukkit.event.player.PlayerTeleportEvent;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;

import java.util.*;

/**
 * Isolated R5.4.3 Sandbox Verification Harness (v1.2.0-R5.4.3).
 * Resolves all 7 audit findings:
 * - R543-AUDIT-01: Centralized priority arbitration & monotonic clock
 * - R543-AUDIT-02: Tracker identity & closed-tracker pruning
 * - R543-AUDIT-03: Strict scoped cleanup of owned entities only
 * - R543-AUDIT-04: Equipment slot exclusivity & piece allowlist
 * - R543-AUDIT-05: Layered visibility composition
 * - R543-AUDIT-06: Locomotion & interruption state machine
 * - R543-AUDIT-07: Async callback marshaling & generation tokens
 */
public final class AshenR5SandboxHarness extends JavaPlugin implements CommandExecutor, Listener {

    private final EquipmentLoadout defaultLoadout = new EquipmentLoadout();
    private final Map<UUID, EquipmentLoadout> loadoutByEntity = new HashMap<>();
    private final Set<UUID> entityScopedHideHead = new HashSet<>();
    private final Set<UUID> selfHidePlayers = new HashSet<>();

    private final OwnedResourceRegistry ownedRegistry = new OwnedResourceRegistry();
    private final Map<String, UUID> unownedNpcRegistry = new LinkedHashMap<>(); // for adversarial unowned testing

    private final AnimationController controller = new AnimationController();
    private BukkitTask controllerTask;

    @Override
    public void onEnable() {
        for (String cmd : List.of("r5cam", "r5armor", "r5perf", "r5exec", "r5slot", "r5clear", "r5state", "r5npc", "r5anim", "r5stress")) {
            Objects.requireNonNull(getCommand(cmd)).setExecutor(this);
        }
        Bukkit.getPluginManager().registerEvents(this, this);
        controller.setPluginEnabled(true);
        controllerTask = Bukkit.getScheduler().runTaskTimer(this, this::tickController, 2L, 2L);
        getLogger().info("AshenR5SandboxHarness v1.2.0-R5.4.3 enabled (ISOLATED SANDBOX ONLY).");
    }

    @Override
    public void onDisable() {
        if (controllerTask != null) {
            controllerTask.cancel();
            controllerTask = null;
        }
        controller.setPluginEnabled(false);
        cleanupOwnedNpcs();
        loadoutByEntity.clear();
        entityScopedHideHead.clear();
        selfHidePlayers.clear();
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent event) {
        Player p = event.getPlayer();
        Location loc = p.getLocation();
        controller.getOrCreateMotion(p.getUniqueId(), loc.getWorld().getName(), loc.getX(), loc.getY(), loc.getZ(), p.isOnGround(), 500L);

        Bukkit.getScheduler().runTaskLater(this, () -> {
            if (!p.isOnline()) return;
            recomputeAllTrackers(p.getUniqueId());
            if (selfHidePlayers.contains(p.getUniqueId())) {
                setSelfHide(p, true);
            }
        }, 10L);
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent event) {
        UUID id = event.getPlayer().getUniqueId();
        controller.onEntityQuit(id);
        loadoutByEntity.remove(id);
        entityScopedHideHead.remove(id);
        selfHidePlayers.remove(id);
    }

    @EventHandler
    public void onRespawn(PlayerRespawnEvent event) {
        Player p = event.getPlayer();
        controller.suppressMotion(p.getUniqueId(), 500L);
        Bukkit.getScheduler().runTaskLater(this, () -> {
            if (p.isOnline()) recomputeAllTrackers(p.getUniqueId());
        }, 5L);
    }

    @EventHandler
    public void onWorldChange(PlayerChangedWorldEvent event) {
        controller.suppressMotion(event.getPlayer().getUniqueId(), 500L);
    }

    @EventHandler
    public void onTeleport(PlayerTeleportEvent event) {
        controller.suppressMotion(event.getPlayer().getUniqueId(), 300L);
        Location to = event.getTo();
        if (to != null) {
            controller.getOrCreateMotion(event.getPlayer().getUniqueId(), to.getWorld().getName(), to.getX(), to.getY(), to.getZ(), event.getPlayer().isOnGround(), 300L);
        }
    }

    private void tickController() {
        for (Player p : Bukkit.getOnlinePlayers()) {
            UUID pid = p.getUniqueId();
            Location loc = p.getLocation();
            boolean[] justLanded = new boolean[1];

            String desiredLoco = controller.stepLocomotionSample(
                    pid,
                    loc.getWorld().getName(),
                    loc.getX(),
                    loc.getY(),
                    loc.getZ(),
                    p.isOnGround(),
                    p.isFlying(),
                    p.isSneaking(),
                    p.isSprinting(),
                    p.getVelocity().getY(),
                    justLanded
            );

            EntityTrackerRegistry reg = EntityTrackerRegistry.registry(pid);
            if (reg == null || reg.trackers().isEmpty()) {
                continue;
            }

            for (EntityTracker tr : reg.trackers()) {
                if (tr.isClosed()) continue;

                boolean[] isNew = new boolean[1];
                AnimationController.ManagedTrackerState st = controller.registerOrGet(tr, pid, isNew);
                if (isNew[0]) {
                    // Register close handler for deterministic pruning
                    tr.handleCloseEvent((closedTr, reason) -> {
                        Bukkit.getScheduler().runTask(this, () -> controller.onTrackerClosed(closedTr));
                    });
                    recomputeVisibility(pid, tr);
                    if (selfHidePlayers.contains(pid)) {
                        tr.hide(BukkitAdapter.adapt(p));
                    }
                }

                AnimationController.TrackerDriver driver = createDriver(tr, st);
                controller.applyTrackerLocomotion(tr, pid, desiredLoco, justLanded[0], isNew[0], driver);
            }
        }

        controller.pruneClosedTrackers(tr -> tr instanceof Tracker t && t.isClosed());
    }

    private AnimationController.TrackerDriver createDriver(EntityTracker tr, AnimationController.ManagedTrackerState st) {
        return new AnimationController.TrackerDriver() {
            @Override
            public boolean isClosed() {
                return tr.isClosed();
            }

            @Override
            public void playLoop(String clip) {
                if (tr.isClosed()) return;
                AnimationModifier mod = "idle".equals(clip)
                        ? AnimationModifier.builder().type(AnimationIterator.Type.LOOP).build()
                        : AnimationModifier.DEFAULT;
                tr.animate(clip, mod);
            }

            @Override
            public void playOneShotOrHold(String clip, boolean holdOnLast, Runnable onComplete) {
                if (tr.isClosed()) return;
                AnimationModifier mod = holdOnLast
                        ? AnimationModifier.builder().type(AnimationIterator.Type.HOLD_ON_LAST).override(true).build()
                        : AnimationModifier.builder().type(AnimationIterator.Type.PLAY_ONCE).override(true).build();

                long trGen = st.trackerGeneration;
                long playGen = st.playbackGeneration;

                tr.animate(clip, mod, () -> {
                    String rawThread = Thread.currentThread().getName();
                    controller.recordRawCallbackThread(rawThread);
                    // Marshal callback to Bukkit main thread safely
                    Bukkit.getScheduler().runTask(AshenR5SandboxHarness.this, () -> {
                        controller.handleMainThreadCallback(tr, trGen, playGen, clip, rawThread);
                    });
                });
            }

            @Override
            public void stopClip(String clip) {
                if (!tr.isClosed()) {
                    tr.stopAnimation(b -> true, clip);
                }
            }
        };
    }

    @Override
    public boolean onCommand(CommandSender sender, Command command, String label, String[] args) {
        String name = command.getName().toLowerCase(Locale.ROOT);
        switch (name) {
            case "r5perf": return handlePerf(sender);
            case "r5cam": return handleCam(sender, args);
            case "r5armor": return handleArmor(sender, args);
            case "r5state": return handleState(sender, args);
            case "r5npc": return handleNpc(sender, args);
            case "r5anim": return handleAnim(sender, args);
            case "r5exec": return handleExec(sender, args);
            case "r5slot": return handleSlot(sender, args);
            case "r5clear": return handleClear(sender);
            case "r5stress": return handleStress(sender, args);
            default: return false;
        }
    }

    private boolean handleExec(CommandSender sender, String[] args) {
        if (args.length < 2) return true;
        Player p = Bukkit.getPlayerExact(args[0]);
        if (p == null) { sender.sendMessage("[R5EXEC] Player not found: " + args[0]); return true; }
        String cmdLine = String.join(" ", Arrays.copyOfRange(args, 1, args.length));
        boolean ok = p.performCommand(cmdLine);
        sender.sendMessage("[R5EXEC] " + p.getName() + " /" + cmdLine + " -> " + ok);
        return true;
    }

    private boolean handleSlot(CommandSender sender, String[] args) {
        if (args.length < 2) return true;
        Player p = Bukkit.getPlayerExact(args[0]);
        if (p != null) {
            int slot = Math.max(0, Math.min(8, Integer.parseInt(args[1])));
            p.getInventory().setHeldItemSlot(slot);
            sender.sendMessage("[R5SLOT] " + p.getName() + " slot=" + slot);
        }
        return true;
    }

    private boolean handleNpc(CommandSender sender, String[] args) {
        if (args.length < 1) {
            sender.sendMessage("Usage: /r5npc <spawn|spawn_unowned|spawn_vanilla|remove|remove_unowned|list>");
            return true;
        }
        String sub = args[0].toLowerCase(Locale.ROOT);
        if (sub.equals("list")) {
            sender.sendMessage("[R5NPC] owned=" + ownedRegistry.snapshotTags() + " unowned=" + unownedNpcRegistry);
            return true;
        }
        if (sub.equals("remove") && args.length >= 2) {
            String tag = args[1].toLowerCase(Locale.ROOT);
            OwnedResourceRegistry.OwnedEntityRecord rec = ownedRegistry.unregisterNpc(tag);
            if (rec != null) {
                destroyEntityAndTracker(rec.uuid());
                sender.sendMessage("[R5NPC] removed owned " + tag + " -> " + rec.uuid());
            } else {
                sender.sendMessage("[R5NPC] tag not found in owned registry: " + tag);
            }
            return true;
        }
        if (sub.equals("remove_unowned") && args.length >= 2) {
            String tag = args[1].toLowerCase(Locale.ROOT);
            UUID uid = unownedNpcRegistry.remove(tag);
            if (uid != null) {
                destroyEntityAndTracker(uid);
                sender.sendMessage("[R5NPC] removed unowned " + tag + " -> " + uid);
            }
            return true;
        }
        if ((sub.equals("spawn") || sub.equals("spawn_unowned")) && args.length >= 3) {
            String tag = args[1].toLowerCase(Locale.ROOT);
            String modelName = args[2];
            Optional<ModelRenderer> mr = BetterModel.model(modelName);
            if (mr.isEmpty()) {
                sender.sendMessage("[R5NPC] Model not found: " + modelName);
                return true;
            }
            Location loc = parseLocation(args, 3);
            Villager v = (Villager) loc.getWorld().spawnEntity(loc, EntityType.VILLAGER);
            v.setAI(false);
            v.setSilent(true);
            v.setInvulnerable(true);
            v.setRotation(loc.getYaw(), 0f);
            EntityTracker tr = mr.get().create(BukkitAdapter.adapt(v));

            if (sub.equals("spawn")) {
                ownedRegistry.registerNpc(tag, v.getUniqueId(), modelName, System.nanoTime());
                loadoutByEntity.put(v.getUniqueId(), new EquipmentLoadout());
                recomputeVisibility(v.getUniqueId(), tr);
                sender.sendMessage("[R5NPC] spawned OWNED tag=" + tag + " uuid=" + v.getUniqueId());
            } else {
                unownedNpcRegistry.put(tag, v.getUniqueId());
                sender.sendMessage("[R5NPC] spawned UNOWNED tag=" + tag + " uuid=" + v.getUniqueId());
            }
            return true;
        }
        if (sub.equals("spawn_vanilla") && args.length >= 2) {
            String tag = args[1].toLowerCase(Locale.ROOT);
            Location loc = parseLocation(args, 2);
            Villager v = (Villager) loc.getWorld().spawnEntity(loc, EntityType.VILLAGER);
            v.setAI(false);
            v.setSilent(true);
            v.setInvulnerable(true);
            v.setRotation(loc.getYaw(), 0f);
            unownedNpcRegistry.put(tag, v.getUniqueId());
            sender.sendMessage("[R5NPC] spawned VANILLA tag=" + tag + " uuid=" + v.getUniqueId());
            return true;
        }
        return true;
    }

    private Location parseLocation(String[] args, int startIdx) {
        World w = Bukkit.getWorlds().get(0);
        if (args.length >= startIdx + 4) {
            return new Location(w, Double.parseDouble(args[startIdx]), Double.parseDouble(args[startIdx + 1]), Double.parseDouble(args[startIdx + 2]), Float.parseFloat(args[startIdx + 3]), 0f);
        }
        Player p = Bukkit.getOnlinePlayers().stream().findFirst().orElse(null);
        return p != null ? p.getLocation() : new Location(w, 0.5, -60, 8.5, 180f, 0f);
    }

    private void destroyEntityAndTracker(UUID uuid) {
        EntityTrackerRegistry reg = EntityTrackerRegistry.registry(uuid);
        if (reg != null) {
            for (EntityTracker tr : new ArrayList<>(reg.trackers())) {
                controller.onTrackerClosed(tr);
            }
            reg.close(Tracker.CloseReason.REMOVE);
        }
        Entity ent = Bukkit.getEntity(uuid);
        if (ent != null) ent.remove();
        loadoutByEntity.remove(uuid);
        entityScopedHideHead.remove(uuid);
    }

    private int cleanupOwnedNpcs() {
        return ownedRegistry.clearOwnedOnly(rec -> destroyEntityAndTracker(rec.uuid()));
    }

    /**
     * Strict Scoped Cleanup (R543-AUDIT-03).
     * Cleans ONLY registered owned NPCs.
     * NEVER sweeps global EntityTrackerRegistry.registries().
     */
    private boolean handleClear(CommandSender sender) {
        int ownedBefore = ownedRegistry.ownedCount();
        int closed = cleanupOwnedNpcs();
        int unownedPreserved = unownedNpcRegistry.size();
        String msg = "[R5CLEAR] strictlyScopedOwnedRemoved=" + closed + " (was " + ownedBefore + ") unownedTrackersPreserved=" + unownedPreserved;
        getLogger().info(msg);
        sender.sendMessage(msg);
        return true;
    }

    private boolean handlePerf(CommandSender sender) {
        double[] tps = Bukkit.getTPS();
        double mspt = Bukkit.getAverageTickTime();
        Runtime rt = Runtime.getRuntime();
        long usedMb = (rt.totalMemory() - rt.freeMemory()) / (1024 * 1024);
        long maxMb = rt.maxMemory() / (1024 * 1024);
        int registries = EntityTrackerRegistry.registries().size();
        int trackers = 0, displayBones = 0;
        for (EntityTrackerRegistry reg : EntityTrackerRegistry.registries()) {
            trackers += reg.trackers().size();
            for (EntityTracker tr : reg.trackers()) displayBones += tr.bones().size();
        }
        int entities = 0;
        for (World w : Bukkit.getWorlds()) entities += w.getEntities().size();

        AnimationController.CallbackTelemetry telem = controller.telemetry();
        String msg = String.format(Locale.US,
                "[R5PERF] TPS=%.2f,%.2f,%.2f | MSPT=%.2fms | Heap=%d/%dMB | Registries=%d | Trackers=%d | Bones=%d | WorldEntities=%d | OwnedNpcs=%d | CB_exec=%d | CB_staleRej=%d | CB_threads=%s",
                tps[0], tps[1], tps[2], mspt, usedMb, maxMb, registries, trackers, displayBones, entities,
                ownedRegistry.ownedCount(), telem.mainThreadCallbacksExecuted, telem.staleCallbacksRejected, telem.observedCallbackThreads);
        getLogger().info(msg);
        sender.sendMessage(msg);
        return true;
    }

    private UUID resolveTargetEntityUuid(CommandSender sender, String[] args, int idx) {
        if (args.length > idx) {
            String spec = args[idx];
            if (spec.toLowerCase(Locale.ROOT).startsWith("npc:")) {
                String tag = spec.substring(4).toLowerCase(Locale.ROOT);
                UUID owned = ownedRegistry.getNpcUuid(tag);
                if (owned != null) return owned;
                return unownedNpcRegistry.get(tag);
            }
            Player p = Bukkit.getPlayerExact(spec);
            if (p != null) return p.getUniqueId();
            try { return UUID.fromString(spec); } catch (IllegalArgumentException ignored) {}
            return null;
        }
        if (sender instanceof Player p) return p.getUniqueId();
        Player first = Bukkit.getOnlinePlayers().stream().findFirst().orElse(null);
        return first != null ? first.getUniqueId() : null;
    }

    private boolean handleCam(CommandSender sender, String[] args) {
        if (args.length < 1) {
            sender.sendMessage("Usage: /r5cam <selfhide|hidehead|status> [on|off] [player|npc:<tag>]");
            return true;
        }
        String mode = args[0].toLowerCase(Locale.ROOT);
        UUID targetId = resolveTargetEntityUuid(sender, args, mode.equals("status") ? 1 : 2);
        if (targetId == null) {
            sender.sendMessage("[R5CAM] No target entity found.");
            return true;
        }
        if (mode.equals("status")) {
            EntityTrackerRegistry reg = EntityTrackerRegistry.registry(targetId);
            int cnt = reg == null ? 0 : reg.trackers().size();
            sender.sendMessage("[R5CAM] entity=" + targetId + " trackers=" + cnt + " selfHide=" + selfHidePlayers.contains(targetId) + " hideHead=" + entityScopedHideHead.contains(targetId));
            return true;
        }
        boolean enable = args.length < 2 || args[1].equalsIgnoreCase("on") || args[1].equalsIgnoreCase("true");
        if (mode.equals("selfhide")) {
            Player tp = Bukkit.getPlayer(targetId);
            if (tp == null) { sender.sendMessage("[R5CAM] selfhide requires online Player."); return true; }
            if (enable) selfHidePlayers.add(targetId); else selfHidePlayers.remove(targetId);
            int updated = setSelfHide(tp, enable);
            String msg = "[R5CAM] selfhide=" + enable + " updatedTrackers=" + updated + " player=" + tp.getName();
            getLogger().info(msg);
            sender.sendMessage(msg);
            return true;
        }
        if (mode.equals("hidehead")) {
            if (enable) entityScopedHideHead.add(targetId); else entityScopedHideHead.remove(targetId);
            int updated = recomputeAllTrackers(targetId);
            EquipmentLoadout loadout = loadoutByEntity.getOrDefault(targetId, defaultLoadout);
            String msg = "[R5CAM] hidehead=" + enable + " recomputedTrackers=" + updated + " equippedPreserved=" + loadout.activePieces();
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
            sender.sendMessage("Usage: /r5armor <init|equip|unequip|status> [piece|all] [player|npc:<tag>]");
            return true;
        }
        String sub = args[0].toLowerCase(Locale.ROOT);
        UUID targetId = resolveTargetEntityUuid(sender, args, (sub.equals("init") || sub.equals("status")) ? 1 : 2);
        if (targetId == null) {
            sender.sendMessage("[R5ARMOR] Target entity not found.");
            return true;
        }
        EquipmentLoadout loadout = loadoutByEntity.computeIfAbsent(targetId, k -> new EquipmentLoadout());

        if (sub.equals("init")) {
            loadout.clear();
            int n = recomputeAllTrackers(targetId);
            sender.sendMessage("[R5ARMOR] Initialized bare state (strict UUID=" + targetId + ") trackers=" + n);
            return true;
        }
        if (sub.equals("status")) {
            sender.sendMessage("[R5ARMOR] entity=" + targetId + " equipped=" + loadout.activePieces() + " hideHead=" + entityScopedHideHead.contains(targetId));
            return true;
        }
        String piece = args.length > 1 ? args[1].toLowerCase(Locale.ROOT) : "all";
        boolean ok = false;
        if (sub.equals("equip")) {
            ok = loadout.equip(piece);
        } else if (sub.equals("unequip")) {
            ok = loadout.unequip(piece);
        }
        int updated = recomputeAllTrackers(targetId);
        String msg = "[R5ARMOR] entity=" + targetId + " " + sub + " " + piece + " (ok=" + ok + ") -> equipped=" + loadout.activePieces() + " trackers=" + updated;
        getLogger().info(msg);
        sender.sendMessage(msg);
        return true;
    }

    private int recomputeAllTrackers(UUID targetId) {
        EntityTrackerRegistry reg = EntityTrackerRegistry.registry(targetId);
        if (reg == null) return 0;
        int n = 0;
        for (EntityTracker tr : reg.trackers()) {
            if (!tr.isClosed()) {
                recomputeVisibility(targetId, tr);
                n++;
            }
        }
        return n;
    }

    private void recomputeVisibility(UUID targetId, EntityTracker tr) {
        EquipmentLoadout loadout = loadoutByEntity.getOrDefault(targetId, defaultLoadout);
        boolean hideHead = entityScopedHideHead.contains(targetId);
        VisibilityComposer.VisibilityPlan plan = VisibilityComposer.compose(loadout, hideHead);

        for (Map.Entry<String, Boolean> e : plan.exactBones().entrySet()) {
            tr.update(e.getValue() ? TrackerUpdateAction.TogglePart.TRUE : TrackerUpdateAction.TogglePart.FALSE, BonePredicate.name(e.getKey()));
        }
        for (Map.Entry<String, Boolean> e : plan.subtreeBones().entrySet()) {
            tr.update(e.getValue() ? TrackerUpdateAction.TogglePart.TRUE : TrackerUpdateAction.TogglePart.FALSE, BonePredicate.name(e.getKey()).withChildren());
        }
    }

    private boolean handleAnim(CommandSender sender, String[] args) {
        if (args.length < 1) {
            sender.sendMessage("Usage: /r5anim <play <clip> [durMs]|stop|status> [player]");
            return true;
        }
        String sub = args[0].toLowerCase(Locale.ROOT);
        Player p = args.length > (sub.equals("play") ? 3 : 1)
                ? Bukkit.getPlayerExact(args[sub.equals("play") ? 3 : 1])
                : Bukkit.getOnlinePlayers().stream().findFirst().orElse(null);
        if (p == null) { sender.sendMessage("[R5ANIM] Player not found."); return true; }
        EntityTrackerRegistry reg = EntityTrackerRegistry.registry(p.getUniqueId());
        if (reg == null || reg.trackers().isEmpty()) { sender.sendMessage("[R5ANIM] No active tracker."); return true; }

        if (sub.equals("play") && args.length >= 2) {
            String clip = args[1].toLowerCase(Locale.ROOT);
            long durMs = 0L;
            if (args.length >= 3) {
                try { durMs = Long.parseLong(args[2]); } catch (NumberFormatException ignored) {}
            }
            if ("defeat".equals(clip) && durMs == 0L) durMs = 0L;
            else if (durMs == 0L) durMs = 900L;

            boolean holdOnLast = "defeat".equals(clip);
            int accepted = 0;
            for (EntityTracker tr : reg.trackers()) {
                if (tr.isClosed()) continue;
                AnimationController.ManagedTrackerState st = controller.registerOrGet(tr, p.getUniqueId(), null);
                AnimationController.TrackerDriver driver = createDriver(tr, st);
                if (controller.requestOverride(tr, p.getUniqueId(), clip, durMs, holdOnLast, driver)) {
                    accepted++;
                }
            }
            sender.sendMessage("[R5ANIM] request clip=" + clip + " durMs=" + durMs + " acceptedTrackers=" + accepted + " prio=" + AnimationController.priorityOf(clip));
            return true;
        }
        if (sub.equals("stop")) {
            int stopped = 0;
            for (EntityTracker tr : reg.trackers()) {
                if (tr.isClosed()) continue;
                AnimationController.TrackerDriver driver = createDriver(tr, controller.getState(tr));
                if (controller.stopOverride(tr, driver)) {
                    stopped++;
                }
            }
            sender.sendMessage("[R5ANIM] stopped override on " + p.getName() + " trackers=" + stopped);
            return true;
        }
        return handleState(sender, new String[]{p.getName()});
    }

    private boolean handleState(CommandSender sender, String[] args) {
        UUID uid = resolveTargetEntityUuid(sender, args, 0);
        if (uid == null) { sender.sendMessage("[R5STATE] Entity not found."); return true; }
        Player p = Bukkit.getPlayer(uid);
        EntityTrackerRegistry reg = EntityTrackerRegistry.registry(uid);
        List<String> trInfo = new ArrayList<>();
        String acceptedRunning = "none";
        String controllerState = "unknown";
        String overrideState = "none";

        if (reg != null) {
            PlatformPlayer pp = p != null ? BukkitAdapter.adapt(p) : null;
            for (EntityTracker tr : reg.trackers()) {
                AnimationController.ManagedTrackerState st = controller.getState(tr);
                if (st != null) {
                    controllerState = st.activeLocoClip;
                    overrideState = String.valueOf(st.overrideClip);
                }
                RenderedBone armR = tr.bone("arm_r");
                RunningAnimation ra = armR != null ? armR.runningAnimation() : null;
                if (ra != null) acceptedRunning = ra.name() + "(" + ra.type() + ")";
                trInfo.add(tr.name() + "(closed=" + tr.isClosed() + ",hide=" + (pp != null && tr.isHide(pp)) + ",arm=" + acceptedRunning + ")");
            }
        }
        EquipmentLoadout loadout = loadoutByEntity.getOrDefault(uid, defaultLoadout);
        if (p != null) {
            Location loc = p.getLocation();
            String msg = String.format(Locale.US,
                    "[R5STATE] %s pos=(%.2f,%.2f,%.2f) sprint=%s sneak=%s onGround=%s vy=%.2f ctrl=%s override=%s bmRunning=%s equipped=%s trackers=%s",
                    p.getName(), loc.getX(), loc.getY(), loc.getZ(),
                    p.isSprinting(), p.isSneaking(), p.isOnGround(), p.getVelocity().getY(),
                    controllerState, overrideState, acceptedRunning, loadout.activePieces(), trInfo);
            sender.sendMessage(msg);
        } else {
            sender.sendMessage("[R5STATE] entity=" + uid + " owned=" + ownedRegistry.isOwned(uid) + " equipped=" + loadout.activePieces() + " trackers=" + trInfo);
        }
        return true;
    }

    private boolean handleStress(CommandSender sender, String[] args) {
        int cycles = 100;
        if (args.length >= 1) {
            try { cycles = Math.max(1, Math.min(1000, Integer.parseInt(args[0]))); } catch (NumberFormatException ignored) {}
        }
        Optional<ModelRenderer> mr = BetterModel.model("human_male_r542");
        if (mr.isEmpty()) {
            sender.sendMessage("[R5STRESS] Model human_male_r542 not found.");
            return true;
        }
        World w = Bukkit.getWorlds().get(0);
        Location loc = new Location(w, 0.5, -60, 15.5);
        Villager dummy = (Villager) w.spawnEntity(loc, EntityType.VILLAGER);
        dummy.setAI(false);
        dummy.setSilent(true);
        dummy.setInvulnerable(true);

        long start = System.nanoTime();
        int successfulCycles = 0;
        for (int i = 0; i < cycles; i++) {
            EntityTracker tr = mr.get().create(BukkitAdapter.adapt(dummy));
            controller.registerOrGet(tr, dummy.getUniqueId(), null);
            tr.animate("walk");
            tr.animate("rpg_skill");
            tr.stopAnimation(b -> true, "rpg_skill");
            tr.close();
            controller.onTrackerClosed(tr);
            successfulCycles++;
        }
        dummy.remove();
        long durMs = (System.nanoTime() - start) / 1_000_000L;
        String msg = String.format(Locale.US, "[R5STRESS] Completed %d/%d rapid create/animate/close cycles in %dms (avg %.2fms/cycle). TrackedRemaining=%d",
                successfulCycles, cycles, durMs, (double) durMs / cycles, controller.trackedCount());
        getLogger().info(msg);
        sender.sendMessage(msg);
        return true;
    }
}
