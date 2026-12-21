package qa;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.Path;
import java.util.function.Predicate;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.gui.TowerDirectory.Gate;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import static qa.BossHealthProbe.*;

public final class NexusProbe extends JavaPlugin {
    public void onEnable(){
        getServer().getScheduler().runTaskLater(this,()->{
            try{run();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",t);}
        },120L);
    }
    void run()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_towncity01","server"))
            && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755 && Boolean.getBoolean("qa.fit")
            && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var skills=field(core.getCombat(),"skills");
        check((boolean)call(field(skills,"valthera"),"usesV4Roads",new Class[]{}),"legacy");
        var w=Bukkit.getWorld(TowerPortal.HUB);
        var d=new Directory(50,7,0,false,0);
        Predicate<TowerPortal.Route> ready=r->(boolean)call(skills,"routeAvailable",new Class[]{TowerPortal.Route.class},r);
        var menu=TowerDirectory.create(d,ready,core.getItemRegistry());
        var disabled=TowerDirectory.create(d,r->false,core.getItemRegistry());
        var next=NexusWalk.class.getDeclaredMethod("next",Gate.class,int.class,int.class);
        next.setAccessible(true);
        int total=0;
        var starts=new ArrayList<int[]>();
        starts.add(new int[]{0,0});starts.add(new int[]{0,44});
        for(var gate:Gate.values()){
            var a=gate.route.origin;
            starts.add(new int[]{a.x(),a.z()-Integer.signum(a.z())*3});
        }
        for(var gate:Gate.values()){
            var a=gate.route.origin;
            int slot=(int)field(gate,"slot");
            check(ready.test(gate.route),"disabled "+gate);
            for(var inv:List.of(menu,disabled)){
                var holder=inv.getHolder(false);
                check((boolean)call(holder,"offers",new Class[]{Gate.class},gate)==(inv==menu),"offers");
                var lines=inv.getItem(slot).getItemMeta().lore();
                check(lines.stream().anyMatch(l->PlainTextComponentSerializer.plainText().serialize(l).contains("X "+a.x()+"   Y 100"))==(inv==menu),"menu "+gate);
            }
            var visited=new HashSet<Integer>();
            for(var start:starts){
                int x=start[0],z=start[1];
                for(int i=0;;i++){
                    check(i<500,"loop");
                    if(visited.add((x+60)*121+z+60)){
                        check(w.loadChunk(x>>4,z>>4,false),"missing");
                        check(w.getBlockAt(x,99,z).getType().isSolid() && w.getBlockAt(x,100,z).isEmpty()
                            && w.getBlockAt(x,101,z).isEmpty(),"blocked "+x+" "+z);
                        check(TowerPortal.route(w.getName(),x,100,z)==null,"wrong gate");
                    }
                    int k=(int)next.invoke(null,gate,x,z);
                    check(k>=0,"lost");
                    int dx=k%121-60-x,dz=k/121-60-z;
                    if(dx==0 && dz==0){
                        check(x==a.x() && z==a.z()-3*Integer.signum(a.z()),"approach");
                        total++;
                        break;
                    }
                    check(dx*dz==0,"diagonal");
                    x+=Integer.signum(dx);z+=Integer.signum(dz);
                }
            }
            getLogger().info("nexus-ok "+gate+" "+slot+" "+visited.size()+" "+starts.size());
        }
        check(total==80,"count");
        getLogger().info("survey-ended nexus=80");
    }
}
