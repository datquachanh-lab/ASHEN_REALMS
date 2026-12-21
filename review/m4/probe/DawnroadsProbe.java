package qa;

import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.check;

/** Load route chunks on the disposable copy only. No placement, teleportation or fake player. */
public final class DawnroadsProbe extends JavaPlugin {
    private Iterator<String> requests;
    private int count;
    private void sample(){
        try{
            check(Boolean.getBoolean("qa.dawnroads")&&"127.0.0.1".equals(Bukkit.getIp())
                    &&Bukkit.getOnlinePlayers().isEmpty(),"isolation");
            boolean warm=Boolean.getBoolean("qa.warm");
            World world=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
            if(requests==null){
                var lines=Files.readAllLines(Path.of("roads.txt"));
                check(!lines.isEmpty()&&lines.size()<1200&&new HashSet<>(lines).size()==lines.size(),"route size");
                requests=lines.iterator();
            }
            for(int i=0;i<4&&requests.hasNext();i++){
                String[] row=requests.next().split(" ");
                int x=Integer.parseInt(row[0]),z=Integer.parseInt(row[1]);
                check(x>=-63&&x<=62&&z>=-63&&z<=62,"outside Valthera");
                if(warm)check(world.isChunkGenerated(x,z),"missing after restart "+x+","+z);
                var chunk=world.getChunkAt(x,z);
                var snapshot=chunk.getChunkSnapshot(false,false,false);
                check(snapshot.getX()==x&&snapshot.getZ()==z,"snapshot "+x+","+z);
                check(chunk.isLoaded()&&chunk.getX()==x&&chunk.getZ()==z,"not loaded "+x+","+z);
                count++;
            }
            if(requests.hasNext()){
                Bukkit.getScheduler().runTaskLater(this,this::sample,1);
                return;
            }
            getLogger().info("dawnroads-verified warm="+warm+" chunks="+count);
        }catch(Throwable t){
            t.printStackTrace();
            getLogger().severe("dawnroads-failed "+t);
        }
        getLogger().info("dawnroads-finished");
    }
    @Override public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::sample,55);}
}
