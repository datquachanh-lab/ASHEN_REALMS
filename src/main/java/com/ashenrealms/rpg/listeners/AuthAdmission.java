package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.AshenRPG;
import java.lang.reflect.Method;
import java.util.function.Consumer;
import java.util.logging.Level;
import net.kyori.adventure.text.Component;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.event.server.PluginDisableEvent;
import org.bukkit.plugin.Plugin;

/** Optional AuthMe v3 bridge. Only a positive event AND a live API check may open a connection. */
public final class AuthAdmission implements Listener {
    private final AshenRPG core;
    private final Plugin auth;
    private final Consumer<Player> open;
    private final Consumer<Player> close;
    private final LoginGate<Player> gate=new LoginGate<>();
    private Method authenticated;
    private Object api;
    private boolean failed;

    public AuthAdmission(AshenRPG core,Consumer<Player> open,Consumer<Player> close){
        this.core=core;
        this.open=open;
        this.close=close;
        var manager=core.getServer().getPluginManager();
        auth=manager.getPlugin("AuthMe");
        if(auth==null && !core.getConfig().getBoolean("authme-required",false))return;
        manager.registerEvents(this,core);
        try{
            if(auth==null || !auth.isEnabled())throw new IllegalStateException("AuthMe unavailable");
            var type=auth.getClass().getClassLoader().loadClass("fr.xephi.authme.api.v3.AuthMeApi");
            api=java.util.Objects.requireNonNull(type.getMethod("getInstance").invoke(null));
            authenticated=type.getMethod("isAuthenticated",Player.class);
            if(authenticated.getReturnType()!=boolean.class)throw new IllegalStateException("Invalid AuthMe API");
            hook("LoginEvent",true);
            hook("RestoreSessionEvent",true);
            hook("LogoutEvent",false);
            core.getServer().getScheduler().runTaskTimer(core,this::tick,1L,1L);
            core.getLogger().info("AuthMe admission active: login signal and API verification required.");
        }catch(ReflectiveOperationException|RuntimeException|LinkageError ex){fail(ex);}
    }
    public boolean guarded(){return auth!=null||failed;}
    public java.util.function.BooleanSupplier access(Player player){
        if(!guarded())return ()->true;
        if(failed || !core.getServer().isPrimaryThread())return ()->false;
        return gate.access(player);
    }
    public boolean allowed(Player player){
        if(!guarded())return true;
        if(!core.getServer().isPrimaryThread())return false;
        return gate.permit(player,()->current(player) && verified(player),
                ()->core.getServer().getScheduler().runTask(core,()->end(player)));
    }
    private boolean current(Player player){
        return player.isOnline() && core.getServer().getPlayer(player.getUniqueId())==player;
    }
    private void hook(String name,boolean positive)throws ReflectiveOperationException{
        var type=auth.getClass().getClassLoader().loadClass("fr.xephi.authme.events."+name).asSubclass(Event.class);
        var getter=type.getMethod("getPlayer");
        core.getServer().getPluginManager().registerEvent(type,this,EventPriority.MONITOR,(listener,event)->{
            if(!type.isInstance(event))return;
            try{
                Player player=(Player)getter.invoke(event);
                Runnable handle=()->{
                    if(positive)gate.signal(player);
                    else if(gate.retire(player))end(player);
                };
                if(core.getServer().isPrimaryThread())handle.run();
                else core.getServer().getScheduler().runTask(core,handle);
            }catch(ReflectiveOperationException|RuntimeException|LinkageError ex){
                core.getServer().getScheduler().runTask(core,()->fail(ex));
            }
        },core,true);
    }
    @EventHandler(priority=EventPriority.LOWEST)
    public void join(PlayerJoinEvent event){
        Player player=event.getPlayer();
        if(failed){end(player);return;}
        gate.join(player);
    }
    @EventHandler(priority=EventPriority.LOWEST)
    public void quit(PlayerQuitEvent event){gate.retire(event.getPlayer());}
    @EventHandler
    public void disabled(PluginDisableEvent event){
        if(event.getPlugin()==auth)fail(new IllegalStateException("AuthMe disabled"));
    }
    private void fail(Throwable ex){
        if(failed)return;
        failed=true;
        core.getLogger().log(Level.SEVERE,"AuthMe unavailable. Blocking RPG admission.",ex);
        for(Player p:gate.connections())if(gate.retire(p))end(p);
    }
    private boolean verified(Player p){
        if(failed || !auth.isEnabled())return false;
        try{return Boolean.TRUE.equals(authenticated.invoke(api,p));}
        catch(ReflectiveOperationException|RuntimeException|LinkageError ex){fail(ex);return false;}
    }
    private void tick(){
        if(failed)return;
        for(Player p:gate.connections()){
            boolean current=current(p);
            var action=gate.check(p,current,!failed && auth.isEnabled(),current && verified(p));
            if(action==LoginGate.Action.REVOKE)end(p);
            if(action==LoginGate.Action.OPEN){
                try{open.accept(p);}
                catch(RuntimeException ex){
                    core.getLogger().log(Level.SEVERE,"RPG admission failed",ex);
                    if(gate.retire(p))end(p);
                }
            }
        }
    }
    private void end(Player player){
        try{close.accept(player);}
        finally{
            if(current(player))player.kick(Component.text("Phiên xác thực đã kết thúc. Vui lòng kết nối lại."));
        }
    }
}
