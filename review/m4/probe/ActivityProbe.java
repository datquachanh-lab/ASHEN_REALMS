package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import java.util.*;
import java.nio.file.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class ActivityProbe extends JavaPlugin {
    private Object adapter;
    private Valthera rules;
    private Map<?,?> hosts;
    private List<String> rows;
    private World w;
    private int index;
    private AshenRPG core;
    private HuntingAtlas.Floor atlas;
    private UpperHunts upper;
    private Point origin;
    private int feet;
    private boolean stopped;
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_bossbook","activity","server"))
                    && Boolean.getBoolean("qa.activity") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755,"scope");
                core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                adapter=field(field(core.getCombat(),"skills"),"valthera");
                rules=(Valthera)field(adapter,"rules");
                hosts=(Map<?,?>)field(adapter,"hosts");
                rows=Files.readAllLines(Path.of("meadow.tsv"));
                check(rows.size()==42,"roster");
                load();
            }catch(Throwable t){finish(t);}
        },50);
    }
    void load(){
        check(Bukkit.getOnlinePlayers().isEmpty()&&hosts.isEmpty(),"isolation");
        var r=rows.get(index).split("\\t");
        check(TowerPortal.FLOORS.get(index/6).equals(r[0]),"floor");
        w=Objects.requireNonNull(Bukkit.getWorld(r[0]));
        upper=index<6?null:(UpperHunts)call(adapter,"upper",new Class[]{World.class},w);
        atlas=upper==null?rules.atlas():upper.atlas();
        var waypoint=atlas.waypoint(index%6).orElseThrow();
        origin=new Point(Integer.parseInt(r[1])+.5,Integer.parseInt(r[3])+.5);
        feet=Integer.parseInt(r[2]);
        check(atlas.terrainV4()&&origin.x()==waypoint.x()+.5&&origin.z()==waypoint.z()+.5,"center "+index);
        var futures=new ArrayList<java.util.concurrent.CompletableFuture<Chunk>>();
        for(String key:r[4].split(";")){
            var c=key.split(",");
            futures.add(w.getChunkAtAsync(Integer.parseInt(c[0]),Integer.parseInt(c[1]),false));
        }
        Bukkit.getScheduler().runTaskTimer(this,task->{
            if(stopped){task.cancel();return;}
            try{
                if(futures.stream().anyMatch(f->!f.isDone()))return;
                task.cancel();
                for(var f:futures){
                    var c=Objects.requireNonNull(f.join(),"unsaved chunk");
                    w.addPluginChunkTicket(c.getX(),c.getZ(),this);
                }
                step();
            }catch(Throwable t){finish(t);}
        },1,1);
    }
    // All comparisons happen on the main thread. Never use a fake admission or a live client.
    static final int[] FIELDS={10,11,12,14,15,16};
    void verify(int count)throws Exception{
        var guide=(HuntDirectory)((Map<?,?>)field(adapter,"guides")).get(w.getName());
        var pos=new Location(w,origin.x(),feet,origin.z());
        var sample=(HuntDirectory.Activity)call(adapter,"activityAt",new Class[]{Location.class},pos);
        check(sample!=null && sample.count()==count && sample.room()==(count<6),"activity "+count);
        int current=index%6;
        var inv=guide.create(origin.x(),origin.z(),core.getItemRegistry(),atlas.low(current),0,Map.of(),List.of(),sample);
        for(int i=0;i<6;i++){
            var lore=inv.getItem(FIELDS[i]).getItemMeta().lore().stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
            boolean marked=lore.stream().anyMatch(s->s.startsWith("Khi mở bảng"));
            check(marked==(current==i),"cross-field");
            if(marked){
                check(lore.getFirst().equals("Khi mở bảng · "+count+" quái trong 44 khối"),"counter");
                check(lore.get(1).equals(count<6?"Vành sinh 18–44 khối · Xét mỗi 5 giây ở 20 TPS":"Đã chạm giới hạn quái gần bạn hoặc trong tầng"),"warning");
                getLogger().info("activity-view "+index+" "+FIELDS[i]+" "+count+" "+lore.size()+" "+lore.get(1));
            }
        }
        var town=atlas.city();
        check(call(adapter,"activityAt",new Class[]{Location.class},new Location(w,town.x()+.5,town.y(),town.z()+.5))==null,"town");
    }
    void step(){
        try{
            check(Bukkit.getOnlinePlayers().isEmpty()&&hosts.isEmpty(),"idle");
            var viewers=List.of(new Viewer(origin,feet,true));
            verify(0);
            for(int t=0;t<100&&hosts.size()<6;t++){
                int old=hosts.size();
                call(adapter,"spawnHunts",new Class[]{World.class,List.class},w,viewers);
                if(hosts.size()!=old){
                    check(hosts.size()==old+1,"unexpected delta");
                    for(Object id:hosts.keySet()){
                        var mob=(Husk)w.getEntity((UUID)id);
                        check(mob!=null&&mob.isValid()&&origin.distance(new Point(mob.getX(),mob.getZ()))<=44,"missing or remote host");
                    }
                    verify(hosts.size());
                }
            }
            check(hosts.size()==6,"field did not fill");
            for(Object id:List.copyOf(hosts.keySet()))call(adapter,"retire",new Class[]{Mob.class},(Husk)w.getEntity((UUID)id));
            check(hosts.isEmpty(),"retirement");
            verify(0);
            w.removePluginChunkTickets(this);
            if(++index==42)finish(null);
            else load();
        }catch(Throwable t){finish(t);}
    }
    void finish(Throwable t){
        if(stopped)return;
        stopped=true;
        if(w!=null)w.removePluginChunkTickets(this);
        if(t==null)getLogger().info("activity-verified");
        else getLogger().log(java.util.logging.Level.SEVERE,"activity-failed",t);
        getLogger().info("activity-finished");
    }
}
