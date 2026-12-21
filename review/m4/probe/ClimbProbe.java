package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class ClimbProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.climb")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getOnlinePlayers().isEmpty(),"isolated");
                UUID owner=UUID.fromString(Files.readString(Path.of("owners.txt")).strip());
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var skills=field(core.getCombat(),"skills");
                var adapter=field(skills,"valthera");
                var route=(FrontierRoute)field(adapter,"route");
                var journal=(ValtheraJournal)field(field(adapter,"givers"),"journal");
                var arch=TowerPortal.Route.ETERNAL;
                check((boolean)call(skills,"routeAvailable",new Class[]{TowerPortal.Route.class},arch),"eternal arch");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var directory=journal.directory(owner,1,route.forest(),route).join();
                        check(directory.level()==50&&directory.exits()==7&&directory.proved(8)&&!directory.proved(9),"directory");
                        check(journal.finale(owner,1,route).join(),"final access");
                        for(int i=1;i<=7;i++){
                            var v=journal.inspect(owner,1,i,route.forest(),route).join();
                            check(v.level()==50&&v.passageOpen()&&v.guardianDefeated()&&v.completed()==5&&v.award()==null,"journal "+i);
                            check(v.firstGuardian()!=null&&!v.firstGuardian().creditedNow(),"previous clear");
                            getLogger().info("climb-proof "+i+" "+v.firstGuardian().receipt()+" "+v.gold());
                        }
                        getLogger().info("climb-verified warm="+Boolean.getBoolean("qa.warm")+" exits=7 finale=true");
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("climb-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("climb-finished");}
        },55);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"climb-failed",t);}
}
