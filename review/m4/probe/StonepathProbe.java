package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.*;
import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class StonepathProbe extends JavaPlugin {
    boolean warm=Boolean.getBoolean("qa.warm");
    void finish(Throwable error){
        if(error!=null)getLogger().log(java.util.logging.Level.SEVERE,"stonepath-failed",error);
        else getLogger().info("stonepath-verified warm="+warm);
        getLogger().info("stonepath-finished");
    }
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,()->{
        try{
            check(Boolean.getBoolean("qa.stonepath")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getPort()==25755
                    &&Bukkit.getOnlinePlayers().isEmpty()&&Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_stonepath","play","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var a=field(field(core.getCombat(),"skills"),"valthera");
            var rules=(Valthera)field(a,"rules");
            var route=(FrontierRoute)field(a,"route");
            var journal=(ValtheraJournal)field(field(a,"givers"),"journal");
            var loot=(ValtheraLoot)field(a,"loot");
            var guides=(Map<?,?>)field(a,"guides");
            for(int k=0;k<7;k++){
                var name=TowerPortal.FLOORS.get(k);
                var menu=(HuntDirectory)guides.get(name);
                var atlas=k==0?rules.atlas():((UpperHunts)call(a,"upper",new Class[]{World.class},Bukkit.getWorld(name))).atlas();
                for(int i=0;i<6;i++){
                    var p=atlas.waypoint(i).orElseThrow();
                    for(var proof:ForgeCheck.values()){
                        var visit=new Visit(2,null,Map.of(),0,0,atlas.low(i),50,false,false,false,false,false,List.of(),null,proof);
                        var lines=menu.questRoute(visit,p.x()+.5,p.z()+.5,Map.of(),core.getItemRegistry());
                        if(proof!=ForgeCheck.NOT_PROVEN)check(lines.isEmpty(),"unexpected tip");
                        else{
                            check(lines.size()==2&&lines.getFirst().contains("đá T"+Math.min(6,k+1)+" để nâng lên T"+Math.min(7,k+2))
                                &&lines.getLast().contains("% mỗi lần hạ"),"stone "+lines);
                            getLogger().info("stonepath-case "+(k+1)+" "+(i+1)+" "+lines);
                        }
                    }
                }
            }
            var id=UUID.fromString(Files.readAllLines(Path.of("owners.txt")).getFirst());
            var first=(HuntDirectory)guides.get(TowerPortal.FLOORS.getFirst());
            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                try{
                    var q=rules.quests();
                    if(!warm){
                        check(journal.visit(id,1,q.giver(1)).join().completed()==1,"accept");
                        for(int n=0;n<160;n++){
                            var v=journal.inspect(id,1,1,route.forest(),route).join();
                            if(q.readyToReturn(v))break;
                            var event=UUID.nameUUIDFromBytes(("stonepath/"+n).getBytes(java.nio.charset.StandardCharsets.UTF_8));
                            var kill=new ValtheraLoot.Kill(event,id,1,"valthera_ashen_wolf",Math.min(3,v.level()),v.level());
                            check(loot.settle(kill).join().creditedNow(),"kill");
                        }
                        check(journal.visit(id,1,q.giver(2)).join().completed()==2,"turn in");
                    }
                    var state=journal.inspect(id,1,1,route.forest(),route).join();
                    check(state.completed()==2&&state.forgeCheck()==ForgeCheck.NOT_PROVEN&&state.award()==null,"step");
                    check(journal.visit(id,1,q.giver(3)).join().award()==null,"early forge");
                    var after=journal.inspect(id,1,1,route.forest(),route).join();
                    check(after.completed()==state.completed()&&after.gold()==state.gold()&&after.level()==state.level()
                            &&after.forgeCheck()==state.forgeCheck()&&after.award()==null,"read drift");
                    Bukkit.getScheduler().runTask(this,()->{
                        try{
                            var lines=first.questRoute(state,95.5,175.5,Map.of(),core.getItemRegistry());
                            check(lines.size()==2&&first.townRoute(state,95.5,175.5).isEmpty(),"premature hand-in");
                            getLogger().info("stonepath-quest "+state.level()+" "+state.gold()+" "+lines);
                            finish(null);
                        }catch(Throwable t){finish(t);}
                    });
                }catch(Throwable t){finish(t);}
            });
        }catch(Throwable t){finish(t);}
    },60);}
}
