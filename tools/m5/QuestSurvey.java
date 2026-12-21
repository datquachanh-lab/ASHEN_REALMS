package qa;

import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.block.*;
import org.bukkit.block.data.Levelled;
import org.bukkit.plugin.java.JavaPlugin;

public final class QuestSurvey extends JavaPlugin {
    @Override public void onEnable() {
        getServer().getScheduler().runTaskLater(this, () -> {
            try {
                Path dir=Path.of("").toRealPath();
                if (!Boolean.getBoolean("qa.frame") || !(dir.endsWith(Path.of(".runtime_sandbox","m4_questD","server")) || dir.endsWith(Path.of(".runtime_sandbox","m4_nexus04","server")))
                    || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25755 || !Bukkit.getOnlinePlayers().isEmpty())
                    throw new IllegalStateException("sandbox only");
                if(dir.endsWith(Path.of("m4_nexus04","server"))){
                    for(String name:List.of("world_nexus","world_eternal_nexus")){
                        World w=Objects.requireNonNull(Bukkit.getWorld(name));
                        if(!w.loadChunk(0,0,false)||!w.getBlockAt(0,99,0).getType().isOccluding()||
                           !w.getBlockAt(0,100,0).isEmpty()||!w.getBlockAt(0,101,0).isEmpty())
                            throw new IllegalStateException("unsafe spawn "+name);
                        if(!w.setSpawnLocation(0,100,0,name.equals("world_nexus")?0f:180f))
                            throw new IllegalStateException("spawn "+name);
                    }
                    for(String line:Files.readAllLines(dir.resolve("pads.tsv"))){
                        var t=line.split("\\t");
                        World w=Objects.requireNonNull(Bukkit.getWorld(t[0]));
                        int x=Integer.parseInt(t[1]),y=Integer.parseInt(t[2]),z=Integer.parseInt(t[3]);
                        if(!w.loadChunk(x>>4,z>>4,false)||!w.getBlockAt(x,y-1,z).getType().isOccluding()||
                           !w.getBlockAt(x,y,z).isEmpty()||!w.getBlockAt(x,y+1,z).isEmpty()||
                           (!t[4].equals("npc")&&w.getBlockAt(x,y-1,z).getType()!=Material.GOLD_BLOCK))
                            throw new IllegalStateException("pad "+line);
                        getLogger().info("pad-ok "+line);
                    }
                }
                int count=0;
                for(String row:Files.readAllLines(dir.resolve("sites.tsv"))){
                    String[] t=row.split("\t");
                    World w=Objects.requireNonNull(Bukkit.getWorld(t[0]));
                    int x=Integer.parseInt(t[1]),y=Integer.parseInt(t[2]),z=Integer.parseInt(t[3]);
                    int a=Integer.parseInt(t[5]),b=Integer.parseInt(t[6]),c=Integer.parseInt(t[7]);
                    if(!w.loadChunk(x>>4,z>>4,false)||!w.loadChunk(a>>4,c>>4,false))throw new IllegalStateException("missing chunk");
                    Block site=w.getBlockAt(x,y,z);
                    if(!site.getType().getKey().getKey().equals(t[4]))throw new IllegalStateException("block "+row);
                    BlockState state=site.getState();
                    boolean ok=switch(t[4]){
                        case "lectern" -> state instanceof Lectern l && l.getSnapshotInventory().isEmpty();
                        case "water_cauldron" -> site.getBlockData() instanceof Levelled water && water.getLevel()==3;
                        case "red_banner" -> state instanceof Banner;
                        case "chiseled_bookshelf" -> state instanceof ChiseledBookshelf;
                        case "bell" -> state instanceof Bell;
                        case "beacon" -> state instanceof Beacon;
                        default -> true;
                    };
                    if(!ok || !w.getBlockAt(a,b-1,c).getType().isSolid() || !w.getBlockAt(a,b,c).isEmpty() ||
                       !w.getBlockAt(a,b+1,c).isEmpty())throw new IllegalStateException("stance/state "+row);
                    var eye=new Location(w,a+.5,b+1.62,c+.5);
                    var aim=new Location(w,x+.5,y+.5,z+.5).subtract(eye).toVector();
                    var hit=w.rayTraceBlocks(eye,aim.clone().normalize(),aim.length(),FluidCollisionMode.NEVER,false);
                    if(hit!=null&&!site.equals(hit.getHitBlock()))throw new IllegalStateException("occlusion "+row);
                    getLogger().info("site-ok "+row+" "+site.getBlockData().getAsString()+" ray="+(hit==null?"clear":"target"));
                    count++;
                }
                getLogger().info("frame-end sites="+count);
            }catch(Throwable ex){getLogger().severe("frame-error "+ex);}
        },80L);
    }
}
