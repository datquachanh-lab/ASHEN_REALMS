package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class PathProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.path") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                boolean warm=Boolean.getBoolean("qa.warm");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var givers=field(adapter,"givers");
                var rules=(Valthera)field(adapter,"rules");
                var journal=(ValtheraJournal)field(givers,"journal");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(ids.size()==2 && !ids.getFirst().equals(ids.getLast()),"owners");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var id=ids.getFirst();
                        var wrong=journal.visit(id,1,"npc_world_01_blacksmith").join();
                        check(wrong.completed()==(warm?5:4) && wrong.guardianDefeated() && wrong.award()==null
                                && wrong.passageOpen()==warm && journal.hasFloorTwoAccess(id,1).join()==warm,"wrong desk");
                        var hint=(String)call(givers,"guide",new Class<?>[]{Valthera.class,ValtheraJournal.Visit.class},rules,wrong);
                        check(warm?hint.contains("Sylvaris"):hint.contains("Vance") && !hint.contains("Shift"),"guide");
                        var reward=journal.visit(id,1,"npc_world_01_gatekeeper").join();
                        check(reward.completed()==5 && reward.passageOpen() && reward.floorTwoOpen()
                                && (warm?reward.award()==null:reward.award().gold()==750)
                                && journal.hasFloorTwoAccess(id,1).join(),"reward");
                        var gather=journal.visit(ids.getLast(),1,"npc_world_01_quest").join();
                        check(gather.completed()==1 && (warm?gather.award()==null:gather.award().gold()==150)
                                && gather.supplies().equals(List.of(new ValtheraJournal.Supply("mat_floor_01",7,4),
                                        new ValtheraJournal.Supply("mat_floor_02",1,2))),"wallet "+gather.supplies());
                        getLogger().info("path-verified warm="+warm+" owner="+id+" generation=1 wrong="+wrong.completed()
                                +" claimed="+(reward.award()!=null)+" second="+ids.getLast()+" wallet=7/4,1/2 hint="+hint);
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("path-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("path-finished");}
        },60);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"path-failed",t);}
}
