package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.TowerPortal;
import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class PassageProbe extends JavaPlugin {
    private int index;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::next,50);}
    private void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"passage-failed",e);
        getLogger().info("passage-finished");
    }
    private void next(){
        try{
            check(Boolean.getBoolean("qa.passage") && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var adapter=field(field(core.getCombat(),"skills"),"valthera");
            var g=field(adapter,"givers");
            var journal=(ValtheraJournal)field(g,"journal");
            var route=(FrontierRoute)field(g,"route");
            int floor=index%7+1;
            UUID id=UUID.fromString(Files.readAllLines(Path.of("owners.txt")).get(index/7));
            journal.inspect(id,1,floor,route.forest(),route).whenComplete((v,error)->
                Bukkit.getScheduler().runTask(this,()->{
                    try{
                        if(error!=null)throw new IllegalStateException("read "+index,error);
                        var r=v.firstGuardian();
                        check(v.guardianDefeated()&&r!=null&&!r.creditedNow()&&v.award()==null,"proof");
                        var lines=(List<?>)call(adapter,"questLines",new Class[]{int.class,ValtheraJournal.Visit.class},floor,v);
                        check(lines.stream().filter(s->s.toString().contains("Thưởng lần thắng đầu")).count()==1,"history");
                        check(v.completed()==5 && v.passageOpen() && v.level()>=v.requiredLevel(),"seal "+index);
                        check(lines.contains("§aĐã ghi nhận Ấn tầng "+floor+"."),"confirmed "+index);
                        var world=TowerPortal.FLOORS.get(floor-1);
                        var guide=(HuntDirectory)((Map<?,?>)field(adapter,"guides")).get(world);
                        var skills=field(core.getCombat(),"skills");
                        var seen=new ArrayList<TowerPortal.Route>();
                        var hints=guide.passageHints(v,0,0,0,arch->{
                            seen.add(arch);
                            return (boolean)call(skills,"routeAvailable",new Class[]{TowerPortal.Route.class},arch);
                        });
                        check(!seen.isEmpty()&&seen.get(0).origin.world().equals(world),"return");
                        check(hints.size()==seen.size(),"status");
                        boolean home=seen.size()==2;
                        boolean onward=home&&!hints.get(1).contains("chưa hoạt động");
                        if(home){
                            var next=floor==7?TowerPortal.Route.ETERNAL:TowerPortal.entryFor(TowerPortal.FLOORS.get(floor));
                            check(seen.get(1)==next,"destination");
                            var a=next.origin;
                            if(onward)check(hints.get(1).endsWith("X "+a.x()+" Y "+a.y()+" Z "+a.z()),"destination xyz");
                        }else check(hints.get(0).contains("chưa hoạt động"),"offline");
                        getLogger().info("passage-row "+index+" "+floor+" "+r.receipt()+" "+home+" "+onward+" "+hints);
                        if(++index<49){next();return;}
                        getLogger().info("passage-verified warm="+Boolean.getBoolean("qa.warm"));
                        getLogger().info("passage-finished");
                    }catch(Throwable e){fail(e);}
                }));
        }catch(Throwable e){fail(e);}
    }
}
