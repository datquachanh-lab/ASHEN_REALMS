package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.Route;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import static qa.BossHealthProbe.*;

public final class DirectTowerProbe extends JavaPlugin {
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error direct",t);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{try{start();}catch(Throwable t){fail(t);}},140);
    }
    @SuppressWarnings("unchecked")
    private void start()throws Exception{
        check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                && Bukkit.getOnlinePlayers().isEmpty() && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var skills=field(core.getCombat(),"skills");
        var adapter=field(skills,"valthera");
        var rows=new ArrayList<CompletableFuture<Directory>>();
        try(var in=new java.io.BufferedReader(getTextResource("council-owners.txt"))){
            var ids=in.lines().map(UUID::fromString).toList();
            check(new HashSet<>(ids).size()==7 && ids.size()==7,"sample");
            for(var id:ids)rows.add((CompletableFuture<Directory>)call(adapter,"directory",new Class[]{UUID.class,long.class},id,1L));
        }
        CompletableFuture.allOf(rows.toArray(CompletableFuture[]::new)).whenComplete((v,error)->
            Bukkit.getScheduler().runTask(this,()->{
                try{
                    if(error!=null)throw new IllegalStateException(error);
                    var codec=GsonComponentSerializer.gson();
                    var routes=EnumSet.noneOf(Route.class);
                    int n=0;
                    for(var row:rows){
                        var data=row.join();
                        check(data.exits()==7,"final seal");
                        for(String key:TowerDirectory.DESTINATIONS){
                            var expected=Route.ETERNAL;
                            if(key.length()==1){
                                int f=Integer.parseInt(key);
                                var event=codec.deserialize(codec.serialize(TowerDirectory.floorLink(f))).clickEvent();
                                check(ClickEvent.runCommand("/ashen tower "+key).equals(event),"link");
                                key=event.value().split(" ")[2];
                                expected=TowerPortal.entryFor(TowerPortal.FLOORS.get(f-1));
                            }
                            var choice=TowerDirectory.direct(data,key,r->(boolean)call(skills,"routeAvailable",new Class[]{Route.class},r));
                            check(choice.target()!=null && choice.target().route==expected,"target "+key);
                            if(routes.add(expected))walk(expected);
                            n++;
                        }
                    }
                    check(n==63 && routes.size()==8 && Bukkit.getOnlinePlayers().isEmpty(),"coverage");
                    getLogger().info("survey-ended summit 63 directions");
                }catch(Throwable t){fail(t);}
            }));
    }
    private void walk(Route route)throws Exception{
        var next=NexusWalk.class.getDeclaredMethod("next",Route.class,int.class,int.class);
        next.setAccessible(true);
        var a=route.origin;
        var w=Objects.requireNonNull(Bukkit.getWorld(a.world()));
        int x=0,z=0,n=0,y=a.y();
        while(true){
            int k=(int)next.invoke(null,route,x,z);
            check(k>=0 && n<250,"blocked "+route);
            int u=k%121-60,v=k/121-60;
            if(u==x && v==z)break;
            check((u==x || v==z) && Math.abs(u-x)+Math.abs(v-z)<=6,"step");
            while(x!=u || z!=v){
                x+=Integer.signum(u-x);z+=Integer.signum(v-z);n++;
                check(w.isChunkLoaded(x>>4,z>>4) || w.loadChunk(x>>4,z>>4,false),"missing chunk");
                var ground=w.getBlockAt(x,y-1,z);
                check(!ground.isPassable() && !ground.isLiquid() && ground.getBoundingBox().getMaxY()==y
                        && w.getBlockAt(x,y,z).isEmpty() && w.getBlockAt(x,y+1,z).isEmpty()
                        && TowerPortal.route(a.world(),x,y,z)==null,"unsafe "+x+" "+z);
            }
        }
        check(x==a.x() && z==a.z()-3*Integer.signum(a.z()) && TowerPortal.route(a.world(),a.x(),y,a.z())==route,"approach");
        getLogger().info("direct-ok "+route+" steps="+n+" stop="+x+","+z+" gate="+a.x()+","+a.z());
    }
}
