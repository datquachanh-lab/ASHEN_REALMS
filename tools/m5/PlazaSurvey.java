package qa;

import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.BoundingBox;

public final class PlazaSurvey extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {
                if(!Boolean.getBoolean("qa.frame") || !Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_valthera_plaza02","server"))
                    || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25755 || !Bukkit.getOnlinePlayers().isEmpty())
                    throw new IllegalStateException("sandbox only");
                World world=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
                var lines=new ArrayList<String>();
                for(int x=66;x<=124;x++)for(int z=150;z<=230;z++){
                    var block=world.getBlockAt(x,65,z);
                    Collection<BoundingBox> boxes=block.getCollisionShape().getBoundingBoxes();
                    boolean full=boxes.size()==1 && boxes.iterator().next().equals(new BoundingBox(0,0,0,1,1,1));
                    boolean clear=true;
                    for(int h=66;h<=68;h++){
                        var space=world.getBlockAt(x,h,z);
                        clear &= space.isEmpty() && space.getCollisionShape().getBoundingBoxes().isEmpty();
                    }
                    lines.add(x+"\t"+z+"\t"+block.getType().getKey()+"\t"+full+"\t"+clear);
                }
                Files.write(Path.of("plaza.tsv"),lines,StandardOpenOption.CREATE_NEW);
                getLogger().info("frame-end plaza="+lines.size());
            }catch(Exception ex){getLogger().severe("frame-error "+ex);}
        },60);
    }
}
