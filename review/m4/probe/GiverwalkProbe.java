package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.Villager;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class GiverwalkProbe extends JavaPlugin {
    private static String label(Villager v){
        var c=v.customName();
        return c instanceof net.kyori.adventure.text.TextComponent t?t.content():"";
    }
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::run,50);}
    private static void refresh(Object g,World w,List<Location> viewers){
        call(g,"refresh",new Class<?>[]{World.class,List.class},w,viewers);
    }
    @SuppressWarnings("unchecked")
    private void run(){
        try{
            check(Boolean.getBoolean("qa.giverwalk") && Bukkit.getOnlinePlayers().isEmpty()
                    && Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var g=field(field(field(core.getCombat(),"skills"),"valthera"),"givers");
            var active=(Map<Valthera.Giver,Villager>)field(g,"active");
            for(String name:TowerPortal.FLOORS){
                var w=Objects.requireNonNull(Bukkit.getWorld(name));
                var sites=switch(TowerPortal.FLOORS.indexOf(name)){
                    case 0 -> ((Valthera)field(g,"rules")).givers();
                    case 1 -> ((Sylvaris)field(g,"forest")).givers();
                    case 2 -> ((Khazrund)field(g,"mines")).givers();
                    default -> ((FrontierRoute)field(g,"route")).world(name).givers();
                };
                check(sites.size()==3 && active.isEmpty(),"initial "+name);
                var viewers=new ArrayList<Location>();
                for(var n:sites){
                    viewers.add(new Location(w,n.x(),n.y(),n.z()));
                    for(int x=(n.x()-3)>>4;x<=((n.x()+3)>>4);x++)
                        for(int z=(n.z()-3)>>4;z<=((n.z()+3)>>4);z++)
                            if(!w.isChunkLoaded(x,z))w.loadChunk(x,z,false);
                }
                var names=sites.stream().map(Valthera.Giver::name).toList();
                var existing=w.getEntitiesByClass(Villager.class).stream().filter(v->names.stream().anyMatch(label(v)::startsWith)).toList();
                check(existing.isEmpty(),"surviving villager "+name);
                refresh(g,w,viewers);
                var first=Map.copyOf(active);
                refresh(g,w,viewers);
                check(active.equals(first) && new HashSet<>(active.values()).size()==active.size(),"duplicate");
                for(var n:sites){
                    var v=active.get(n);
                    String at="ABSENT";
                    if(v!=null){
                        var p=v.getLocation();
                        getLogger().info("giverwalk-state "+n.id()+" valid="+v.isValid()+" persistent="+v.isPersistent()
                                +" ai="+v.hasAI()+" collidable="+v.isCollidable()+" invulnerable="+v.isInvulnerable()
                                +" name="+v.getName()+" custom="+label(v));
                        check(v.isValid() && v.getWorld()==w && !v.isPersistent() && !v.hasAI() && !v.isCollidable()
                                && v.isInvulnerable() && label(v).startsWith(n.name()),"state "+n.id());
                        check(Math.abs(p.getBlockX()-n.x())<=3 && Math.abs(p.getBlockZ()-n.z())<=3
                                && Math.abs(p.getBlockY()-n.y())<=2,"offset");
                        check(w.getEntitiesByClass(Villager.class).stream().filter(a->label(a).startsWith(n.name())).count()==1,"count");
                        at=p.getBlockX()+","+p.getBlockY()+","+p.getBlockZ();
                    }
                    getLogger().info("giverwalk-row "+name+" "+n.id()+" "+at);
                }
                refresh(g,w,List.of());
                check(active.isEmpty() && first.values().stream().noneMatch(Villager::isValid),"departure");
            }
            getLogger().info("giverwalk-verified warm="+Boolean.getBoolean("qa.warm"));
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"giverwalk-failed",e);}
        finally{getLogger().info("giverwalk-finished");}
    }
}
