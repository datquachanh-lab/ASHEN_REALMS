package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.Arch;
import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.block.data.BlockData;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class RefugeProbe extends JavaPlugin {
    private final Map<Block,BlockData> saved=new LinkedHashMap<>();
    private Object skills;
    private Block marker(Arch a){
        var w=Objects.requireNonNull(Bukkit.getWorld(a.world()));
        check(w.getWorldType()==WorldType.FLAT,"sandbox flat only");
        w.getChunkAt(a.x()>>4,a.z()>>4);
        var b=w.getBlockAt(a.x(),a.y()-1,a.z());
        for(int i=0;i<3;i++){
            Block part=b.getRelative(0,i,0);
            check(part.getType().isAir()||part.getType()==Material.GOLD_BLOCK||Set.of(Material.LODESTONE,Material.GRASS_BLOCK,Material.DIRT,Material.STONE).contains(part.getType()),"unexpected terrain "+part);
            saved.putIfAbsent(part,part.getBlockData());
            part.setType(i==0?Material.GOLD_BLOCK:Material.AIR,false);
        }
        return b;
    }
    private void expect(World origin,boolean trained,Arch target)throws Exception{
        var loc=(Location)call(skills,"sanctuary",new Class[]{World.class,boolean.class},origin,trained);
        check(target==null?loc==null:new Location(Bukkit.getWorld(target.world()),target.x()+.5,target.y(),target.z()+.5).equals(loc),"destination "+origin+" "+trained+" "+target+" actual="+loc);
    }
    private void verify()throws Exception{
        check(Boolean.getBoolean("qa.refuge")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox/m4_return/refuge-flat/server")),"sandbox root");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        skills=field(core.getCombat(),"skills");
        Object sanctuary=field(field(skills,"valthera"),"sanctuary");
        // Exercise the same resolver as PaperCombat.returnToNexus.

        var home=TowerPortal.HOME;
        var hub=marker(home);
        var worlds=new ArrayList<>(TowerPortal.FLOORS);
        worlds.add(TowerPortal.FINALE);
        for(String name:worlds){
            var w=Objects.requireNonNull(Bukkit.getWorld(name));
            var rules=field(sanctuary,"rules");
            var pad=sanctuary.getClass().getDeclaredMethod("pad",String.class,rules.getClass());
            pad.setAccessible(true);
            var local=(Arch)pad.invoke(null,name,rules);
            var floor=marker(local);
            expect(w,true,local);
            expect(w,false,home);
            for(int i=0;i<3;i++){
                var part=hub.getRelative(0,i,0);
                var old=part.getBlockData();
                part.setType(Material.STONE,false);
                expect(w,false,null);
                expect(w,true,local);
                part.setBlockData(old,false);
            }
            floor.setType(Material.AIR,false);
            expect(w,true,home);
            hub.setType(Material.AIR,false);
            expect(w,true,null);
            expect(w,false,null);
            hub.setType(Material.GOLD_BLOCK,false);
            expect(w,false,home);
            getLogger().info("refuge-row "+name+" checks=12");
        }
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                try{verify();}
                finally{saved.forEach((b,d)->b.setBlockData(d,false));}
                check(saved.size()==27&&saved.entrySet().stream().allMatch(e->e.getKey().getBlockData().equals(e.getValue())),"restore");
                getLogger().info("refuge-verified warm="+Boolean.getBoolean("qa.warm")+" restored=27");
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"refuge-failed",t);}
            finally{getLogger().info("refuge-finished");}
        },50);
    }
}
