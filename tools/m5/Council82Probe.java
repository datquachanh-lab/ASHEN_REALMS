package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.CouncilSeason;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import com.ashenrealms.rpg.world.valthera.FactionReputation;
import org.bukkit.*;
import org.bukkit.block.Lectern;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.logging.Level;

public final class Council82Probe extends JavaPlugin {
    private static void check(boolean ok,String reason){if(!ok)throw new AssertionError(reason);}
    private static Object field(Object obj,String name)throws Exception{
        var f=obj.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(obj);
    }
    private static void desk(String world,int x,int z){
        var w=Bukkit.getWorld(world);
        check(w!=null,world);
        var b=w.getBlockAt(x,100,z);
        check(b.getState() instanceof Lectern desk && desk.getSnapshotInventory().isEmpty(),world+" "+x+" "+z+" "+b.getType());
        boolean access=false;
        for(int i:new int[]{1,-1}){
            if(w.getBlockAt(x,99,z+i).getType().isSolid() && w.getBlockAt(x,100,z+i).isPassable()
                    && w.getBlockAt(x,101,z+i).isPassable())access=true;
        }
        check(access,"approach "+world+" "+x+" "+z);
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit82","server"))
                        && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                        && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var skills=field(core.getCombat(),"skills");
                var givers=field(field(skills,"valthera"),"givers");
                check(field(skills,"recovery")!=null && field(givers,"reputation")!=null
                        && field(givers,"surge")!=null,"services");
                check(new Cycle("sandbox-82",2).equals(field(givers,"cycle")),"cycle");
                var season=(CouncilSeason)field(givers,"season");
                for(var e:Ending.values()){
                    check(season.enabled(e) && !season.active(e),e.name());
                    desk(TowerPortal.FINALE,e.altarX(),-12);
                    check(Altar.at(TowerPortal.FINALE,e.altarX(),100,-12).choice()==e,e.name());
                }
                for(var f:Faction.values()){
                    int x=-15+6*f.ordinal();
                    desk(TowerPortal.HUB,x,-24);
                    check(Altar.at(TowerPortal.HUB,x,100,-24).faction()==f,f.name());
                }
                for(int i=1;i<=7;i++){
                    int x=6*(i-4);
                    desk(TowerPortal.HUB,x,-32);
                    check(FactionReputation.desk(TowerPortal.HUB,x,100,-32)==i,"floor "+i);
                }
                check(Ending.values().length==4 && Faction.values().length==6,"coverage");
                check(!core.getDatabaseManager().requiresReconciliation(),"database");
                getLogger().info("summit82 verified endings=4 active=0 factions=6 reputation=7");
            }catch(Throwable e){getLogger().log(Level.SEVERE,"summit82 failed",e);}
        },60);
    }
}
