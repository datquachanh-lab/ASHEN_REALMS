package com.ashenrealms.valtheravisuals;

import com.ashenrealms.rpg.world.valthera.ValtheraHost;
import com.ashenrealms.rpg.world.MobModels;
import kr.toxicity.model.api.BetterModel;
import kr.toxicity.model.api.bukkit.platform.BukkitAdapter;
import kr.toxicity.model.api.tracker.EntityTracker;
import org.bukkit.Bukkit;
import org.bukkit.World;
import org.bukkit.entity.Husk;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.player.*;
import org.bukkit.plugin.ServicePriority;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;

/** Optional tower mob adapter. Clients must accept the matching pack before tracking. */
public final class ValtheraVisuals extends JavaPlugin implements ValtheraHost.Visuals, Listener {
    private static final UUID PACK = UUID.fromString("30de609c-35c7-4552-9cba-2869057674e5");
    private final Set<Player> loaded = Collections.newSetFromMap(new IdentityHashMap<>());
    private final Map<Player,Boolean> pendingOrLoaded = new IdentityHashMap<>();
    private final boolean local=Boolean.getBoolean("valthera.pack.local");
    private volatile TowerPack pack;
    private boolean stopping;
    private final Map<UUID,Binding> tracked = new HashMap<>();
    private final Set<String> verified=new HashSet<>();
    private static final class Binding {
        final Husk host;
        final String model;
        EntityTracker tracker;
        boolean failed;
        Binding(Husk host,String model) { this.host=host; this.model=model; }
        void clear() {
            if (tracker!=null && !tracker.isClosed()) tracker.close();
            tracker=null;
        }
    }

    @Override public void onEnable() {
        var dir=Objects.requireNonNull(Bukkit.getPluginManager().getPlugin("BetterModel")).getDataFolder().toPath().resolve("models");
        try(var files=java.nio.file.Files.walk(dir)){
            var models=files.filter(p->p.toString().endsWith(".bbmodel")).toList();
            for(var path:models){
                String id=path.getFileName().toString().replaceFirst("[.]bbmodel$","");
                var world=MobModels.nativeWorld(id);
                if(world.isEmpty())continue;
                if(models.stream().filter(other->other.getFileName().toString().equalsIgnoreCase(path.getFileName().toString())).count()==1
                        && MobModels.matches(world.get(),id,path))verified.add(id);
                else getLogger().warning("Rejected duplicate or mismatched mob file "+id);
            }
        }catch(java.io.IOException failure){throw new IllegalStateException("Cannot verify mob files",failure);}
        getLogger().info("Verified tower models: "+verified.size());
        Bukkit.getPluginManager().registerEvents(this,this);
        Bukkit.getServicesManager().register(ValtheraHost.Visuals.class,this,this,ServicePriority.Normal);
        Bukkit.getScheduler().runTaskTimer(this,this::sync,10L,10L);
        if(TowerPack.permitted(local,Bukkit.getIp(),Bukkit.getOnlineMode(),verified.size())){
            var file=dir.resolveSibling("build.zip");
            Bukkit.getScheduler().runTaskLaterAsynchronously(this,()->publish(file),20L);
        }else if(local)getLogger().warning("Local tower pack disabled outside the verified sandbox");
    }
    private void publish(java.nio.file.Path file){
        try{
            var bytes=TowerPack.read(file);
            synchronized(this){
                if(stopping)return;
                pack=new TowerPack(bytes);
            }
            Bukkit.getScheduler().runTask(this,()->{
                getLogger().info("Local tower pack verified "+TowerPack.PIN);
                Bukkit.getOnlinePlayers().forEach(this::offer);
            });
        }catch(Exception ex){
            getLogger().warning("Tower pack unavailable, keeping Husk fallback: "+ex.getMessage());
        }
    }
    private void offer(Player p){
        if(pack==null||!p.isOnline()||p.getAddress()==null||p.getAddress().getAddress()==null
                ||!p.getAddress().getAddress().isLoopbackAddress()||pendingOrLoaded.putIfAbsent(p,true)!=null)return;
        try{
            p.addResourcePack(PACK,pack.url(),pack.hash(),"Ashen Realms • Quái Thất Giới",false);
        }catch(RuntimeException ex){
            pendingOrLoaded.put(p,false);
            loaded.remove(p);
            getLogger().warning("Tower pack offer failed, keeping Husk fallback");
        }
    }
    @Override public void onDisable() {
        synchronized(this){
            stopping=true;
            if(pack!=null)pack.close();
            pack=null;
        }
        pendingOrLoaded.clear();
        Bukkit.getServicesManager().unregisterAll(this);
        tracked.values().forEach(Binding::clear);
        loaded.clear();
        tracked.clear();
        verified.clear();
    }

    @Override public void attach(Husk h,String name) {
        if (!ValtheraHost.owns(h,name) || !verified.contains(name)){
            getLogger().warning("Missing or forbidden model "+name+" in "+h.getWorld().getName());
            return;
        }
        Binding b=new Binding(h,name);
        if (tracked.putIfAbsent(h.getUniqueId(),b)==null)
            refresh(b,loaded.containsAll(h.getWorld().getPlayers()));
    }

    // A tracker belongs to one host and is shared by viewers of that host.
    private void fallback(World world) {
        for(var b:tracked.values())if(b.host.getWorld().equals(world))b.clear();
    }
    private void refresh(Binding b,boolean visible) {
        if (!visible) { b.clear(); return; }
        if (b.failed || b.tracker!=null) return;
        try {
            if (BetterModel.registry(b.host.getUniqueId()).filter(r->!r.trackers().isEmpty()).isPresent()) {
                b.failed=true;
                return;
            }
            var model=BetterModel.model(b.model).orElseThrow();
            b.tracker=model.create(BukkitAdapter.adapt(b.host));
            if (!b.tracker.registry().hitBoxes().isEmpty()) throw new IllegalStateException("Unexpected hitbox");
        } catch (RuntimeException | LinkageError ex) {
            b.failed=true;
            b.clear();
            getLogger().warning("Cannot display "+b.model+" "+ex);
        }
    }
    private void sync() {
        reconcile(Bukkit.getOnlinePlayers());
    }
    private void reconcile(Collection<? extends Player> online) {
        Set<UUID> blocked=new HashSet<>();
        for(var viewer:online)if(!loaded.contains(viewer))blocked.add(viewer.getWorld().getUID());
        tracked.values().removeIf(b->{
            if (!b.host.isValid() || b.host.isDead() || !ValtheraHost.owns(b.host,b.model)) { b.clear(); return true; }
            refresh(b,!blocked.contains(b.host.getWorld().getUID()));
            return false;
        });
    }
    @EventHandler public void join(PlayerJoinEvent event) {
        loaded.remove(event.getPlayer());
        fallback(event.getPlayer().getWorld());
        if(local)Bukkit.getScheduler().runTaskLater(this,()->offer(event.getPlayer()),10L);
    }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void entering(PlayerTeleportEvent event) {
        if(event.getTo()!=null && !event.getFrom().getWorld().equals(event.getTo().getWorld())
                && !loaded.contains(event.getPlayer()))fallback(event.getTo().getWorld());
    }
    @EventHandler(priority=EventPriority.MONITOR)
    public void respawn(PlayerRespawnEvent event) {
        if(!loaded.contains(event.getPlayer()))fallback(event.getRespawnLocation().getWorld());
    }
    @EventHandler public void changedWorld(PlayerChangedWorldEvent event) {
        sync();
    }
    @EventHandler public void quit(PlayerQuitEvent event) {
        loaded.remove(event.getPlayer());
        pendingOrLoaded.remove(event.getPlayer());
    }
    @EventHandler public void status(PlayerResourcePackStatusEvent event) {
        if (!PACK.equals(event.getID()) || (local&&!pendingOrLoaded.getOrDefault(event.getPlayer(),false))) return;
        if(local)switch(event.getStatus()){
            case DECLINED, FAILED_DOWNLOAD, INVALID_URL, FAILED_RELOAD, DISCARDED ->
                    pendingOrLoaded.put(event.getPlayer(),false);
            default -> {}
        }
        if (event.getPlayer().isOnline() && event.getStatus()==PlayerResourcePackStatusEvent.Status.SUCCESSFULLY_LOADED)
            loaded.add(event.getPlayer());
        else loaded.remove(event.getPlayer());
        sync();
    }
    // Guard runs at LOWEST. Core consumes managed Vanilla damage at HIGH.
    // This observes a swing, never a hit confirmation.
    @EventHandler(priority=EventPriority.LOW,ignoreCancelled=true)
    public void attack(EntityDamageByEntityEvent event) {
        if (event.getDamager() instanceof Husk host) cue(host,"attack");
    }
    @Override public void cue(Husk host,String clip) {
        Binding b=tracked.get(host.getUniqueId());
        if(b!=null && !ValtheraHost.owns(host,b.model)){b.clear();tracked.remove(host.getUniqueId());return;}
        if (b!=null && b.tracker!=null && !b.tracker.isClosed()) {
            boolean accepted=b.tracker.animate(clip);
            if (Boolean.getBoolean("valthera.visual.trace"))
                getLogger().info("attack-signal "+b.host.getUniqueId()+" accepted="+accepted+" clip="+clip);
        }
    }
}
