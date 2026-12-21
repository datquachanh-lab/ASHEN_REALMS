package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.entity.Villager;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Disposable flat QA server only. Functions from the pinned, geometry-only compiler. */
public final class MapProbe extends JavaPlugin {
    private World w;
    private final Path pack=Path.of("floor_01_valthera/datapacks/survey");
    private final Set<Long> pinned=new HashSet<>();
    private Object givers,arena;
    private Valthera rules;
    private List<String> plan;
    private int step;
    private boolean done;
    private void pin(int x,int z){
        if(pinned.add(((long)x<<32)^(z&0xffffffffL)))w.addPluginChunkTicket(x,z,this);
    }
    private void around(int x,int z,int r){
        for(int i=(x-r)>>4;i<=(x+r)>>4;i++)for(int j=(z-r)>>4;j<=(z+r)>>4;j++)pin(i,j);
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                w=Bukkit.getWorld("floor_01_valthera");
                check(Boolean.getBoolean("qa.survey") && Bukkit.getIp().equals("127.0.0.1") &&
                      Bukkit.getWorlds().getFirst()==w && w.getWorldType()==WorldType.FLAT &&
                      w.getDifficulty()==Difficulty.NORMAL && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
                check(w.getBlockAt(0,65,0).getType()==Material.GRASS_BLOCK,"grass y65");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                givers=field(adapter,"givers");
                arena=field(adapter,"arena");
                rules=Valthera.load();
                plan=Files.readAllLines(pack.resolve("plan.txt"));
                check(plan.size()==64 || plan.size()==70,"plan");
                runBatch();
            }catch(Throwable t){fail(t);}
        },40);
    }
    private void runBatch(){
        try{
            check(Bukkit.getOnlinePlayers().isEmpty(),"client");
            if(step>=plan.size()){
                getLogger().info("survey-built="+step+" chunks="+pinned.size());
                inspect();
                finish();
                return;
            }
            String[] args=plan.get(step++).split(" ");
            check(args[0].matches("site_[0-9]{3}"),"name");
            for(int n=1;n<args.length;n++){
                var coord=args[n].split(",");
                pin(Integer.parseInt(coord[0]),Integer.parseInt(coord[1]));
            }
            check(Bukkit.dispatchCommand(Bukkit.getConsoleSender(),"minecraft:function ashen_survey:"+args[0]),"function");
            Bukkit.getScheduler().runTaskLater(this,this::runBatch,step==plan.size()?10:2);
        }catch(Throwable t){fail(t);}
    }
    private String coords(Location p){return p.getBlockX()+","+p.getBlockY()+","+p.getBlockZ();}
    @SuppressWarnings("unchecked") private void inspect() throws Exception {
        check(w.getBlockAt(95,65,175).getType()==Material.GOLD_BLOCK,"waystone");
        check(w.getBlockAt(115,66,172).getType()==Material.ANVIL,"anvil");
        check(w.getBlockAt(480,76,480).getType()==Material.SOUL_CAMPFIRE,"sanctum");
        var viewers=new ArrayList<Location>();
        for(var g:rules.givers()){
            around(g.x(),g.z(),6);
            viewers.add(new Location(w,g.x(),g.y(),g.z()));
        }
        call(givers,"refresh",new Class[]{World.class,List.class},w,viewers);
        var active=(Map<Valthera.Giver,Villager>)field(givers,"active");
        check(active.size()==3,"givers");
        for(var e:active.entrySet()){
            var pos=e.getValue().getLocation();
            getLogger().info("survey-npc="+e.getKey().id()+" site="+coords(pos));
            check(e.getValue().isValid() && pos.getBlock().isEmpty() && pos.clone().add(0,1,0).getBlock().isEmpty(),"npc");
        }
        around(480,480,16);
        var pos=(Location)call(arena,"site",new Class[]{World.class,int.class},w,0);
        check(pos!=null && ValtheraHost.fits(pos,rules.clearance(GuardianTrial.ID)),"guardian");
        getLogger().info("survey-guardian="+coords(pos));
        int count=0;
        for(String line:Files.readAllLines(pack.resolve("lairs.txt"))){
            var tokens=line.split(" ");
            int x=Integer.parseInt(tokens[1]),y=Integer.parseInt(tokens[2]),z=Integer.parseInt(tokens[3]);
            around(x,z,10);
            var shape=rules.clearance(tokens[0]);
            check(!ValtheraHost.fits(new Location(w,x+.5,y,z+.5),shape),"reject campfire");
            Location best=null;
            for(int i=-6;i<=6;i++)for(int j=-6;j<=6;j++){
                var p=new Location(w,x+i+.5,y,z+j+.5);
                if(ValtheraHost.fits(p,shape) && (best==null || Math.hypot(i,j)<Math.hypot(best.getBlockX()-x,best.getBlockZ()-z)))best=p;
            }
            check(best!=null,"lair "+tokens[0]);
            getLogger().info("survey-lair="+tokens[0]+" site="+coords(best));
            count++;
        }
        check(count==4,"lairs");
        getLogger().info("survey-verified=8");
    }
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-failed",t);finish();}
    private void finish(){
        if(done)return;
        done=true;
        if(givers!=null)call(givers,"refresh",new Class[]{World.class,List.class},w,List.of());
        if(w!=null)w.removePluginChunkTickets(this);
        getLogger().info("survey-finished");
    }
}
