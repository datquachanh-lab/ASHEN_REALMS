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
import org.bukkit.event.EventPriority;
import org.bukkit.event.entity.PlayerDeathEvent;
import org.bukkit.event.player.PlayerChangedWorldEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.player.PlayerRespawnEvent;
import org.bukkit.event.player.PlayerTeleportEvent;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;

import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import com.google.gson.Gson;
import org.joml.Vector3f;

/** Isolated R5.4.3.1 verification commands. Bukkit state is main-thread confined. */
public final class AshenR5SandboxHarness extends JavaPlugin implements CommandExecutor, Listener {

    private final EquipmentLoadout defaultLoadout = new EquipmentLoadout();
    private final Map<UUID, EquipmentLoadout> loadoutByEntity = new HashMap<>();
    private final Set<UUID> entityScopedHideHead = new HashSet<>();
    private final Set<UUID> selfHidePlayers = new HashSet<>();

    private final OwnedResourceRegistry ownedRegistry = new OwnedResourceRegistry();
    private final Map<String, UUID> unownedNpcRegistry = new LinkedHashMap<>(); // for adversarial unowned testing

    private final AnimationController controller = new AnimationController();
    private BukkitTask controllerTask;
    private static final Gson JSON = new Gson();
    private static final Set<String> MODELS = Set.of("human_male_r542", "human_male_r542_dynamic_armor");
    private static final List<String> SAMPLE_BONES = List.of("root","hip","waist","chest","head","arm_l","arm_r","leg_l","leg_r","cloak");
    private final IdentityHashMap<EntityTracker, UUID> trackerOwners = new IdentityHashMap<>();
    private final IdentityHashMap<EntityTracker, AtomicReference<String>> closeSignals = new IdentityHashMap<>();
    private final Set<EntityTracker> pendingTrackerClose = Collections.newSetFromMap(new IdentityHashMap<>());
    record SubmittedVisibility(Set<String> equipment, boolean hideHead) {}
    private final IdentityHashMap<EntityTracker, SubmittedVisibility> submittedVisibility = new IdentityHashMap<>();
    private final Map<String, Long> closeThreads = new TreeMap<>();
    private final Map<UUID,Set<String>> transitionModels = new HashMap<>();
    private long automaticCloses;
    private long closeRegistrations;

    private boolean isManaged(UUID uid, EntityTracker tracker) {
        return uid.equals(trackerOwners.get(tracker)) && !pendingTrackerClose.contains(tracker);
    }

    private boolean authorizedPlayer(Player player) {
        return player != null && "AshenTester1".equals(player.getName());
    }

    private void finishClose(EntityTracker tracker, AtomicReference<String> signal) {
        if (closeSignals.get(tracker) != signal) return;
        closeSignals.remove(tracker);
        submittedVisibility.remove(tracker);
        trackerOwners.remove(tracker);
        controller.onTrackerClosed(tracker);
        if (signal.get() != null) {
            automaticCloses++;
            closeThreads.merge(signal.get(), 1L, Long::sum);
        }
    }

    static <T> T initializeOrClose(java.util.function.Supplier<T> initialize, Runnable close) {
        try {
            T result = initialize.get();
            if (result != null) return result;
        } catch (RuntimeException failure) {
            try { close.run(); }
            catch (RuntimeException cleanup) { failure.addSuppressed(cleanup); }
            throw failure;
        }
        close.run();
        return null;
    }

    private void closeOwnedTracker(EntityTracker tr, UUID id) {
        if (!id.equals(trackerOwners.get(tr))) return;
        pendingTrackerClose.add(tr);
        try {
            if (!tr.isClosed()) tr.close();
            if (!tr.isClosed() || tr.registry().trackers().stream().anyMatch(current -> current == tr)) {
                throw new IllegalStateException("Tracker remains registered after close");
            }
            pendingTrackerClose.remove(tr);
            trackerOwners.remove(tr);
        } catch (RuntimeException failure) {
            // A synchronous hook can release the identity before another backend handler throws.
            trackerOwners.put(tr,id);
            throw failure;
        } finally {
            controller.onTrackerClosed(tr);
            closeSignals.remove(tr);
            submittedVisibility.remove(tr);
        }
    }

    private AnimationController.ManagedTrackerState adoptTracker(EntityTracker tr, UUID owner, boolean[] fresh) {
        if (!isManaged(owner,tr)) return null;
        return initializeOrClose(() -> initializeTracker(tr,owner,fresh),() -> closeOwnedTracker(tr,owner));
    }

    private AnimationController.ManagedTrackerState initializeTracker(EntityTracker tr, UUID owner, boolean[] fresh) {
        if (tr.isClosed()) return null;
        boolean[] created = fresh == null ? new boolean[1] : fresh;
        var state = controller.registerOrGet(tr, owner, created);
        if (!created[0]) return state;
        AtomicReference<String> signal = new AtomicReference<>();
        closeSignals.put(tr, signal);
        tr.handleCloseEvent((closed, reason) -> {
            signal.compareAndSet(null, Thread.currentThread().getName());
            if (Bukkit.isPrimaryThread() && controller.isPluginEnabled()) finishClose(tr, signal);
        });
        closeRegistrations++;
        if (tr.isClosed()) return null;
        recomputeVisibility(owner, tr);
        Player p = Bukkit.getPlayer(owner);
        if (p != null && selfHidePlayers.contains(owner)) tr.hide(BukkitAdapter.adapt(p));
        return tr.isClosed() ? null : state;
    }


    @Override
    public void onEnable() {
        for (String cmd : List.of("r5cam", "r5armor", "r5perf", "r5exec", "r5slot", "r5clear", "r5state", "r5npc", "r5anim", "r5stress")) {
            Objects.requireNonNull(getCommand(cmd)).setExecutor(this);
        }
        Bukkit.getPluginManager().registerEvents(this, this);
        var pending = getConfig().getConfigurationSection("pendingOwned");
        if (pending != null) for (String tag : pending.getKeys(false)) {
            ownedRegistry.registerNpc(tag, UUID.fromString(pending.getString(tag)), "recovered", System.nanoTime());
        }
        controller.setPluginEnabled(true);
        controllerTask = Bukkit.getScheduler().runTaskTimer(this, this::tickController, 2L, 2L);
        getLogger().info("AshenR5SandboxHarness " + getDescription().getVersion() + " enabled (ISOLATED SANDBOX ONLY).");
    }

    @Override
    public void onDisable() {
        if (controllerTask != null) {
            controllerTask.cancel();
            controllerTask = null;
        }
        controller.setPluginEnabled(false);
        var cleanup = new ArrayList<Runnable>();
        trackerOwners.forEach((tr,owner) -> {
            if (!ownedRegistry.isOwned(owner)) cleanup.add(() -> closeOwnedTracker(tr,owner));
        });
        cleanup.add(this::cleanupOwnedNpcs);
        cleanup.add(this::persistCleanupRecovery);
        try { runCleanup(cleanup); }
        finally {
            transitionModels.clear();
            closeSignals.clear();
            submittedVisibility.clear();
            loadoutByEntity.clear();
            entityScopedHideHead.clear();
            selfHidePlayers.clear();
        }
    }

    static void runCleanup(List<Runnable> operations) {
        IllegalStateException failures = null;
        for (Runnable operation : operations) {
            try { operation.run(); }
            catch (RuntimeException failure) {
                if (failures == null) failures = new IllegalStateException("Sandbox cleanup incomplete");
                failures.addSuppressed(failure);
            }
        }
        if (failures != null) throw failures;
    }

    private void persistCleanupRecovery() {
        getConfig().set("pendingOwned", null);
        ownedRegistry.snapshotTags().forEach((tag, uuid) -> getConfig().set("pendingOwned." + tag, uuid.toString()));
        // A model name alone does not prove identity after restart. Retain failed closes for manual inspection.
        List<String> unresolved = new ArrayList<>(getConfig().getStringList("trackerCloseReview"));
        for (EntityTracker tr : pendingTrackerClose) {
            unresolved.add(trackerOwners.get(tr) + " model=" + tr.name() + " identity=" + System.identityHashCode(tr));
        }
        if (!unresolved.isEmpty()) getConfig().set("trackerCloseReview",unresolved);
        if (ownedRegistry.ownedCount() > 0 || !unresolved.isEmpty() || getDataFolder().exists()) saveConfig();
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent event) {
        Player p = event.getPlayer();
        if (!authorizedPlayer(p)) return;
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
        if (!authorizedPlayer(event.getPlayer())) return;
        UUID id = event.getPlayer().getUniqueId();
        transitionModels.remove(id);
        for (EntityTracker tracker : List.copyOf(trackerOwners.keySet())) {
            if (id.equals(trackerOwners.get(tracker))) {
                try { closeOwnedTracker(tracker,id); }
                catch (RuntimeException failure) { getLogger().warning("Tracker retained for cleanup on quit: " + failure); }
            }
        }
        controller.onEntityQuit(id);
        loadoutByEntity.remove(id);
        entityScopedHideHead.remove(id);
        selfHidePlayers.remove(id);
    }

    /** Retain the names of only those exact owned identities successfully removed before transport. */
    static <T> void detachForTransfer(Collection<T> live, java.util.function.Predicate<T> owned,
            java.util.function.Function<T,String> name, java.util.function.Consumer<T> close, Set<String> pending) {
        for (T tracker : List.copyOf(live)) {
            if (!owned.test(tracker)) continue;
            String model = name.apply(tracker);
            close.accept(tracker);
            pending.add(model);
        }
    }

    private void prepareTransfer(Player player) {
        UUID id = player.getUniqueId();
        var models = new LinkedHashSet<>(transitionModels.getOrDefault(id,Set.of()));
        transitionModels.put(id,models);
        detachForTransfer(trackerOwners.keySet(),tr -> isManaged(id,tr) && !tr.isClosed(),
                EntityTracker::name,tr -> closeOwnedTracker(tr,id),models);
        if (models.isEmpty()) transitionModels.remove(id);
    }

    private void restoreAfterTransfer(Player player) {
        UUID id = player.getUniqueId();
        var expected = transitionModels.get(id);
        if (expected == null) return;
        // One tick after synchronous world/respawn processing. Commands and quit can cancel this exact request.
        Bukkit.getScheduler().runTask(this,() -> {
            if (!isEnabled() || !controller.isPluginEnabled() || !player.isOnline() || player.isDead()
                    || transitionModels.get(id) != expected) return;
            transitionModels.remove(id);
            for (String model : expected) {
                try {
                    if (createOwnedDisguise(player,model) == null)
                        getLogger().warning("Transfer restore refused unavailable or externally occupied model " + model);
                } catch (RuntimeException failure) {
                    getLogger().warning("Transfer restore failed for " + model + ": " + failure);
                }
            }
        });
    }

    @EventHandler(priority=EventPriority.HIGHEST, ignoreCancelled=true)
    public void onDeath(PlayerDeathEvent event) {
        if (authorizedPlayer(event.getEntity())) prepareTransfer(event.getEntity());
    }

    @EventHandler
    public void onRespawn(PlayerRespawnEvent event) {
        Player p = event.getPlayer();
        if (!authorizedPlayer(p)) return;
        controller.suppressMotion(p.getUniqueId(), 500L);
        restoreAfterTransfer(p);
        Bukkit.getScheduler().runTaskLater(this, () -> {
            if (p.isOnline()) recomputeAllTrackers(p.getUniqueId());
        }, 5L);
    }

    @EventHandler
    public void onWorldChange(PlayerChangedWorldEvent event) {
        if (!authorizedPlayer(event.getPlayer())) return;
        controller.suppressMotion(event.getPlayer().getUniqueId(), 500L);
        restoreAfterTransfer(event.getPlayer());
    }

    @EventHandler(priority=EventPriority.MONITOR, ignoreCancelled=true)
    public void onTeleport(PlayerTeleportEvent event) {
        if (!authorizedPlayer(event.getPlayer())) return;
        controller.suppressMotion(event.getPlayer().getUniqueId(), 300L);
        Location to = event.getTo();
        if (to != null) {
            if (!to.getWorld().equals(event.getFrom().getWorld())) prepareTransfer(event.getPlayer());
            controller.getOrCreateMotion(event.getPlayer().getUniqueId(), to.getWorld().getName(), to.getX(), to.getY(), to.getZ(), event.getPlayer().isOnGround(), 300L);
        }
    }

    private void tickController() {
        controller.drainCompletions();
        for (EntityTracker tr : List.copyOf(closeSignals.keySet())) {
            var signal = closeSignals.get(tr);
            if (signal.get() != null || tr.isClosed()) finishClose(tr, signal);
        }
        for (Player p : Bukkit.getOnlinePlayers()) {
            if (!authorizedPlayer(p)) continue;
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
            boolean turning = controller.sampleYawTurn(pid, loc.getYaw());

            EntityTrackerRegistry reg = EntityTrackerRegistry.registry(pid);
            if (reg == null || reg.trackers().isEmpty()) {
                continue;
            }

            for (EntityTracker tr : reg.trackers()) {
                if (tr.isClosed() || !isManaged(pid, tr)) continue;
                boolean[] isNew = new boolean[1];
                var st = adoptTracker(tr, pid, isNew);
                if (st == null) continue;
                AnimationController.TrackerDriver driver = createDriver(tr, st);
                if (turning) controller.requestOverride(tr, pid, "turn", 550L, false, driver);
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
            public boolean hasClip(String clip) {
                return tr.renderer().animation(clip).isPresent();
            }

            @Override
            public boolean playLoop(String clip) {
                if (tr.isClosed()) return false;
                AnimationModifier mod = "idle".equals(clip)
                        ? AnimationModifier.builder().type(AnimationIterator.Type.LOOP).build()
                        : AnimationModifier.DEFAULT;
                return tr.animate(clip, mod);
            }

            @Override
            public boolean playOneShotOrHold(String clip, boolean holdOnLast, Runnable onComplete) {
                if (tr.isClosed()) return false;
                AnimationModifier mod = holdOnLast
                        ? AnimationModifier.builder().type(AnimationIterator.Type.HOLD_ON_LAST).override(true).build()
                        : AnimationModifier.builder().type(AnimationIterator.Type.PLAY_ONCE).override(true).build();

                return tr.animate(clip, mod, onComplete);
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
        if (args.length < 3) return true;
        Player p = Bukkit.getPlayerExact(args[0]);
        if (!authorizedPlayer(p) || !args[1].equalsIgnoreCase("bm")) {
            sender.sendMessage("[R5EXEC] Unknown sandbox target or operation");
            return true;
        }
        UUID id = p.getUniqueId();
        if (args.length == 3 && args[2].equalsIgnoreCase("undisguise")) {
            transitionModels.remove(id);
            for (var tracker : List.copyOf(trackerOwners.keySet())) {
                if (id.equals(trackerOwners.get(tracker))) closeOwnedTracker(tracker,id);
            }
            sender.sendMessage("[R5EXEC] removed scoped disguise");
        } else if (args.length == 4 && args[2].equalsIgnoreCase("disguise") && MODELS.contains(args[3])) {
            try {
                var tracker = createOwnedDisguise(p,args[3]);
                if (tracker == null) {
                    sender.sendMessage("[R5EXEC] Tracker unavailable, closed or externally owned");
                    return true;
                }
                sender.sendMessage("[R5EXEC] disguise=" + tracker.name() + " player=" + p.getName());
            } catch (RuntimeException failure) {
                getLogger().warning("Disguise initialization failed: " + failure);
                sender.sendMessage("[R5EXEC] Tracker initialization failed");
            }
        } else sender.sendMessage("[R5EXEC] Unsupported sandbox operation");
        return true;
    }

    private EntityTracker createOwnedDisguise(Player player,String model) {
        if (!MODELS.contains(model)) return null;
        UUID id = player.getUniqueId();
        var registry = EntityTrackerRegistry.registry(id);
        var prior = registry == null ? null : registry.tracker(model);
        if (prior != null) return isManaged(id,prior) && !prior.isClosed() ? prior : null;
        var renderer = BetterModel.model(model).orElse(null);
        if (renderer == null) return null;
        // getOrCreate invokes its consumer only when constructing a fresh tracker. Claim only that identity.
        var fresh = new AtomicReference<EntityTracker>();
        var tracker = renderer.getOrCreate(BukkitAdapter.adapt(player),
                kr.toxicity.model.api.tracker.TrackerModifier.DEFAULT,tr -> {
                    tr.scaler(kr.toxicity.model.api.tracker.ModelScaler.entity());
                    fresh.set(tr);
                });
        if (tracker == null || fresh.get() != tracker) return null;
        trackerOwners.put(tracker,id);
        return adoptTracker(tracker,id,null) == null ? null : tracker;
    }

    private boolean handleSlot(CommandSender sender, String[] args) {
        if (args.length < 2) return true;
        Player p = Bukkit.getPlayerExact(args[0]);
        if (authorizedPlayer(p)) {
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
            sender.sendMessage("[R5NPC] " + JSON.toJson(Map.of("owned", ownedRegistry.snapshotTags(),
                    "fixtures", unownedNpcRegistry, "worldEntities", Bukkit.getWorlds().stream().mapToInt(w -> w.getEntities().size()).sum())));
            return true;
        }
        String tag = args.length > 1 ? OwnedResourceRegistry.normalizedTag(args[1]) : null;
        if (tag == null) { sender.sendMessage("[R5NPC] invalid tag"); return true; }
        if (sub.equals("remove")) {
            boolean removed = ownedRegistry.removeNpc(tag, rec -> disposeEntity(rec.uuid()));
            sender.sendMessage("[R5NPC] owned removed=" + removed + " tag=" + tag);
            return true;
        }
        if (sub.equals("remove_unowned")) {
            UUID uid = unownedNpcRegistry.get(tag);
            if (uid != null) {
                disposeEntity(uid);
                unownedNpcRegistry.remove(tag);
            }
            sender.sendMessage("[R5NPC] fixture removed=" + (uid != null) + " tag=" + tag);
            return true;
        }
        boolean owned = sub.equals("spawn");
        boolean vanilla = sub.equals("spawn_vanilla");
        if (!owned && !vanilla && !sub.equals("spawn_unowned")) return true;
        if (!ownedRegistry.canRegister(tag) || unownedNpcRegistry.containsKey(tag)) {
            sender.sendMessage("[R5NPC] duplicate tag=" + tag);
            return true;
        }
        String modelName = vanilla || args.length < 3 ? "" : args[2];
        ModelRenderer renderer = MODELS.contains(modelName) ? BetterModel.model(modelName).orElse(null) : null;
        if (!vanilla && renderer == null) { sender.sendMessage("[R5NPC] invalid or missing model"); return true; }
        Location loc = parseLocation(args, vanilla ? 2 : 3);
        Villager v = (Villager) loc.getWorld().spawnEntity(loc, EntityType.VILLAGER);
        UUID uid = v.getUniqueId();
        Runnable initialize = () -> {
            v.setAI(false);
            v.setSilent(true);
            v.setInvulnerable(true);
            v.setRotation(loc.getYaw(), 0f);
            if (renderer != null) {
                EntityTracker tr = Objects.requireNonNull(renderer.create(BukkitAdapter.adapt(v)), "Tracker creation rejected");
                if (owned) {
                    trackerOwners.put(tr, uid);
                    if (adoptTracker(tr, uid, null) == null) throw new IllegalStateException("Tracker closed during creation");
                }
            }
        };
        try {
            if (owned) {
                ownedRegistry.initializeNpc(tag,uid,modelName,System.nanoTime(),initialize,rec -> disposeEntity(rec.uuid()),v::remove);
            } else {
                unownedNpcRegistry.put(tag,uid);
                try { initialize.run(); }
                catch (RuntimeException failure) {
                    disposeEntity(uid);
                    unownedNpcRegistry.remove(tag);
                    throw failure;
                }
            }
            sender.sendMessage("[R5NPC] spawned " + (owned ? "OWNED" : "FIXTURE") + " tag=" + tag + " uuid=" + uid);
        } catch (RuntimeException failure) {
            sender.sendMessage("[R5NPC] spawn failed: " + failure.getClass().getSimpleName() + " uuid=" + uid);
            if (failure.getSuppressed().length > 0) getLogger().warning("Retry owned cleanup for " + uid);
        }
        return true;
    }

    private Location parseLocation(String[] args, int startIdx) {
        World w = Bukkit.getWorlds().get(0);
        if (args.length >= startIdx + 4) {
            return new Location(w, Double.parseDouble(args[startIdx]), Double.parseDouble(args[startIdx + 1]), Double.parseDouble(args[startIdx + 2]), Float.parseFloat(args[startIdx + 3]), 0f);
        }
        Player p = Bukkit.getPlayerExact("AshenTester1");
        return p != null ? p.getLocation() : new Location(w, 0.5, -60, 8.5, 180f, 0f);
    }

    /** Only called with a recorded whole entity or an explicitly requested whole test fixture. */
    private void disposeEntity(UUID uuid) {
        if (!ownedRegistry.isOwned(uuid) && !unownedNpcRegistry.containsValue(uuid))
            throw new IllegalArgumentException("No whole-entity ownership");
        Entity entity = Bukkit.getEntity(uuid);
        if (entity == null) throw new IllegalStateException("Entity unavailable for verified cleanup: " + uuid);
        EntityTrackerRegistry registry = EntityTrackerRegistry.registry(uuid);
        if (registry != null && !registry.isClosed()) {
            registry.close(Tracker.CloseReason.REMOVE);
            if (!registry.isClosed()) throw new IllegalStateException("Registry remained open: " + uuid);
        }
        entity.remove();
        if (entity.isValid()) throw new IllegalStateException("Entity remained valid: " + uuid);
        loadoutByEntity.remove(uuid);
        entityScopedHideHead.remove(uuid);
    }

    private int cleanupOwnedNpcs() {
        return ownedRegistry.clearOwnedOnly(rec -> disposeEntity(rec.uuid()));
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
        msg += " | Managed=" + controller.trackedCount() + " | Pending=" + controller.pendingCompletionCount();
        getLogger().info(msg);
        sender.sendMessage(msg);
        return true;
    }

    private UUID resolveTargetEntityUuid(CommandSender sender, String[] args, int idx) {
        UUID target = diagnosticTarget(sender, args, idx);
        if (target == null) return null;
        return ownedRegistry.isOwned(target) || authorizedPlayer(Bukkit.getPlayer(target)) ? target : null;
    }

    private UUID diagnosticTarget(CommandSender sender, String[] args, int idx) {
        if (args.length <= idx) {
            if (sender instanceof Player p) return authorizedPlayer(p) ? p.getUniqueId() : null;
            if (Bukkit.getOnlinePlayers().size() != 1) return null;
            Player p = Bukkit.getPlayerExact("AshenTester1");
            return p == null ? null : p.getUniqueId();
        }
        String spec = args[idx];
        if (spec.regionMatches(true, 0, "npc:", 0, 4)) {
            String tag = OwnedResourceRegistry.normalizedTag(spec.substring(4));
            UUID uid = ownedRegistry.getNpcUuid(tag);
            return uid == null ? unownedNpcRegistry.get(tag) : uid;
        }
        Player p = Bukkit.getPlayerExact(spec);
        if (authorizedPlayer(p)) return p.getUniqueId();
        try {
            UUID uid = UUID.fromString(spec);
            return ownedRegistry.isOwned(uid) || unownedNpcRegistry.containsValue(uid) || authorizedPlayer(Bukkit.getPlayer(uid)) ? uid : null;
        } catch (IllegalArgumentException invalid) { return null; }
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
            if (!isManaged(p.getUniqueId(), tr) || tr.isClosed()) continue;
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
            if (isManaged(targetId, tr) && !tr.isClosed()) {
                recomputeVisibility(targetId, tr);
                n++;
            }
        }
        return n;
    }

    private void recomputeVisibility(UUID targetId, EntityTracker tr) {
        EquipmentLoadout loadout = loadoutByEntity.getOrDefault(targetId, defaultLoadout);
        boolean hideHead = entityScopedHideHead.contains(targetId);
        submittedVisibility.remove(tr);
        VisibilityComposer.VisibilityPlan plan = VisibilityComposer.compose(loadout, hideHead);

        for (Map.Entry<String, Boolean> e : plan.exactBones().entrySet()) {
            tr.update(e.getValue() ? TrackerUpdateAction.TogglePart.TRUE : TrackerUpdateAction.TogglePart.FALSE, BonePredicate.name(e.getKey()));
        }
        for (Map.Entry<String, Boolean> e : plan.subtreeBones().entrySet()) {
            tr.update(e.getValue() ? TrackerUpdateAction.TogglePart.TRUE : TrackerUpdateAction.TogglePart.FALSE, BonePredicate.name(e.getKey()).withChildren());
        }
        submittedVisibility.put(tr,new SubmittedVisibility(loadout.activePieces(),hideHead));
    }

    private boolean handleAnim(CommandSender sender, String[] args) {
        if (args.length < 1) {
            sender.sendMessage("Usage: /r5anim <play <clip> [durMs]|stop|status> [player]");
            return true;
        }
        String sub = args[0].toLowerCase(Locale.ROOT);
        UUID target = resolveTargetEntityUuid(sender, args, sub.equals("play") ? 3 : 1);
        Player p = target == null ? null : Bukkit.getPlayer(target);
        if (p == null) { sender.sendMessage("[R5ANIM] Player not found."); return true; }
        EntityTrackerRegistry reg = EntityTrackerRegistry.registry(p.getUniqueId());
        if (reg == null || reg.trackers().isEmpty()) { sender.sendMessage("[R5ANIM] No active tracker."); return true; }

        if (sub.equals("play") && args.length >= 2) {
            String clip = args[1].toLowerCase(Locale.ROOT);
            long durMs;
            try {
                durMs = AnimationController.parseDuration(clip, args.length >= 3 ? args[2] : null);
            } catch (NumberFormatException e) {
                sender.sendMessage("[R5ANIM] REQUEST_REJECTED invalid duration");
                return true;
            }
            boolean holdOnLast = "defeat".equals(clip);
            if (!AnimationController.validRequest(clip, durMs, holdOnLast)) {
                sender.sendMessage("[R5ANIM] REQUEST_REJECTED invalid clip or duration");
                return true;
            }
            int accepted = 0;
            for (EntityTracker tr : reg.trackers()) {
                if (!isManaged(p.getUniqueId(), tr) || tr.isClosed()) continue;
                if (tr.renderer().animation(clip).isEmpty()) {
                    sender.sendMessage("[R5ANIM] REQUEST_REJECTED missing model clip=" + clip);
                    continue;
                }
                AnimationController.ManagedTrackerState st = adoptTracker(tr, p.getUniqueId(), null);
                if (st == null) continue;
                AnimationController.Admission outcome = controller.requestOverride(tr, p.getUniqueId(),
                        clip, durMs, holdOnLast, createDriver(tr, st));
                if (outcome == AnimationController.Admission.PLAYBACK_ACCEPTED_PENDING_VERIFICATION) accepted++;
                sender.sendMessage("[R5ANIM] generation=" + st.trackerGeneration + "/" + st.playbackGeneration
                        + " clip=" + clip + " result=" + outcome);
            }
            sender.sendMessage("[R5ANIM] clip=" + clip + " durMs=" + durMs + " backendAcceptedTrackers=" + accepted);
            return true;
        }
        if (sub.equals("stop")) {
            int stopped = 0;
            for (EntityTracker tr : reg.trackers()) {
                if (!isManaged(p.getUniqueId(), tr) || tr.isClosed()) continue;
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

    /** Shared record builder used by the command and pure diagnostic tests. */
    static Map<String,Object> diagnostic(UUID uid, int identity, String model, String ownership,
            boolean closed, AnimationController.ManagedTrackerState state, Collection<String> equipment,
            boolean hideHead, SubmittedVisibility submitted, Object selfHidden, java.util.function.Function<String,Map<String,Object>> sample) {
        Map<String,Object> row = new LinkedHashMap<>();
        row.put("entityUuid",uid);
        row.put("trackerIdentity",Integer.toUnsignedString(identity,16));
        row.put("trackerGeneration",state == null ? "UNKNOWN" : state.trackerGeneration);
        row.put("playbackGeneration",state == null ? "UNKNOWN" : state.playbackGeneration);
        row.put("model", model);
        row.put("ownership",ownership);
        row.put("closed",closed);
        row.put("locomotion",state == null || state.activeLocoClip.isEmpty() ? "UNKNOWN" : state.activeLocoClip);
        row.put("override",state == null ? "UNKNOWN" : Objects.toString(state.overrideClip,"NONE"));
        row.put("pendingStops",state == null ? "UNKNOWN" : state.pendingStops());
        row.put("entityRequestedEquipment",List.copyOf(equipment));
        row.put("entityRequestedHideHead",hideHead);
        boolean hasPlan = "OWNED_TRACKER".equals(ownership) && !closed && submitted != null;
        row.put("equipped",hasPlan ? submitted.equipment() : "UNKNOWN");
        row.put("hideHead",hasPlan ? submitted.hideHead() : "UNKNOWN");
        row.put("visibilityEvidence",hasPlan ? "SUBMITTED_TRACKER_PLAN" : "UNKNOWN");

        row.put("selfHidden",selfHidden);
        var bones = new LinkedHashMap<String,Map<String,Object>>();
        for (String bone : SAMPLE_BONES) {
            var value = closed ? null : sample.apply(bone);
            bones.put(bone,value == null ? Map.of("clip","NOT_OBSERVED","iterator","NOT_OBSERVED") : value);
        }
        row.put("bones",bones);
        return row;
    }

    private static List<Float> xyz(Vector3f v) { return List.of(v.x(),v.y(),v.z()); }

    private Map<String,Object> sampleBone(EntityTracker tr, String name) {
        RenderedBone bone = tr.bone(name);
        if (bone == null) return null;
        RunningAnimation running = bone.runningAnimation();
        return Map.of("clip", running == null ? "NOT_OBSERVED" : running.name(),
                "iterator", running == null ? "NOT_OBSERVED" : running.type().name(),
                "position", xyz(bone.worldPosition()), "rotation", xyz(bone.worldRotation()));
    }

    static Map<String,Object> diagnosticEnvelope(UUID uid) {
        var result = new LinkedHashMap<String,Object>();
        result.put("trackers",List.of());
        if (uid == null) result.put("error","UNKNOWN_TARGET");
        else result.put("entityUuid",uid);
        return result;
    }

    private boolean handleState(CommandSender sender, String[] args) {
        UUID uid = diagnosticTarget(sender, args, 0);
        var result = diagnosticEnvelope(uid);
        if (uid == null) {
            sender.sendMessage("[R5STATE] " + JSON.toJson(result));
            return true;
        }
        result.put("entityOwnership",ownedRegistry.isOwned(uid) ? "OWNED_ENTITY" : unownedNpcRegistry.containsValue(uid) ? "ADVERSARIAL_TEST_FIXTURE" : "PLAYER");
        result.put("timestampMs", System.currentTimeMillis());
        Entity e = Bukkit.getEntity(uid);
        result.put("entityPresent", e != null);
        if (e != null) {
            var loc = e.getLocation();
            result.put("world",loc.getWorld().getName());
            result.put("x",loc.getX()); result.put("y",loc.getY()); result.put("z",loc.getZ());
            result.put("yaw",loc.getYaw()); result.put("vy",e.getVelocity().getY());
            result.put("onGround",e.isOnGround());
        }
        Player p = Bukkit.getPlayer(uid);
        if (p != null) { result.put("sprint",p.isSprinting()); result.put("sneak",p.isSneaking()); }
        EntityTrackerRegistry reg = EntityTrackerRegistry.registry(uid);
        var rows = new ArrayList<Map<String,Object>>();
        if (reg != null) for (EntityTracker tr : reg.trackers()) {
            String ownership = isManaged(uid,tr) ? "OWNED_TRACKER" : unownedNpcRegistry.containsValue(uid)
                    ? "ADVERSARIAL_TEST_FIXTURE" : "BORROWED_OR_OBSERVED_TRACKER";
            rows.add(diagnostic(uid,System.identityHashCode(tr),tr.name(),ownership,tr.isClosed(),
                    controller.getState(tr),loadoutByEntity.getOrDefault(uid,defaultLoadout).activePieces(),
                    entityScopedHideHead.contains(uid),submittedVisibility.get(tr),p == null || tr.isClosed() ? "NOT_OBSERVED" : tr.isHide(BukkitAdapter.adapt(p)),
                    name -> sampleBone(tr,name)));
        }
        if (!rows.isEmpty()) result.put("trackers",rows);
        sender.sendMessage("[R5STATE] " + JSON.toJson(result));
        return true;
    }

    private boolean handleStress(CommandSender sender, String[] args) {
        int cycles = 100;
        if (args.length > 0) {
            try { cycles = Integer.parseInt(args[0]); }
            catch (NumberFormatException error) { sender.sendMessage("[R5STRESS] invalid cycle count"); return true; }
        }
        if (cycles < 1 || cycles > 1000) { sender.sendMessage("[R5STRESS] cycle count out of bounds"); return true; }
        var renderer = BetterModel.model("human_male_r542").orElse(null);
        if (renderer == null) { sender.sendMessage("[R5STRESS] missing model"); return true; }
        var world = Bukkit.getWorlds().get(0);
        var dummy = world.spawn(new Location(world,0.5,-60,15.5),Villager.class);
        String tag = "stress_" + dummy.getUniqueId();
        UUID uid = dummy.getUniqueId();
        ownedRegistry.registerNpc(tag,uid,"human_male_r542",System.nanoTime());
        int before = controller.trackedCount();
        long registrations = closeRegistrations, callbacks = automaticCloses;
        int completed = 0, peak = before;
        long maxCloseLatencyNs = 0L;
        long staleBefore = controller.telemetry().staleCallbacksRejected;
        int ownedDuring = ownedRegistry.ownedCount();
        try {
            dummy.setAI(false);
            for (int i = 0; i < cycles; i++) {
                var tr = Objects.requireNonNull(renderer.create(BukkitAdapter.adapt(dummy)));
                trackerOwners.put(tr,uid);
                var st = adoptTracker(tr,uid,null);
                if (st == null || st != adoptTracker(tr,uid,null)) break;
                peak = Math.max(peak,controller.trackedCount());
                tr.animate("walk");
                long closeStarted = System.nanoTime();
                tr.close(); // Installed 2.2.0 close listener must remove this identity inline on this thread.
                if (controller.getState(tr) != null || isManaged(uid,tr) || closeSignals.containsKey(tr)) break;
                maxCloseLatencyNs = Math.max(maxCloseLatencyNs,System.nanoTime() - closeStarted);
                completed++;
            }
        } finally {
            ownedRegistry.removeNpc(tag,rec -> disposeEntity(rec.uuid()));
        }
        var metrics = new LinkedHashMap<String,Object>();
        metrics.put("requested",cycles);
        metrics.put("completed",completed);
        metrics.put("baseline",before);
        metrics.put("peak",peak);
        metrics.put("final",controller.trackedCount());
        metrics.put("closeHandlers",closeRegistrations-registrations);
        metrics.put("automaticCloseCallbacks",automaticCloses-callbacks);
        metrics.put("callbackThreads",closeThreads);
        metrics.put("pendingCompletions",controller.pendingCompletionCount());
        metrics.put("maxClosureLatencyNs",maxCloseLatencyNs);
        metrics.put("ownedEntityCountDuring",ownedDuring);
        metrics.put("ownedEntityCountAfter",ownedRegistry.ownedCount());
        metrics.put("managedTrackerIdentitiesAfter",trackerOwners.size());
        metrics.put("staleCallbacksRejectedDelta",controller.telemetry().staleCallbacksRejected-staleBefore);
        sender.sendMessage("[R5STRESS] " + JSON.toJson(metrics));
        return true;
    }
}
