package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.ValtheraHost;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Test one cloned flat map at a time. Never use live worlds or an online player. */
public final class TowerProbe extends JavaPlugin {
    private final Set<UUID> maps=new HashSet<>(),hosts=new HashSet<>();
    private int floor;
    private World current;
    private TowerBestiary book;
    private AshenRPG core;
    private ValtheraHost.Visuals visuals;
    private List<String> ids;
    private int cursor;
    @Override public void onEnable(){later(this::start,50);}
    private interface Work{void run()throws Exception;}
    private void later(Work work,int ticks){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.tower") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
                work.run();
            }catch(Throwable failure){
                getLogger().log(java.util.logging.Level.SEVERE,"tower-failed",failure);
                getLogger().info("tower-finished");
            }
        },ticks);
    }
    private void start()throws Exception{
        book=TowerBestiary.load();
        core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
        check(visuals!=null && ((Set<?>)field(visuals,"verified")).size()==161,"digest count");
        open();
    }
    private void open()throws Exception{
        String world=TowerPortal.FLOORS.get(floor);
        check(new java.io.File(Bukkit.getWorldContainer(),world+"/level.dat").isFile(),"missing copy");
        current=floor==0?Bukkit.getWorld(world):Bukkit.createWorld(new WorldCreator(world).type(WorldType.FLAT).generateStructures(false));
        check(current!=null && current.getName().equals(world) && current.getWorldType()==WorldType.FLAT
                && maps.add(current.getUID()),"wrong world");
        current.addPluginChunkTicket(0,0,this);
        var f=HuntingAtlas.load().get(floor+1);
        var set=new TreeSet<>(f.lairs().keySet());set.add(f.guardian());
        for(var zone:f.zones()){set.addAll(zone.normal());set.add(zone.elite());}
        ids=List.copyOf(set);cursor=0;
        check(ids.size()==23,"roster");
        later(this::sample,3);
    }
    private void sample()throws Exception{
        var pos=new Location(current,4.5,110,4.5);
        var bindings=(Map<?,?>)field(visuals,"tracked");
        for(int i=0;i<3 && cursor<ids.size();i++){
            String id=ids.get(cursor++);
            var def=book.require(current.getName(),id);
            var host=ValtheraHost.spawnNative(core,pos,book,id,def.mob().minLevel());
            try{
                check(host.isValid() && hosts.add(host.getUniqueId()) && host.getWorld()==current,"entity");
                var binding=bindings.get(host.getUniqueId());
                check(binding!=null && id.equals(field(binding,"model")) && field(binding,"tracker")!=null
                        && !(Boolean)field(binding,"failed") && ValtheraHost.owns(host,id),"tracker "+id);
                for(String other:TowerPortal.FLOORS)
                    if(!other.equals(current.getName()))check(!MobModels.permits(other,id,id),"cross acceptance");
                check(!ValtheraHost.owns(host,ids.get(cursor%ids.size())),"substitution");
                getLogger().info("tower-host="+current.getName()+" "+current.getUID()+" "+id+" "+host.getUniqueId());
            }finally{host.remove();}
        }
        if(cursor<ids.size()){later(this::sample,2);return;}
        String foreign=HuntingAtlas.load().get((floor+1)%7+1).guardian();
        try{
            ValtheraHost.spawnNative(core,pos,book,foreign,1);
            throw new IllegalStateException("wrong world");
        }catch(IllegalArgumentException expected){
            check(expected.getMessage().startsWith("Model outside native world:"),"wrong refusal");
            getLogger().info("tower-denied="+current.getName()+" "+foreign);
        }
        current.removePluginChunkTickets(this);
        later(this::next,15);
    }
    private void next()throws Exception{
        check(((Map<?,?>)field(visuals,"tracked")).isEmpty(),"tracker leak");
        if(floor!=0)check(Bukkit.unloadWorld(current,false),"unload "+floor);
        if(++floor<7){later(this::open,5);return;}
        check(maps.size()==7 && hosts.size()==161,"coverage");
        getLogger().info("tower-verified=161");
        getLogger().info("tower-finished");
    }
}
