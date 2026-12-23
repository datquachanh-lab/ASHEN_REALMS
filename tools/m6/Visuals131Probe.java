package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.*;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;

public final class Visuals131Probe extends JavaPlugin {
    private Map<?,?> tracked;
    private Husk boss,boar,other;
    private TextDisplay tag,otherTag;
    private Object tracker;
    private int max;
    private static Object read(Object obj,String field)throws Exception{
        var f=obj.getClass().getDeclaredField(field);
        f.setAccessible(true);
        return Objects.requireNonNull(f.get(obj),field);
    }
    private static void check(boolean ok,String message){if(!ok)throw new IllegalStateException(message);}
    private void label(long value){
        String text=PlainTextComponentSerializer.plainText().serialize(tag.text());
        check(tag.isValid() && !tag.isPersistent() && text.endsWith(" "+value+"/"+max),text);
    }
    public void onEnable(){later(60);}
    private void later(int ticks){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{run(ticks);}catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"Visuals131 failed",e);}
        },ticks);
    }
    private void run(int phase)throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_visuals131","server"))
            && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25757
            && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getPluginManager().isPluginEnabled("NMinimap"),"sandbox");
        if(phase==60){
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var rules=(Valthera)read(read(read(core.getCombat(),"skills"),"valthera"),"rules");
            var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
            tracked=(Map<?,?>)read(visuals,"tracked");
            var w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
            for(int x=1;x<=3;x++)for(int z=-4;z<=-2;z++){
                check(w.isChunkGenerated(x,z),"chunk");
                w.addPluginChunkTicket(x,z,this);
            }
            var spec=rules.registry().get("valthera_fallen_guardian");
            max=spec.hp();
            var point=new Location(w,36.5,73,-42.5);
            boss=ValtheraHost.spawn(core,point,spec,spec.maxLevel());
            boar=ValtheraHost.spawnHunt(core,point.clone().add(3,0,0),rules.registry().get("valthera_ash_boar"),2);
            other=w.spawn(point.clone().add(-3,0,0),Husk.class);
            for(var h:List.of(boss,boar,other)){h.setGravity(false);h.setAI(false);}
            var b=tracked.get(boss.getUniqueId());
            tracker=read(b,"tracker");
            tag=(TextDisplay)read(b,"label");
            otherTag=(TextDisplay)read(tracked.get(boar.getUniqueId()),"label");
            check(max>1024 && boss.getHealth()==1024 && !tracked.containsKey(other.getUniqueId()),"scale");
            label(max);
            check("idle".equals(read(b,"motion")),"idle");
            visuals.cue(boar,"attack");
            check(Boolean.TRUE.equals(read(tracked.get(boar.getUniqueId()),"acting")),"attack clip");
            boss.setHealth(512);
            later(7);
        }else if(phase==7){
            label(Math.round(max*.5));
            check(Boolean.TRUE.equals(read(tracked.get(boss.getUniqueId()),"acting")),"hurt clip");
            check(otherTag.isValid() && other.isValid(),"other host");
            boss.setHealth(0);
            later(8);
        }else if(phase==8){
            check(boss.isDead() && !tag.isValid() && !tracked.containsKey(boss.getUniqueId()),"death");
            check(Boolean.TRUE.equals(tracker.getClass().getMethod("isClosed").invoke(tracker)),"tracker");
            check(other.isValid() && otherTag.isValid() && tracked.containsKey(boar.getUniqueId()),"isolation");
            boar.remove();
            later(6);
        }else{
            check(!otherTag.isValid() && !tracked.containsKey(boar.getUniqueId()) && other.isValid(),"remove");
            other.remove();
            getLogger().info("Visuals131 verified Guardian HP and isolated death cleanup max="+max);
        }
    }
}
