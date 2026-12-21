package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.block.data.BlockData;
import org.bukkit.entity.Villager;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.Path;
import static qa.BossHealthProbe.*;

/** A/B/A on a disposable QA copy. Replace only three ordinary blocks, then restore. */
public final class GiverpadProbe extends JavaPlugin {
    private Object g;
    private Map<Valthera.Giver,Villager> active;
    private void refresh(World w, List<Location> positions){
        call(g,"refresh",new Class<?>[]{World.class,List.class},w,positions);
    }
    private void sample(World w, Valthera.Giver n){
        var center=new Location(w,n.x()+.5,n.y(),n.z()+.5);
        var viewers=List.of(center);
        for(int x=(n.x()-3)>>4;x<=((n.x()+3)>>4);x++)
            for(int z=(n.z()-3)>>4;z<=((n.z()+3)>>4);z++)
                check(w.isChunkLoaded(x,z)||w.loadChunk(x,z,false),"unloaded");
        refresh(w,viewers);
        check(active.isEmpty(),"not absent before "+n.id());
        Map<Block,BlockData> original=new LinkedHashMap<>();
        for(int i=-1;i<=1;i++){
            Block b=w.getBlockAt(n.x(),n.y()+i,n.z());
            check(Set.of(Material.AIR,Material.GRASS_BLOCK,Material.DIRT,Material.STONE,Material.BEDROCK).contains(b.getType()),"unexpected "+b);
            original.put(b,b.getBlockData());
        }
        try{
            for(Block b:original.keySet())b.setType(b.getY()<n.y()?Material.STONE:Material.AIR,false);
            Set<UUID> ids=new HashSet<>();
            for(int i=0;i<2;i++){
                refresh(w,viewers);
                var v=active.get(n);
                check(active.size()==1 && v!=null && v.isValid() && !v.isPersistent() && ids.add(v.getUniqueId()),"arrival");
                check(v.getLocation().distanceSquared(center)<1e-8,"other position");
                refresh(w,viewers);
                check(active.size()==1 && active.get(n)==v && v.isValid(),"refresh");
                refresh(w,List.of());
                check(active.isEmpty() && !v.isValid(),"departure");
            }
        }finally{
            refresh(w,List.of());
            original.forEach((b,d)->b.setBlockData(d,false));
        }
        original.forEach((b,d)->check(b.getBlockData().equals(d),"restore"));
        refresh(w,viewers);
        check(active.isEmpty(),"still present after restore");
        getLogger().info("giverpad-row "+w.getName()+" "+n.id()+" "+n.x()+","+n.y()+","+n.z()+" "+original.values().stream().map(d->d.getMaterial().name()).toList());
    }
    @SuppressWarnings("unchecked")
    private void run(){
        try{
            check(Boolean.getBoolean("qa.giverpad") && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1")
                && Bukkit.getPort()==25755 && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_sealroute","giverpad","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            g=field(field(field(core.getCombat(),"skills"),"valthera"),"givers");
            active=(Map<Valthera.Giver,Villager>)field(g,"active");
            for(int floor:List.of(2,3,5,6,7)){
                var name=TowerPortal.FLOORS.get(floor-1);
                var w=Objects.requireNonNull(Bukkit.getWorld(name));
                var sites=switch(floor){
                    case 2 -> ((Sylvaris)field(g,"forest")).givers();
                    case 3 -> ((Khazrund)field(g,"mines")).givers();
                    default -> ((FrontierRoute)field(g,"route")).world(name).givers();
                };
                check(sites.size()==3,"roster");
                for(var n:sites)sample(w,n);
            }
            getLogger().info("giverpad-verified warm="+Boolean.getBoolean("qa.warm"));
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"giverpad-failed",e);}
        finally{getLogger().info("giverpad-finished");}
    }
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::run,50);}
}
