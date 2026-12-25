package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.*;
import java.nio.file.Path;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;

public final class Lair139Probe extends JavaPlugin {
    private static Object read(Object owner,String name)throws Exception{
        var field=owner.getClass().getDeclaredField(name);
        field.setAccessible(true);
        return Objects.requireNonNull(field.get(owner));
    }
    private static void check(boolean ok,String msg){if(!ok)throw new IllegalStateException(msg);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Exception ex){getLogger().log(java.util.logging.Level.SEVERE,"Lair139 failed",ex);}
        },50);
    }
    private void verify()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_lair139","server"))
                && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25757 && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var adapter=read(read(core.getCombat(),"skills"),"valthera");
        var rules=(Valthera)read(adapter,"rules");
        var lairs=(ValtheraLairs)read(adapter,"lairs");
        var upper=adapter.getClass().getDeclaredMethod("upper",World.class);
        upper.setAccessible(true);
        int tested=0;
        for(int f=1;f<=7;f++){
            var w=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FLOORS.get(f-1)));
            var region=(UpperHunts)upper.invoke(adapter,w);
            check((f==1)==(region==null),"roster");
            var atlas=f==1?rules.atlas():region.atlas();
            for(var den:f==1?rules.lairs():region.lairs()){
                int slot=BossFragments.index(f,den.mob());
                for(int x=(den.x()-10)>>4;x<=(den.x()+10)>>4;x++)
                    for(int z=(den.z()-10)>>4;z<=(den.z()+10)>>4;z++)
                        check(w.loadChunk(x,z,false),"missing terrain "+den.mob());
                var pos=new Valthera.Point(den.x()+31.5,den.z()+.5);
                var territory=atlas.territory(pos.x(),pos.z());
                check(territory!=null && den.mob().equals(territory.mob()),"territory "+den.mob());
                var hunter=new Visitor(new Viewer(pos,den.y(),true),territory.mob(),Set.of(slot)).forBoss(f,den.mob());
                var locked=new Visitor(new Viewer(pos,den.y(),true),territory.mob(),Set.of(slot%4+1)).forBoss(f,den.mob());
                var edge=new Viewer(den.center(),den.y(),false);
                java.util.function.Function<List<Viewer>,Optional<Location>> site=people->region==null
                        ?lairs.site(w,den,people):lairs.upperSite(w,region,den,people);
                check(site.apply(List.of(locked)).isEmpty(),"locked "+den.mob());
                var actual=site.apply(List.of(hunter,locked)).orElseThrow(()->new IllegalStateException("no site "+den.mob()));
                check(site.apply(List.of(hunter,edge)).isEmpty(),"spawn proximity "+den.mob());
                var clock=new ValtheraPresence();
                var p=new Valthera.Point(actual.getX(),actual.getZ());
                check(!clock.expired(0,rules,p,List.of(hunter,locked))
                        && !clock.expired(1,rules,p,List.of(locked))
                        && clock.expired(1+rules.idleTicks(),rules,p,List.of(locked)),"presence");
                getLogger().info("SITE139 "+den.mob()+" "+actual.getBlockX()+" "+actual.getBlockY()+" "+actual.getBlockZ());
                tested++;
            }
        }
        check(tested==28,"site count");
        getLogger().info("Lair139 verified 28 loaded sites with synthetic viewers");
    }
}
