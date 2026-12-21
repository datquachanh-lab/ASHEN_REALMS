package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.Valthera;
import com.ashenrealms.rpg.world.valthera.ValtheraHost;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

/** Sandbox only. No player or teleport simulation. */
public final class GateProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {
                World w=Bukkit.getWorld("floor_01_valthera");
                check(Boolean.getBoolean("qa.citygate") && "127.0.0.1".equals(Bukkit.getIp())
                    && Bukkit.getOnlinePlayers().isEmpty() && w!=null && w.getWorldType()==WorldType.FLAT,"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                check(core.getCombat().dawnwatchEnabled(),"toggle");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var stone=((Valthera)field(adapter,"rules")).waystone();
                check(stone.equals(new Valthera.Waystone(95,66,175)),"map");
                var method=Class.forName("com.ashenrealms.rpg.listeners.TrainingGate",true,core.getClass().getClassLoader())
                        .getDeclaredMethod("safeLanding",Location.class,Material.class);
                method.setAccessible(true);
                w.getChunkAtAsync(stone.x()>>4,stone.z()>>4,false).whenComplete((chunk,error)->Bukkit.getScheduler().runTask(this,()->{
                    try {
                        check(error==null && chunk!=null && Bukkit.isPrimaryThread(),"existing chunk");
                        Location at=new Location(w,stone.x()+.5,stone.y(),stone.z()+.5);
                        getLogger().info("citygate-blocks="+at.clone().subtract(0,1,0).getBlock().getType()+"/"
                                +at.getBlock().getType()+"/"+at.clone().add(0,1,0).getBlock().getType());
                        check((Boolean)method.invoke(null,at,Material.GOLD_BLOCK),"landing");
                        check(!(Boolean)method.invoke(null,at,Material.LODESTONE),"training marker");
                        check(!(Boolean)method.invoke(null,at.clone().add(.2,0,0),Material.GOLD_BLOCK),"off center");
                        check(!(Boolean)method.invoke(null,at.clone().add(0,1,0),Material.GOLD_BLOCK),"air");
                        var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
                        check(visuals!=null && ((java.util.Set<?>)field(visuals,"verified")).size()==23,"art manifest");
                        var bindings=(java.util.Map<?,?>)field(visuals,"tracked");
                        var roster=((Valthera)field(adapter,"rules")).registry();
                        int samples=0;
                        for(var def:roster.values()){
                            var host=ValtheraHost.spawn(core,new Location(w,95.5,85,175.5),def,def.minLevel());
                            try{
                                var binding=bindings.get(host.getUniqueId());
                                check(binding!=null && def.id().equals(field(binding,"model"))
                                    && field(binding,"tracker")!=null,"tracker "+def.id());
                                check(!ValtheraHost.owns(host,"sylvaris_ancient_forest_warden"),"foreign identity");
                                samples++;
                            }finally{host.remove();}
                        }
                        check(samples==23,"all models");
                        getLogger().info("citygate-trackers="+samples);
                        World nexus=Bukkit.createWorld(new WorldCreator("world_nexus").type(WorldType.FLAT).generateStructures(false));
                        check(nexus!=null && !nexus.getUID().equals(w.getUID()) && !nexus.getWorldFolder().equals(w.getWorldFolder()),"independent maps");
                        var home=nexus.getBlockAt(0,99,44);
                        try{
                            var def=roster.get("valthera_ash_boar");
                            ValtheraHost.spawn(core,new Location(nexus,0,100,44),def,def.minLevel());
                            throw new IllegalStateException("spawned in nexus");
                        }catch(IllegalArgumentException denied){check("Unsupported Valthera host".equals(denied.getMessage()),"wrong denial");}
                        check(home.getType()==Material.AIR,"empty test site");
                        var original=w.getBlockAt(0,99,44).getType();
                        home.setType(Material.GOLD_BLOCK,false);
                        var hubMethod=method.getDeclaringClass().getDeclaredMethod("safeLanding",Location.class,Material.class,String.class);
                        hubMethod.setAccessible(true);
                        Location dest=new Location(nexus,.5,100,44.5);
                        check((Boolean)hubMethod.invoke(null,dest,Material.GOLD_BLOCK,"world_nexus"),"hub marker");
                        check(!(Boolean)method.invoke(null,dest,Material.GOLD_BLOCK),"wrong map");
                        check(w.getBlockAt(0,99,44).getType()==original && original!=Material.GOLD_BLOCK,"world bleed");
                        getLogger().info("citygate-worlds="+w.getUID()+" nexus="+nexus.getUID());
                        getLogger().info("citygate-verified="+stone);
                    } catch(Throwable t){fail(t);return;}
                    getLogger().info("citygate-finished");
                }));
            } catch(Throwable t){fail(t);}
        },50);
    }
    private void fail(Throwable t){
        getLogger().log(java.util.logging.Level.SEVERE,"citygate-failed",t);
        getLogger().info("citygate-finished");
    }
}
