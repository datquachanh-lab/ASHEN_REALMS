package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.nio.file.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

/** Saved regions only. Synthetic presence and obstruction, no registration, kills or rewards. */
public final class ArenaMapProbe extends JavaPlugin {
    Object adapter;
    Valthera rules;
    Map<?,?> live,tracks;
    List<String> rows;
    World world;
    int index;
    @Override public void onEnable(){
        getServer().getScheduler().runTaskLater(this,()->{
            try{
                var root=Path.of("").toRealPath();
                check(root.endsWith(Path.of(".runtime_sandbox","m4_towncity01","server"))
                    && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755 && Boolean.getBoolean("qa.fit")
                    && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                adapter=field(field(core.getCombat(),"skills"),"valthera");
                rules=(Valthera)field(adapter,"rules");
                live=(Map<?,?>)field(adapter,"hosts");
                tracks=(Map<?,?>)field(Bukkit.getServicesManager().load(ValtheraHost.Visuals.class),"tracked");
                rows=Files.readAllLines(root.resolve("arenas.tsv"));
                check(rows.size()==35,"count");
                load();
            }catch(Throwable t){fail(t);}
        },120L);
    }
    void fail(Throwable t){
        if(world!=null)world.removePluginChunkTickets(this);
        getLogger().log(java.util.logging.Level.SEVERE,"survey-error arena "+index,t);
    }
    void load(){
        String[] r=rows.get(index).split("\t");
        world=Objects.requireNonNull(Bukkit.getWorld(r[0]));
        check(world.getDifficulty()==Difficulty.NORMAL && !world.getGameRuleValue(GameRule.DO_MOB_SPAWNING)
            && r[0].equals(TowerPortal.FLOORS.get(index/5)),"layout");
        var center=new Location(world,Integer.parseInt(r[2])+.5,Integer.parseInt(r[3]),Integer.parseInt(r[4])+.5);
        var stand=new Location(world,Integer.parseInt(r[5])+.5,Integer.parseInt(r[6]),Integer.parseInt(r[7])+.5);
        var work=new ArrayList<CompletableFuture<Chunk>>();
        int radius=index%5==4?42:19;
        int x=center.getBlockX(),z=center.getBlockZ();
        for(int i=(x-radius)>>4;i<=((x+radius)>>4);i++)
            for(int j=(z-radius)>>4;j<=((z+radius)>>4);j++)work.add(world.getChunkAtAsync(i,j,false));
        work.add(world.getChunkAtAsync(stand.getBlockX()>>4,stand.getBlockZ()>>4,false));
        getServer().getScheduler().runTaskTimer(this,task->{
            if(work.stream().anyMatch(f->!f.isDone()))return;
            task.cancel();
            try{
                for(var f:work){
                    var chunk=Objects.requireNonNull(f.join(),"missing chunk");
                    world.addPluginChunkTicket(chunk.getX(),chunk.getZ(),this);
                }
                check(live.isEmpty() && Bukkit.getOnlinePlayers().isEmpty(),"unexpected actor");
                check(stand.getBlock().isEmpty() && stand.clone().add(0,1,0).getBlock().isEmpty()
                    && stand.clone().subtract(0,1,0).getBlock().getType().isSolid(),"approach "+r[1]);
                if(index%5==4)guardian(r[1],center,stand);
                else mini(r[1],center,stand);
                check(live.isEmpty(),"leak");
                world.removePluginChunkTickets(this);
                if(++index==35)getLogger().info("survey-ended arenas=35");
                else load();
            }catch(Throwable t){fail(t);}
        },1L,1L);
    }
    void confirm(Husk h,String name,Location center,String role)throws Exception{
        var id=h.getUniqueId();
        check(h.isValid() && !h.isDead() && live.containsKey(id) && !h.isPersistent(),"host "+name);
        var binding=Objects.requireNonNull(tracks.get(id),name);
        check(name.equals(field(binding,"model")) && field(binding,"tracker")!=null && ValtheraHost.owns(h,name),"binding "+name);
        var at=h.getLocation();
        check(at.distance(center)<.01,"offset "+name+" "+at);
        getLogger().info("arena-host "+index+" "+role+" "+name+" "+id+" "+at.getBlockX()+" "+at.getBlockY()+" "+at.getBlockZ()+" "+field(live.get(id),"level"));
    }
    void pulse(Viewer v){
        call(adapter,"spawnLairs",new Class[]{World.class,List.class},world,List.of(v));
    }
    void mini(String name,Location center,Location at)throws Exception{
        var p=new Point(at.getX(),at.getZ());
        var ready=new Viewer(p,at.getY(),true);
        pulse(new Viewer(p,at.getY(),false));
        check(live.isEmpty(),"ineligible spawn");
        pulse(new Viewer(new Point(center.getX(),center.getZ()),center.getY(),true));
        check(live.isEmpty(),"too close");
        pulse(ready);
        check(live.size()==1,"activation "+name);
        var id=(UUID)live.keySet().iterator().next();
        var h=(Husk)world.getEntity(id);
        confirm(h,name,center,"mini");
        pulse(ready);
        check(live.size()==1 && live.containsKey(id),"duplicate");
        call(adapter,"retire",new Class[]{Mob.class},h);
        check(!h.isValid(),"mini retirement");
    }
    void guardian(String name,Location center,Location stand)throws Exception{
        Object arena=switch(index/5){
            case 0 -> field(adapter,"arena");
            case 1 -> field(adapter,"grove");
            case 2 -> field(adapter,"forge");
            default -> ((Map<?,?>)field(adapter,"frontierArenas")).get(world.getName());
        };
        var forest=(UpperHunts)field(arena,"forest");
        var mob=forest==null?rules.registry().get(name):forest.guardian();
        var adds=forest==null?"valthera_fallen_militia":forest.reinforcement();
        check(mob.id().equals(name) && ((Set<?>)field(arena,"entities")).isEmpty(),"guardian");
        var crowd=new ArrayList<Villager>();
        try{
            for(int i=-2;i<=2;i++){
                var pos=stand.clone().add(i,0,0);
                check((boolean)call(arena,"atSignup",new Class[]{Location.class},pos)
                    && (boolean)call(arena,"inside",new Class[]{Location.class},pos),"rally "+name);
                var ground=(Material)call(arena,"signupGround",new Class[]{Location.class},pos);
                check(ground!=null && (ground==Material.CRYING_OBSIDIAN)==(i==0),"mode "+name);
                var v=world.spawn(pos,Villager.class,b->{b.setPersistent(false);b.setAI(false);b.setAdult();});
                crowd.add(v);
                check(v.isValid() && v.getLocation().distance(pos)<.01,"obstruction");
            }
            var site=(Location)call(arena,"site",new Class[]{World.class,int.class},world,0);
            check(site!=null && site.distance(center)<.01,"guardian center "+name+" "+site);
            var h=(Husk)call(arena,"spawn",new Class[]{Location.class,Valthera.Mob.class},site,mob);
            confirm(h,name,center,"guardian");
            call(arena,"summon",new Class[]{World.class},world);
            check(live.size()==3,"reinforcements "+name);
            int size=forest==null?rules.clearance(name).radius():forest.book().require(world.getName(),name).clearance().radius();
            int r=forest==null?rules.clearance(adds).radius():forest.book().require(world.getName(),adds).clearance().radius();
            Set<Integer> sides=new HashSet<>();
            for(Object id:live.keySet())if(!id.equals(h.getUniqueId())){
                var add=(Husk)world.getEntity((UUID)id);
                int side=add.getX()>center.getX()?1:-1;
                check(sides.add(side),"overlap");
                confirm(add,adds,center.clone().add(side*Math.max(5,size+r+1),0,0),"add");
            }
        }finally{
            crowd.forEach(Entity::remove);
            call(arena,"reset",new Class[]{});
        }
    }
}
