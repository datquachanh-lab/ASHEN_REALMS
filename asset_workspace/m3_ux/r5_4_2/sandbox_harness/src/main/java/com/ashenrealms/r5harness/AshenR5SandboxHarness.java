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
 * Isolated R5.4.2 Sandbox Verification Harness (v1.1.0-R5.4.2).
 * Implements:
 * - Strict UUID tracker ownership isolation (R542-TECH-001)
 * - Deterministic locomotion state machine (R542-TECH-003/004)
 * - Priority/interruption arbitration policy (R542-TECH-005)
 * - Separated camera vs equipment visibility rules (R542-TECH-006)
 * - Hardened lifecycle & scoped cleanup (R542-TECH-008/009)
 */
public final class AshenR5SandboxHarness extends JavaPlugin implements CommandExecutor, Listener {

    private static final Map<String, Integer> CLIP_PRIORITY = Map.ofEntries(
            Map.entry("defeat", 1),
            Map.entry("rpg_skill", 2),
            Map.entry("dash", 3),
            Map.entry("equip_interact", 4),
            Map.entry("landing", 5),
            Map.entry("turn", 5),
            Map.entry("jump", 6),
            Map.entry("fall", 6),
            Map.entry("sneak", 7),
            Map.entry("run", 8),
            Map.entry("walk", 9),
            Map.entry("idle", 10)
    );

    private final Map<UUID, Set<String>> equippedByEntity = new HashMap<>();
    private final Set<UUID> hideHeadByEntity = new HashSet<>();
    private final Set<UUID> selfHidePlayers = new HashSet<>();
    private final Map<String, UUID> registeredNpcs = new LinkedHashMap<>();

    private final Map<UUID, MotionSnapshot> motionByPlayer = new HashMap<>();
    private final Map<Integer, TrackerAnimState> trackerStates = new HashMap<>();
    private BukkitTask controllerTask;

    private static final class MotionSnapshot {
        World world;
        double x, y, z;
        boolean prevOnGround = true;
        long suppressUntilMs = 0L;
        int idleHysteresis = 0;
        String currentLoco = "idle";
    }

    private static final class TrackerAnimState {
        UUID ownerId;
        String activeLocoClip = "";
        String overrideClip = null;
        int overridePriority = 99;
        long overrideExpiresAtMs = 0L;
    }

    @Override
    public void onEnable() {
        for (String cmd : List.of("r5cam", "r5armor", "r5perf", "r5exec", "r5slot", "r5clear", "r5state", "r5npc", "r5anim")) {
            Objects.requireNonNull(getCommand(cmd)).setExecutor(this);
        }
        Bukkit.getPluginManager().registerEvents(this, this);
        controllerTask = Bukkit.getScheduler().runTaskTimer(this, this::tickController, 2L, 2L);
        getLogger().info("AshenR5SandboxHarness v1.1.0-R5.4.2 enabled (ISOLATED SANDBOX ONLY).");
    }

    @Override
    public void onDisable() {
        if (controllerTask != null) {
            controllerTask.cancel();
            controllerTask = null;
        }
        cleanupRegisteredNpcs();
        motionByPlayer.clear();
        trackerStates.clear();
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent event) {
        Player p = event.getPlayer();
        MotionSnapshot ms = new MotionSnapshot();
        Location loc = p.getLocation();
        ms.world = loc.getWorld();
        ms.x = loc.getX();
        ms.y = loc.getY();
        ms.z = loc.getZ();
        ms.prevOnGround = p.isOnGround();
        ms.suppressUntilMs = System.currentTimeMillis() + 500L;
        motionByPlayer.put(p.getUniqueId(), ms);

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
        motionByPlayer.remove(id);
        trackerStates.entrySet().removeIf(e -> id.equals(e.getValue().ownerId));
    }

    @EventHandler
    public void onRespawn(PlayerRespawnEvent event) {
        Player p = event.getPlayer();
        suppressMotion(p, 500L);
        Bukkit.getScheduler().runTaskLater(this, () -> {
            if (p.isOnline()) recomputeAllTrackers(p.getUniqueId());
        }, 5L);
    }

    @EventHandler
    public void onWorldChange(PlayerChangedWorldEvent event) {
        suppressMotion(event.getPlayer(), 500L);
    }

    @EventHandler
    public void onTeleport(PlayerTeleportEvent event) {
        suppressMotion(event.getPlayer(), 300L);
        Location to = event.getTo();
        if (to != null) {
            MotionSnapshot ms = motionByPlayer.computeIfAbsent(event.getPlayer().getUniqueId(), k -> new MotionSnapshot());
            ms.world = to.getWorld();
            ms.x = to.getX();
            ms.y = to.getY();
            ms.z = to.getZ();
        }
    }

    private void suppressMotion(Player p, long msDuration) {
        MotionSnapshot ms = motionByPlayer.computeIfAbsent(p.getUniqueId(), k -> new MotionSnapshot());
        ms.suppressUntilMs = System.currentTimeMillis() + msDuration;
        ms.idleHysteresis = 0;
    }

    private void tickController() {
        long now = System.currentTimeMillis();
        Set<Integer> activeTrackerIds = new HashSet<>();

        for (Player p : Bukkit.getOnlinePlayers()) {
            UUID pid = p.getUniqueId();
            MotionSnapshot ms = motionByPlayer.computeIfAbsent(pid, k -> new MotionSnapshot());
            Location loc = p.getLocation();

            double horizDist = 0.0;
            if (ms.world != null && ms.world.equals(loc.getWorld())) {
                horizDist = Math.hypot(loc.getX() - ms.x, loc.getZ() - ms.z);
            }
            boolean onGround = p.isOnGround();
            boolean worldJumpOrTp = (ms.world == null || !ms.world.equals(loc.getWorld()) || now < ms.suppressUntilMs);
            ms.world = loc.getWorld();
            ms.x = loc.getX();
            ms.y = loc.getY();
            ms.z = loc.getZ();

            EntityTrackerRegistry reg = EntityTrackerRegistry.registry(pid);
            if (reg == null || reg.trackers().isEmpty()) {
                ms.prevOnGround = onGround;
                continue;
            }

            // Detect ground-landing transition for LANDING one-shot trigger
            boolean justLanded = !worldJumpOrTp && !ms.prevOnGround && onGround && !p.isFlying();
            ms.prevOnGround = onGround;

            String desiredLoco;
            if (worldJumpOrTp) {
                desiredLoco = "idle";
            } else if (!onGround && !p.isFlying()) {
                desiredLoco = p.getVelocity().getY() > 0.04 ? "jump" : "fall";
                ms.idleHysteresis = 0;
            } else if (p.isSneaking()) {
                desiredLoco = "sneak";
                ms.idleHysteresis = 0;
            } else if (horizDist > 0.035) {
                desiredLoco = p.isSprinting() ? "run" : "walk";
                ms.idleHysteresis = 2;
            } else if (ms.idleHysteresis > 0 && ("walk".equals(ms.currentLoco) || "run".equals(ms.currentLoco))) {
                ms.idleHysteresis--;
                desiredLoco = ms.currentLoco;
            } else {
                desiredLoco = "idle";
            }
            ms.currentLoco = desiredLoco;

            for (EntityTracker tr : reg.trackers()) {
                int tid = System.identityHashCode(tr);
                activeTrackerIds.add(tid);
                boolean isNewTracker = !trackerStates.containsKey(tid);
                TrackerAnimState st = trackerStates.computeIfAbsent(tid, k -> new TrackerAnimState());
                st.ownerId = pid;

                if (isNewTracker) {
                    recomputeVisibility(pid, tr);
                    if (selfHidePlayers.contains(pid)) {
                        tr.hide(BukkitAdapter.adapt(p));
                    }
                }

                // Trigger landing one-shot if nothing higher than landing (priority 5) is active
                if (justLanded && (st.overrideClip == null || st.overridePriority > 5)) {
                    playOverrideClip(tr, st, "landing", 5, 450L, AnimationModifier.DEFAULT_WITH_PLAY_ONCE);
                }

                // Check expired override (not defeat which is held until stopped)
                if (st.overrideClip != null && st.overrideExpiresAtMs > 0 && now >= st.overrideExpiresAtMs) {
                    String expired = st.overrideClip;
                    st.overrideClip = null;
                    st.overridePriority = 99;
                    st.overrideExpiresAtMs = 0L;
                    if (!"defeat".equals(expired)) {
                        tr.stopAnimation(b -> true, expired);
                    }
                    // Force restoration of live locomotion clip
                    st.activeLocoClip = "";
                }

                // Respect higher-priority override! Never cancel an active higher-priority animation.
                int desiredPrio = CLIP_PRIORITY.getOrDefault(desiredLoco, 10);
                if (st.overrideClip != null && st.overridePriority <= desiredPrio) {
                    continue;
                }

                if (!desiredLoco.equals(st.activeLocoClip) || isNewTracker) {
                    String prevClip = st.activeLocoClip;
                    if (!prevClip.isEmpty() && !"idle".equals(prevClip)) {
                        tr.stopAnimation(b -> true, prevClip);
                    }
                    st.activeLocoClip = desiredLoco;
                    if ("idle".equals(desiredLoco)) {
                        tr.animate("idle", AnimationModifier.builder().type(AnimationIterator.Type.LOOP).build());
                    } else {
                        tr.animate(desiredLoco);
                    }
                }
            }
        }

        // Prune stale tracker states whose owner logged off or tracker was closed
        trackerStates.entrySet().removeIf(e -> {
            Player op = Bukkit.getPlayer(e.getValue().ownerId);
            return op == null || !op.isOnline();
        });
    }

    private void playOverrideClip(EntityTracker tr, TrackerAnimState st, String clip, int prio, long durationMs, AnimationModifier mod) {
        if (st.overrideClip != null && !st.overrideClip.equals(clip)) {
            tr.stopAnimation(b -> true, st.overrideClip);
        }
        if (!st.activeLocoClip.isEmpty() && !"idle".equals(st.activeLocoClip)) {
            tr.stopAnimation(b -> true, st.activeLocoClip);
            st.activeLocoClip = "";
        }
        st.overrideClip = clip;
        st.overridePriority = prio;
        st.overrideExpiresAtMs = durationMs > 0 ? System.currentTimeMillis() + durationMs : 0L;

        tr.animate(clip, mod, () -> {
            if (clip.equals(st.overrideClip) && !"defeat".equals(clip)) {
                st.overrideClip = null;
                st.overridePriority = 99;
                st.overrideExpiresAtMs = 0L;
                st.activeLocoClip = "";
            }
        });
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
            sender.sendMessage("Usage: /r5npc <spawn <tag> <model> [x y z yaw]|remove <tag>|list>");
            return true;
        }
        String sub = args[0].toLowerCase(Locale.ROOT);
        if (sub.equals("list")) {
            sender.sendMessage("[R5NPC] registered=" + registeredNpcs);
            return true;
        }
        if (sub.equals("remove") && args.length >= 2) {
            UUID uid = registeredNpcs.remove(args[1].toLowerCase(Locale.ROOT));
            if (uid != null) {
                EntityTrackerRegistry reg = EntityTrackerRegistry.registry(uid);
                if (reg != null) reg.close(Tracker.CloseReason.REMOVE);
                Entity ent = Bukkit.getEntity(uid);
                if (ent != null) ent.remove();
                equippedByEntity.remove(uid);
                hideHeadByEntity.remove(uid);
            }
            sender.sendMessage("[R5NPC] removed " + args[1] + " -> " + uid);
            return true;
        }
        if (sub.equals("spawn") && args.length >= 3) {
            String tag = args[1].toLowerCase(Locale.ROOT);
            String modelName = args[2];
            World w = Bukkit.getWorlds().get(0);
            Location loc;
            if (args.length >= 7) {
                loc = new Location(w, Double.parseDouble(args[3]), Double.parseDouble(args[4]), Double.parseDouble(args[5]), Float.parseFloat(args[6]), 0f);
            } else {
                Player refP = Bukkit.getOnlinePlayers().stream().findFirst().orElse(null);
                loc = refP != null ? refP.getLocation() : new Location(w, 0.5, -60, 8.5, 180f, 0f);
            }
            Optional<ModelRenderer> mr = BetterModel.model(modelName);
            if (mr.isEmpty()) {
                sender.sendMessage("[R5NPC] Model not found: " + modelName);
                return true;
            }
            // Replace existing tag cleanly if present
            UUID old = registeredNpcs.remove(tag);
            if (old != null) {
                EntityTrackerRegistry or = EntityTrackerRegistry.registry(old);
                if (or != null) or.close(Tracker.CloseReason.REMOVE);
                Entity oe = Bukkit.getEntity(old);
                if (oe != null) oe.remove();
            }
            Villager v = (Villager) w.spawnEntity(loc, EntityType.VILLAGER);
            v.setAI(false);
            v.setSilent(true);
            v.setInvulnerable(true);
            v.setRotation(loc.getYaw(), 0f);
            EntityTracker tr = mr.get().create(BukkitAdapter.adapt(v));
            registeredNpcs.put(tag, v.getUniqueId());
            equippedByEntity.put(v.getUniqueId(), new LinkedHashSet<>());
            recomputeVisibility(v.getUniqueId(), tr);
            sender.sendMessage("[R5NPC] spawned tag=" + tag + " model=" + modelName + " uuid=" + v.getUniqueId());
            return true;
        }
        return true;
    }

    private int cleanupRegisteredNpcs() {
        int closed = 0;
        for (UUID uid : new ArrayList<>(registeredNpcs.values())) {
            EntityTrackerRegistry reg = EntityTrackerRegistry.registry(uid);
            if (reg != null) {
                reg.close(Tracker.CloseReason.REMOVE);
                closed++;
            }
            Entity ent = Bukkit.getEntity(uid);
            if (ent != null) ent.remove();
            equippedByEntity.remove(uid);
            hideHeadByEntity.remove(uid);
        }
        registeredNpcs.clear();
        return closed;
    }

    private boolean handleClear(CommandSender sender) {
        int closed = cleanupRegisteredNpcs();
        // Scoped cleanup: only close orphaned non-player BetterModel registries created during testing
        int extraClosed = 0;
        for (EntityTrackerRegistry reg : new ArrayList<>(EntityTrackerRegistry.registries())) {
            if (Bukkit.getPlayer(reg.uuid()) == null) {
                reg.close(Tracker.CloseReason.REMOVE);
                Entity ent = Bukkit.getEntity(reg.uuid());
                if (ent != null && ent.getType() == EntityType.VILLAGER && ent.isInvulnerable() && !ent.isCustomNameVisible()) {
                    ent.remove();
                }
                extraClosed++;
            }
        }
        sender.sendMessage("[R5CLEAR] scopedNpcsRemoved=" + closed + " orphanedTestTrackersClosed=" + extraClosed);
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
        String msg = String.format(Locale.US,
                "[R5PERF] TPS=%.2f,%.2f,%.2f | MSPT=%.2fms | Heap=%d/%dMB | Registries=%d | Trackers=%d | Bones=%d | WorldEntities=%d",
                tps[0], tps[1], tps[2], mspt, usedMb, maxMb, registries, trackers, displayBones, entities);
        getLogger().info(msg);
        sender.sendMessage(msg);
        return true;
    }

    private UUID resolveTargetEntityUuid(CommandSender sender, String[] args, int idx) {
        if (args.length > idx) {
            String spec = args[idx];
            if (spec.toLowerCase(Locale.ROOT).startsWith("npc:")) {
                return registeredNpcs.get(spec.substring(4).toLowerCase(Locale.ROOT));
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
            sender.sendMessage("[R5CAM] entity=" + targetId + " trackers=" + cnt + " selfHide=" + selfHidePlayers.contains(targetId) + " hideHead=" + hideHeadByEntity.contains(targetId));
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
            if (enable) hideHeadByEntity.add(targetId); else hideHeadByEntity.remove(targetId);
            int updated = recomputeAllTrackers(targetId);
            String msg = "[R5CAM] hidehead=" + enable + " recomputedTrackers=" + updated + " equippedPreserved=" + equippedByEntity.getOrDefault(targetId, Collections.emptySet());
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
        Set<String> eq = equippedByEntity.computeIfAbsent(targetId, k -> new LinkedHashSet<>());
        if (sub.equals("init")) {
            eq.clear();
            int n = recomputeAllTrackers(targetId);
            sender.sendMessage("[R5ARMOR] Initialized bare state (strict UUID=" + targetId + ") trackers=" + n);
            return true;
        }
        if (sub.equals("status")) {
            sender.sendMessage("[R5ARMOR] entity=" + targetId + " equipped=" + eq + " hideHead=" + hideHeadByEntity.contains(targetId));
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
        int updated = recomputeAllTrackers(targetId);
        String msg = "[R5ARMOR] entity=" + targetId + " " + sub + " " + piece + " -> equipped=" + eq + " trackers=" + updated;
        getLogger().info(msg);
        sender.sendMessage(msg);
        return true;
    }

    private int recomputeAllTrackers(UUID targetId) {
        EntityTrackerRegistry reg = EntityTrackerRegistry.registry(targetId);
        if (reg == null) return 0;
        int n = 0;
        for (EntityTracker tr : reg.trackers()) {
            recomputeVisibility(targetId, tr);
            n++;
        }
        return n;
    }

    /**
     * Strict separated state recomputation (R542-TECH-001 & R542-TECH-006):
     * Targets ONLY `tr` belonging to explicit `targetId`, combining EQUIPMENT_STATE + CAMERA_HIDE_HEAD_STATE.
     */
    private void recomputeVisibility(UUID targetId, EntityTracker tr) {
        Set<String> eq = equippedByEntity.getOrDefault(targetId, Collections.emptySet());
        boolean hideHead = hideHeadByEntity.contains(targetId);
        boolean hasT1 = eq.contains("helmet_t1");
        boolean hasT7 = eq.contains("helmet_t7");
        boolean anyHelmet = hasT1 || hasT7;

        toggleExact(tr, "head", !hideHead);
        toggleExact(tr, "ear_r", !hideHead);
        toggleExact(tr, "ear_l", !hideHead);
        toggleExact(tr, "neck_base", true);

        toggleWithChildren(tr, "armor_t1_helmet", !hideHead && hasT1);
        toggleWithChildren(tr, "armor_t7_helmet", !hideHead && hasT7);

        boolean showHair = !hideHead && !anyHelmet;
        for (String hBone : List.of("hair_crown", "hair_fringe", "hair_side_r", "hair_side_l", "hair_back")) {
            toggleWithChildren(tr, hBone, showHair);
        }

        toggleWithChildren(tr, "armor_t1_chest", eq.contains("chest_t1"));
        toggleWithChildren(tr, "armor_t1_arm_l", eq.contains("chest_t1"));
        toggleWithChildren(tr, "armor_t1_arm_r", eq.contains("chest_t1"));
        toggleWithChildren(tr, "armor_t1_leg_l", eq.contains("leggings_t1"));
        toggleWithChildren(tr, "armor_t1_leg_r", eq.contains("leggings_t1"));
        toggleWithChildren(tr, "armor_t1_boot_l", eq.contains("boots_t1"));
        toggleWithChildren(tr, "armor_t1_boot_r", eq.contains("boots_t1"));
    }

    private void toggleExact(EntityTracker tr, String boneName, boolean visible) {
        tr.update(visible ? TrackerUpdateAction.TogglePart.TRUE : TrackerUpdateAction.TogglePart.FALSE, BonePredicate.name(boneName));
    }

    private void toggleWithChildren(EntityTracker tr, String boneName, boolean visible) {
        tr.update(visible ? TrackerUpdateAction.TogglePart.TRUE : TrackerUpdateAction.TogglePart.FALSE, BonePredicate.name(boneName).withChildren());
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

            int prio = CLIP_PRIORITY.getOrDefault(clip, 5);
            AnimationModifier mod = "defeat".equals(clip)
                    ? AnimationModifier.builder().type(AnimationIterator.Type.HOLD_ON_LAST).override(true).build()
                    : AnimationModifier.builder().type(AnimationIterator.Type.PLAY_ONCE).override(true).build();

            for (EntityTracker tr : reg.trackers()) {
                int tid = System.identityHashCode(tr);
                TrackerAnimState st = trackerStates.computeIfAbsent(tid, k -> new TrackerAnimState());
                st.ownerId = p.getUniqueId();
                playOverrideClip(tr, st, clip, prio, durMs, mod);
            }
            sender.sendMessage("[R5ANIM] play clip=" + clip + " prio=" + prio + " durMs=" + durMs);
            return true;
        }
        if (sub.equals("stop")) {
            for (EntityTracker tr : reg.trackers()) {
                TrackerAnimState st = trackerStates.get(System.identityHashCode(tr));
                if (st != null && st.overrideClip != null) {
                    tr.stopAnimation(b -> true, st.overrideClip);
                    st.overrideClip = null;
                    st.overridePriority = 99;
                    st.overrideExpiresAtMs = 0L;
                    st.activeLocoClip = "";
                }
            }
            sender.sendMessage("[R5ANIM] stopped override on " + p.getName());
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
                TrackerAnimState st = trackerStates.get(System.identityHashCode(tr));
                if (st != null) {
                    controllerState = st.activeLocoClip;
                    overrideState = String.valueOf(st.overrideClip);
                }
                RenderedBone armR = tr.bone("arm_r");
                RunningAnimation ra = armR != null ? armR.runningAnimation() : null;
                if (ra != null) acceptedRunning = ra.name() + "(" + ra.type() + ")";
                trInfo.add(tr.name() + "(bones=" + tr.bones().size() + ",hide=" + (pp != null && tr.isHide(pp)) + ",armRunning=" + acceptedRunning + ")");
            }
        }
        if (p != null) {
            Location loc = p.getLocation();
            String msg = String.format(Locale.US,
                    "[R5STATE] %s pos=(%.2f,%.2f,%.2f) yaw=%.1f pitch=%.1f sprint=%s sneak=%s onGround=%s vy=%.2f ctrl=%s override=%s bmRunning=%s trackers=%s",
                    p.getName(), loc.getX(), loc.getY(), loc.getZ(), loc.getYaw(), loc.getPitch(),
                    p.isSprinting(), p.isSneaking(), p.isOnGround(), p.getVelocity().getY(),
                    controllerState, overrideState, acceptedRunning, trInfo);
            sender.sendMessage(msg);
        } else {
            sender.sendMessage("[R5STATE] entity=" + uid + " equipped=" + equippedByEntity.getOrDefault(uid, Collections.emptySet()) + " trackers=" + trInfo);
        }
        return true;
    }
}
