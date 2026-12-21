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

public final class SealrouteProbe extends JavaPlugin {
    private int index;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::next,50);}
    private void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"sealroute-failed",e);
        getLogger().info("sealroute-finished");
    }
    private void next(){
        try{
            check(Boolean.getBoolean("qa.sealroute") && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1"),"sandbox");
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
                        check(guide.sealRoute(v,0,0).isEmpty(),"already sealed");
                        var pending=new ValtheraJournal.Visit(4,null,Map.of(),0,0,v.level(),v.requiredLevel(),false,false,false,true,false,List.of(),r);
                        int x=floor==1?95:0,z=floor==1?220:92;
                        var walk=guide.sealRoute(pending,x,floor==1?175:0);
                        check(walk.size()==2&&walk.getLast().contains("X "+x+" Y ")&&walk.getLast().endsWith("Z "+z+"."),"walk "+walk);
                        check(walk.getFirst().contains("("+(x+8)+", "+(floor==1?196:60)+") → ("+(x+8)+", "+z+")"),"bend");
                        check(guide.sealRoute(pending,x,z-4).equals(List.of(walk.getLast())),"past arch");
                        getLogger().info("sealroute-row "+index+" "+floor+" "+r.receipt()+" "+x+" "+z+" "+walk);
                        if(++index<49){next();return;}
                        getLogger().info("sealroute-verified warm="+Boolean.getBoolean("qa.warm"));
                        getLogger().info("sealroute-finished");
                    }catch(Throwable e){fail(e);}
                }));
        }catch(Throwable e){fail(e);}
    }
}
