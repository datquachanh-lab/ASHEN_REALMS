package qa;

import kr.toxicity.model.api.BetterModel;
import kr.toxicity.model.api.bukkit.platform.BukkitAdapter;
import kr.toxicity.model.api.tracker.EntityTracker;
import org.bukkit.Bukkit;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Husk;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;

/** Paper-only probe. No credentials, player interactions, rewards, or gameplay tags. */
public final class ModelProbe extends JavaPlugin {
    private final List<Husk> hosts = new ArrayList<>();
    private final Map<Husk,EntityTracker> trackers = new LinkedHashMap<>();

    @Override public void onEnable() {
        Bukkit.getScheduler().runTaskLater(this, () -> {
            try { inspect(); }
            catch (Throwable failure) { fail(failure); }
        },60L);
    }

    private void inspect() throws Exception {
        var world = Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        var core = Objects.requireNonNull(Bukkit.getPluginManager().getPlugin("AshenRPG"));
        if (!core.isEnabled() || !Bukkit.getOnlinePlayers().isEmpty()) throw new IllegalStateException("Isolation");
        var config = new YamlConfiguration();
        try (var input = new InputStreamReader(Objects.requireNonNull(core.getResource("config/valthera.yml")), StandardCharsets.UTF_8)) {
            config.load(input);
        }
        var mobs = Objects.requireNonNull(config.getConfigurationSection("mobs"));
        int clips=0;
        for (var name:mobs.getKeys(false)) {
            var renderer=BetterModel.model(name).orElseThrow(()->new IllegalStateException(name));
            var names=mobs.getStringList(name+".animation_clips");
            for (String clip:names) {
                if (renderer.animation(clip).isEmpty()) throw new IllegalStateException(name+"/"+clip);
                clips++;
            }
            int i=hosts.size();
            var at=world.getSpawnLocation().clone().add((i%5-2)*5,2,(i/5-2)*5);
            Husk h=world.spawn(at,Husk.class,e->{e.setAI(false);e.setPersistent(false);e.setSilent(true);});
            hosts.add(h);
            var tracker=renderer.create(BukkitAdapter.adapt(h));
            trackers.put(h,tracker);
            if (!tracker.registry().uuid().equals(h.getUniqueId()) || !name.equals(tracker.name())
                    || tracker.isClosed() || tracker.registry().trackers().size()!=1)
                throw new IllegalStateException("binding "+name);
            getLogger().info("bound="+name+" entity="+h.getUniqueId()+" clips="+names.size()
                    +" attack="+tracker.animate("attack")+" hitboxes="+tracker.registry().hitBoxes().size());
        }
        getLogger().info("lookup="+clips+" trackers="+trackers.size());
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {
                long live=trackers.entrySet().stream().filter(e->e.getKey().isValid() && !e.getValue().isClosed()
                        && BetterModel.registry(e.getKey().getUniqueId()).orElseThrow().first()==e.getValue()).count();
                getLogger().info("live="+live);
                cleanup();
                Bukkit.getScheduler().runTaskLater(this,()->{
                    long remaining=hosts.stream().filter(h->BetterModel.registry(h.getUniqueId())
                            .map(r->!r.trackers().isEmpty()).orElse(false)).count();
                    getLogger().info("left="+remaining+" valid-hosts="+hosts.stream().filter(Husk::isValid).count());
                    getLogger().info("model-probe-finished");
                },30L);
            } catch (Throwable failure) { fail(failure); }
        },40L);
    }

    private void cleanup() {
        for (var t:trackers.values()) if (!t.isClosed()) t.close();
        for (var h:hosts) if (h.isValid()) h.remove();
    }
    private void fail(Throwable failure) {
        getLogger().log(java.util.logging.Level.SEVERE,"Probe failure",failure);
        cleanup();
        getLogger().info("model-probe-finished");
    }
    @Override public void onDisable() { cleanup(); }
}
