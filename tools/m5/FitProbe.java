package qa;

import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import com.ashenrealms.rpg.world.valthera.Valthera;
import com.ashenrealms.rpg.world.valthera.ValtheraHost;

public final class FitProbe extends JavaPlugin {
    @Override public void onEnable(){
        try{
            Path base=Path.of("").toRealPath();
            if(!base.endsWith(Path.of(".runtime_sandbox","m4_cold10","server")) ||
               !Boolean.getBoolean("qa.fit") || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25755)
                throw new IllegalStateException("sandbox only");
            var it=Files.readAllLines(base.resolve("fit.tsv")).iterator();
            getServer().getScheduler().runTaskTimer(this,task->{
                try{
                    if(!Bukkit.getOnlinePlayers().isEmpty())throw new IllegalStateException("login during survey");
                    for(int n=0;n<3 && it.hasNext();n++){
                        String row=it.next();
                        String[] v=row.split("\\t");
                        if(v[0].equals("support")){
                            Material m=Objects.requireNonNull(Material.matchMaterial(v[1]));
                            getLogger().info("solid "+v[1]+" "+(m.isOccluding() && m!=Material.MAGMA_BLOCK));
                            continue;
                        }
                        var w=Objects.requireNonNull(Bukkit.getWorld(v[0]));
                        int x=Integer.parseInt(v[2]),y=Integer.parseInt(v[3]),z=Integer.parseInt(v[4]);
                        int r=Integer.parseInt(v[5]),h=Integer.parseInt(v[6]);
                        for(int a=(x-r)>>4;a<=((x+r)>>4);a++)
                            for(int b=(z-r)>>4;b<=((z+r)>>4);b++)
                                if(!w.loadChunk(a,b,false))throw new IllegalStateException(row);
                        boolean fits=ValtheraHost.fits(new Location(w,x+.5,y,z+.5),new Valthera.Clearance(r,h));
                        getLogger().info("footprint "+row+" "+fits);
                    }
                    if(!it.hasNext()){task.cancel();getLogger().info("survey-ended");}
                }catch(Throwable ex){task.cancel();getLogger().severe("survey-error "+ex);}
            },100L,1L);
        }catch(Exception ex){getLogger().severe("survey-error "+ex);}
    }
}
