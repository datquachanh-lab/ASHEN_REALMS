package com.ashenrealms.valtheravisuals;

import com.ashenrealms.rpg.world.valthera.ValtheraHost;
import com.ashenrealms.rpg.world.MobModels;
import kr.toxicity.model.api.BetterModel;
import kr.toxicity.model.api.bukkit.platform.BukkitAdapter;
import kr.toxicity.model.api.tracker.EntityTracker;
import org.bukkit.Bukkit;
import com.ashenrealms.rpg.world.valthera.ValtheraHealth;
import kr.toxicity.model.api.animation.AnimationIterator;
import kr.toxicity.model.api.animation.AnimationModifier;
import org.bukkit.entity.TextDisplay;
import net.kyori.adventure.text.Component;
import static net.kyori.adventure.text.format.NamedTextColor.*;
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
    private boolean expedition;
    private UUID expeditionId=com.ashenrealms.rpg.gui.RoyalUi.REGALIA_PACK;
    private boolean stopping;
    private final Map<UUID,Binding> tracked = new HashMap<>();
    private final Set<String> verified=new HashSet<>();
    private static final AnimationModifier LOOP=AnimationModifier.builder().type(AnimationIterator.Type.LOOP).build();
    private static final AnimationModifier ACTION=AnimationModifier.builder().type(AnimationIterator.Type.PLAY_ONCE).override(true).build();
    private final class Binding {
        final int max;
        TextDisplay label;
        boolean nameVisible;
        String motion="";
        double x,z,previous;
        int sampled,actionStart;
        boolean acting;
        long displayed=-1;
        final Husk host;
        final String model;
        EntityTracker tracker;
        boolean failed;
        Binding(Husk host,String model,int max) { this.host=host; this.model=model; this.max=max; }
        void clear() {
            if(label!=null){
                label.remove();
                label=null;
                if(host.isValid() && nameVisible)host.setCustomNameVisible(true);
            }
            var old=tracker;
            tracker=null;
            motion="";
            acting=false;
            displayed=-1;
            if(old!=null)release(old);
        }
        void update(){
            var at=host.getLocation();
            int now=Bukkit.getCurrentTick();
            if(acting && now-actionStart>=10)acting=false;
            if(max>0){
                double body=host.getAttribute(org.bukkit.attribute.Attribute.MAX_HEALTH).getValue();
                double hp=new ValtheraHealth(max,body).logical(Math.min(host.getHealth(),body));
                var top=at.clone().add(0,host.getHeight()+0.45,0);
                if(label==null || !label.isValid()){
                    if(label==null)nameVisible=host.isCustomNameVisible();
                    label=host.getWorld().spawn(top,TextDisplay.class,t->{
                        t.setPersistent(false);
                        t.setBillboard(org.bukkit.entity.Display.Billboard.CENTER);
                        t.setShadowed(true);
                        t.setSeeThrough(false);
                        t.setTeleportDuration(3);
                        t.setViewRange(.55f);
                    });
                    if(!label.isValid())throw new IllegalStateException("Missing HP label");
                    host.setCustomNameVisible(false);
                    displayed=-1;
                }else if(label.getLocation().distanceSquared(top)>.0025)label.teleport(top);
                long current=Math.max(1,Math.round(hp));
                if(current!=displayed){
                    int bars=Math.max(1,(int)Math.ceil(hp*12/max));
                    label.text(Component.empty().color(GOLD).append(Objects.requireNonNullElse(host.customName(),Component.text(model)))
                            .append(Component.newline()).append(Component.text("|".repeat(bars),RED))
                            .append(Component.text("|".repeat(12-bars),DARK_GRAY))
                            .append(Component.text(" "+current+"/"+max,WHITE)));
                    displayed=current;
                }
                if(previous>hp){
                    host.getWorld().spawnParticle(org.bukkit.Particle.CRIT,at.clone().add(0,host.getHeight()/2,0),5,.25,.25,.25,.08);
                    if(!acting)cue(host,"hurt");
                }
                previous=hp;
            }
            double speed=Math.hypot(at.getX()-x,at.getZ()-z)/Math.max(1,now-sampled);
            x=at.getX(); z=at.getZ(); sampled=now;
            if(acting)return;
            String next=speed>.10?"run":speed>.015?"walk":"idle";
            if(!motion.equals(next)){
                if(!motion.isEmpty())tracker.stopAnimation(bone->true,motion);
                motion=next;
                if(!tracker.animate(next,LOOP) && !next.equals("idle")){
                    motion="idle";
                    tracker.animate(motion,LOOP);
                }
            }
        }
    }

    private void release(EntityTracker old){
        if(old.isClosed())return;
        try{ old.despawn(); }
        catch(RuntimeException ex){ getLogger().warning("Tracker despawn failed: "+ex); }
        try{ if(!old.isClosed())old.close(); }
        catch(RuntimeException ex){ getLogger().warning("Tracker close failed: "+ex); }
    }
    private void detach(org.bukkit.entity.Entity entity){
        if(!(entity instanceof Husk))return;
        var b=tracked.get(entity.getUniqueId());
        if(b==null || b.host!=entity || !tracked.remove(entity.getUniqueId(),b))return;
        var old=b.tracker;
        b.clear();
        if(old!=null && !stopping)Bukkit.getScheduler().runTask(this,()->release(old));
    }
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void death(org.bukkit.event.entity.EntityDeathEvent event){detach(event.getEntity());}
    @EventHandler(priority=EventPriority.MONITOR)
    public void remove(org.bukkit.event.entity.EntityRemoveEvent event){detach(event.getEntity());}

    @Override public void onEnable() {
        var core=(com.ashenrealms.rpg.AshenRPG)Objects.requireNonNull(Bukkit.getPluginManager().getPlugin("AshenRPG"));
        expedition=core.expeditionUrl()!=null;
        var packInfo=Bukkit.getServer().getServerResourcePack();
        if(packInfo!=null && core.isRegaliaPack(packInfo.getId()) &&
                (com.ashenrealms.rpg.gui.ExpeditionPack.SHA1.equalsIgnoreCase(packInfo.getHash()) ||
                "89e39b50fb91e93fd8afc38ca8d3dc456c5db297".equalsIgnoreCase(packInfo.getHash()))){
            expedition=true;
            expeditionId=packInfo.getId();
            getLogger().info("Using pinned server.properties Expedition pack");
        }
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
        Bukkit.getScheduler().runTaskTimer(this,this::sync,4L,4L);
        if(expedition){
            getLogger().info("Using Core Expedition 132 pack status");
            return;
        }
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
            p.addResourcePack(PACK,pack.url(),pack.hash(),"Ashen Realms â€¢ QuÃ¡i Tháº¥t Giá»›i",false);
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

    @Override public void attach(Husk h,String name) { attach(h,name,0); }
    @Override public void attach(Husk h,String name,int max) {
        if (!ValtheraHost.owns(h,name) || !verified.contains(name)){
            getLogger().warning("Missing or forbidden model "+name+" in "+h.getWorld().getName());
            return;
        }
        Binding b=new Binding(h,name,max);
        if (tracked.putIfAbsent(h.getUniqueId(),b)==null)
            refresh(b,loaded.containsAll(h.getWorld().getPlayers()));
    }

    // A tracker belongs to one host and is shared by viewers of that host.
    private void fallback(World world) {
        for(var b:tracked.values())if(b.host.getWorld().equals(world))b.clear();
    }
    private void refresh(Binding b,boolean visible) {
        if (!visible) { b.clear(); return; }
        if (b.failed) return;
        try {
            if(b.tracker!=null){
                if(b.tracker.isClosed())b.clear();
                else { b.update(); return; }
            }
            if (BetterModel.registry(b.host.getUniqueId()).filter(r->!r.trackers().isEmpty()).isPresent()) {
                b.failed=true;
                return;
            }
            var model=BetterModel.model(b.model).orElseThrow();
            b.tracker=model.create(BukkitAdapter.adapt(b.host));
            if (!b.tracker.registry().hitBoxes().isEmpty()) throw new IllegalStateException("Unexpected hitbox");
            b.x=b.host.getLocation().getX();
            b.z=b.host.getLocation().getZ();
            b.sampled=Bukkit.getCurrentTick();
            b.previous=0;
            b.update();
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
        if(local && !expedition)Bukkit.getScheduler().runTaskLater(this,()->offer(event.getPlayer()),10L);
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
    @EventHandler(priority=EventPriority.MONITOR) public void status(PlayerResourcePackStatusEvent event) {
        if(expedition){
            if(!expeditionId.equals(event.getID()))return;
            var p=event.getPlayer();
            if(p.isOnline() && Bukkit.getPlayer(p.getUniqueId())==p && com.ashenrealms.rpg.gui.RoyalUi.regalia(p))
                loaded.add(p);
            else loaded.remove(p);
            sync();
            return;
        }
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
            boolean accepted=b.tracker.animate(clip,ACTION);
            if(accepted){b.acting=true;b.actionStart=Bukkit.getCurrentTick();}
            if (Boolean.getBoolean("valthera.visual.trace"))
                getLogger().info("attack-signal "+b.host.getUniqueId()+" accepted="+accepted+" clip="+clip);
        }
    }
}
