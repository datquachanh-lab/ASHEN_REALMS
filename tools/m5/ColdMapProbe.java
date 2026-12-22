package qa;

import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;

/** Test-only. Only the first boot prepares fresh metadata. Second boot never creates a world. */
public final class ColdMapProbe extends JavaPlugin {
    private void require(boolean ok,String reason) {
        if (!ok) throw new IllegalStateException(reason);
    }
    @Override public void onEnable(){
        getServer().getScheduler().runTaskLater(this,()->{
            try{
                Path base=Path.of("").toRealPath();
                boolean summit=base.endsWith(Path.of(".runtime_sandbox","m4_summit05","server"));
                boolean arrival=summit || base.endsWith(Path.of(".runtime_sandbox","m4_arrival01","server"))
                        || base.endsWith(Path.of(".runtime_sandbox","m4_towncity01","server"));
                require((arrival || base.endsWith(Path.of(".runtime_sandbox","m4_cold10","server")))
                    && Bukkit.getPort()==25755 && Bukkit.getIp().equals("127.0.0.1")
                    && Bukkit.getOnlinePlayers().isEmpty() && Boolean.getBoolean("qa.cold"),"sandbox only");
                boolean first=Boolean.getBoolean("qa.first");
                require(first ? Bukkit.getPluginManager().getPlugin("AshenRPG")==null
                      : Bukkit.getPluginManager().isPluginEnabled("AshenRPG"),"core phase");
                var config=new Properties();
                try(var in=Files.newInputStream(base.resolve("server.properties"))){config.load(in);}
                String layers=config.getProperty("generator-settings","");
                require(layers.contains("\"layers\""),"missing flat layers");
                var seen=new HashSet<UUID>();
                for(String row:Files.readAllLines(base.resolve("cold.tsv"))){
                    var t=row.split("\t");
                    String name=t[0];
                    int x=Integer.parseInt(t[1]),y=Integer.parseInt(t[2]),z=Integer.parseInt(t[3]);
                    World w=Bukkit.getWorld(name);
                    if(first && !name.equals("world_nexus")){
                        require(w==null && !Files.exists(base.resolve(name).resolve("uid.dat")),"not fresh "+name);
                        w=Bukkit.createWorld(new WorldCreator(name).type(WorldType.FLAT).generatorSettings(layers).generateStructures(false));
                    }
                    require(w!=null && w.getName().equals(name) && seen.add(w.getUID()),"identity "+name);
                    boolean hub=name.equals("world_nexus");
                    require(w.loadChunk(x>>4,z>>4,false),"spawn chunk "+name);
                    if(hub){
                        require(x==0 && y==100 && z==12,"Nexus plaza coordinates");
                        require(w.getBlockAt(x,y-1,z).getType()==Material.STONE_BRICKS,"Nexus plaza floor");
                        var feet=w.getBlockAt(x,y,z);
                        require(feet.isEmpty() || (feet.getBlockData() instanceof org.bukkit.block.data.type.Snow snow
                                && snow.getLayers()==1),"Nexus plaza feet");
                        for(int h=y+1;h<w.getMaxHeight();h++)
                            require(w.getBlockAt(x,h,z).isEmpty(),"Nexus spawn obstructed at Y="+h);
                    }else{
                        require(w.getBlockAt(x,y-1,z).getType()==Material.GOLD_BLOCK
                                && w.getBlockAt(x,y,z).isEmpty() && w.getBlockAt(x,y+1,z).isEmpty(),"spawn "+name);
                    }
                    if(first){
                        w.setDifficulty(Difficulty.NORMAL);
                        require(w.setGameRule(GameRule.DO_MOB_SPAWNING,false),"spawn ownership "+name);
                        require(w.setSpawnLocation(x,y,z,name.equals("world_nexus")?0f:180f),"set spawn "+name);
                        require(w.setGameRule(GameRule.SPAWN_RADIUS,0),"radius "+name);
                    }
                    Location a=w.getSpawnLocation();
                    require(a.getBlockX()==x && a.getBlockY()==y && a.getBlockZ()==z && w.getGameRuleValue(GameRule.SPAWN_RADIUS)==0,"location "+name);
                    getLogger().info("world-ready "+name+" "+w.getUID()+" "+x+" "+y+" "+z);
                }
                require(seen.size()==9,"count");
                if(arrival && !first) verifyPractice();
                if(summit) verifySummit();
                require(Bukkit.getOnlinePlayers().isEmpty(),"unexpected login");
                getLogger().info("cold-ok "+first);
            }catch(Throwable ex){getLogger().severe("cold-error "+ex);}
        },80L);
    }

    private void verifySummit() throws Exception {
        for(String id:List.of("floor_06_draconis","floor_07_aetherion")){
            World w=Objects.requireNonNull(Bukkit.getWorld(id));
            require(w.getDifficulty()==Difficulty.NORMAL && Boolean.FALSE.equals(w.getGameRuleValue(GameRule.DO_MOB_SPAWNING)),id+" settings");
            int edits=0,lanes=0;
            Set<Long> chunks=new HashSet<>();
            for(String row:Files.readAllLines(Path.of(id+".tsv"))){
                String[] t=row.split("\\t");
                int x=Integer.parseInt(t[0]),y=Integer.parseInt(t[1]),z=Integer.parseInt(t[2]),height=Integer.parseInt(t[4]);
                if(chunks.add(((long)(x>>4)<<32)^((z>>4)&0xffffffffL)))
                    require(w.loadChunk(x>>4,z>>4,false),id+" missing chunk "+row);
                var block=w.getBlockAt(x,y,z);
                require(block.getType()==Material.valueOf(t[3]),id+" mismatch "+row+" got "+block.getType());
                if(height==0){edits++;continue;}
                require(!block.isPassable() && block.getBoundingBox().getMaxY()==y+1,id+" floor "+row);
                for(int i=1;i<=height;i++)require(w.getBlockAt(x,y+i,z).isEmpty(),id+" clearance "+row);
                lanes++;
            }
            require(edits>0 && lanes>0,id+" empty");
            getLogger().info("summit-ok "+id+" "+chunks.size()+" "+edits+" "+lanes);
        }
    }

    private void verifyPractice() throws Exception {
        var plugin=Bukkit.getPluginManager().getPlugin("AshenRPG");
        var combat=plugin.getClass().getMethod("getCombat").invoke(plugin);
        require(Boolean.TRUE.equals(combat.getClass().getMethod("trainingGateEnabled").invoke(combat)),"training disabled");
        var destination=combat.getClass().getDeclaredMethod("trainingPad");
        destination.setAccessible(true);
        var pad=destination.invoke(combat);
        require(pad!=null,"missing practice pad");
        var landing=pad.getClass().getDeclaredMethod("landing",pad.getClass(),Chunk.class);
        landing.setAccessible(true);
        var w=Bukkit.getWorld("floor_01_valthera");
        require(w.loadChunk(6,10,false),"missing practice chunk");
        var at=(Location)landing.invoke(pad,destination.invoke(combat),w.getChunkAt(6,10));
        require(new Location(w,98.5,66,175.5).equals(at),"practice landing "+at);
        require(landing.invoke(pad,pad,w.getChunkAt(5,10))==null,"wrong chunk accepted");
        getLogger().info("training-arrival verified "+at+" wrong-chunk rejected");
    }
}
