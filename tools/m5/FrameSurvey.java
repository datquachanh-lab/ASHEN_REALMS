package qa;

import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;

public final class FrameSurvey extends JavaPlugin {
    record Row(int x,int y,int z,int air,String material) {}
    final Map<Long,List<Row>> pending=new LinkedHashMap<>();
    int chunks, checked, failures;
    @Override public void onEnable(){
        try {
            Path base=Path.of("").toRealPath();
            if (!Boolean.getBoolean("qa.frame") || !base.endsWith(Path.of(".runtime_sandbox","m4_valthera_frame02","server"))
                || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25755)
                throw new IllegalStateException("sandbox only");
            for(String line:Files.readAllLines(base.resolve("frame.tsv"))){
                var col=line.split("\t");
                var r=new Row(Integer.parseInt(col[0]),Integer.parseInt(col[1]),Integer.parseInt(col[2]),Integer.parseInt(col[3]),col[4]);
                long key=((long)(r.x>>4)<<32)|((r.z>>4)&0xffffffffL);
                pending.computeIfAbsent(key,n->new ArrayList<>()).add(r);
            }
            getServer().getScheduler().runTaskTimer(this,task->{
                try{
                    if(!Bukkit.getOnlinePlayers().isEmpty())throw new IllegalStateException("login during QA");
                    World w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
                    var it=pending.entrySet().iterator();
                    for(int n=0;n<4&&it.hasNext();n++){
                        var entry=it.next();
                        int cx=(int)(entry.getKey()>>32),cz=entry.getKey().intValue();
                        if(!w.loadChunk(cx,cz,false))throw new IllegalStateException("missing chunk "+cx+","+cz);
                        for(Row r:entry.getValue()){
                            Material m=w.getBlockAt(r.x,r.y,r.z).getType();
                            boolean ok=m.getKey().getKey().equals(r.material);
                            for(int h=1;h<=r.air;h++)ok &= w.getBlockAt(r.x,r.y+h,r.z).getType().isAir();
                            if(!ok && ++failures<=15)getLogger().warning("mismatch "+r+" got "+m);
                            checked++;
                        }
                        it.remove();
                        chunks++;
                    }
                    if(pending.isEmpty()){
                        getLogger().info("frame-end chunks="+chunks+" checks="+checked+" mismatches="+failures);
                        task.cancel();
                    }
                }catch(Throwable ex){
                    task.cancel();
                    getLogger().severe("frame-error "+ex);
                }
            },60,1);
        }catch(Exception ex){getLogger().severe("frame-error "+ex);}
    }
}
