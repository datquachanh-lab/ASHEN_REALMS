package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot.Kill;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.entity.Mob;
import org.bukkit.event.*;
import org.bukkit.event.entity.EntityDeathEvent;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import static qa.BossHealthProbe.*;

/** Actual synchronous mob deaths, synthetic sources and alternative rosters. */
public final class ContestProbe extends JavaPlugin implements Listener {
    final Map<UUID,Integer> deaths=new HashMap<>();
    @EventHandler(priority=EventPriority.MONITOR,ignoreCancelled=true)
    public void death(EntityDeathEvent e){
        UUID id=e.getEntity().getUniqueId();
        if(deaths.containsKey(id)){
            deaths.merge(id,1,Integer::sum);
            getLogger().info("contest-death "+id+" "+Bukkit.getCurrentTick()+" "+e.getDroppedExp()+" "+e.getDrops().size());
        }
    }
    private Kill claim(Object a,Valthera rules,World w,Location at,UUID owner)throws Exception{
        var spec=rules.registry().get("valthera_ashen_wolf");
        var hosts=(Map<?,?>)field(a,"hosts");
        var windows=field(a,"deaths");
        var sourceClass=Class.forName(windows.getClass().getName()+"$Source",true,windows.getClass().getClassLoader());
        var ctor=sourceClass.getDeclaredConstructor(Life.class,long.class,int.class);
        ctor.setAccessible(true);
        var src=ctor.newInstance(new Life(new SessionKey(owner,1),1,w.getUID()),1L,1);
        var point=new Valthera.Point(at.getX(),at.getZ());
        check(rules.zone(point)==rules.atlas().zones().getFirst()&&hosts.isEmpty(),"site");
        call(a,"spawnHost",new Class[]{Location.class,Valthera.Mob.class,int.class},at,spec,rules.sector(point));
        check(hosts.size()==1,"spawn");
        var body=(Mob)field(hosts.values().iterator().next(),"entity");
        UUID id=body.getUniqueId();
        deaths.put(id,0);
        try{
            var begin=new Class[]{UUID.class,UUID.class,sourceClass};
            check((boolean)call(windows,"begin",begin,id,w.getUID(),src),"begin");
            check(!(boolean)call(windows,"begin",begin,id,w.getUID(),src),"nested");
            body.setHealth(0);
            check(body.isDead()&&body.getHealth()<=0&&deaths.get(id)==1,"death");
            var end=new Class[]{UUID.class,UUID.class,boolean.class,sourceClass};
            var result=(Optional<?>)call(windows,"finish",end,id,w.getUID(),true,src);
            Kill k=(Kill)result.orElseThrow();
            check(((Optional<?>)call(windows,"finish",end,id,w.getUID(),true,src)).isEmpty(),"second claim");
            check(k.encounter().equals(id)&&k.owner().equals(owner)&&k.generation()==1&&k.mob().equals(spec.id()),"facts");
            return k;
        }finally{call(a,"retire",new Class[]{Mob.class},body);}
    }
    private List<Kill> prepare(Object a,List<UUID> ids,boolean warm)throws Exception{
        Path file=Path.of("contest-events.txt");
        var result=new ArrayList<Kill>();
        if(warm){
            check(Files.isRegularFile(file),"missing facts");
            for(String line:Files.readAllLines(file)){
                String[] facts=line.split(" ");
                result.add(new Kill(UUID.fromString(facts[0]),UUID.fromString(facts[1]),1,"valthera_ashen_wolf",Integer.parseInt(facts[2]),1));
            }
        }else{
            var rules=(Valthera)field(a,"rules");
            var w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
            check(rules.atlas().terrainV4()&&w.getWorldType()==WorldType.FLAT&&!Files.exists(file),"world");
            var site=rules.atlas().waypoint(0).orElseThrow();
            var blocks=new LinkedHashMap<Block,org.bukkit.block.data.BlockData>();
            try{
                for(int x=site.x()-10;x<=site.x()+10;x++)for(int z=site.z()-6;z<=site.z()+6;z++){
                    w.addPluginChunkTicket(x>>4,z>>4,this);
                    var b=w.getBlockAt(x,75,z);
                    check(b.getType().isAir(),"pad");
                    blocks.put(b,b.getBlockData());b.setType(Material.STONE,false);
                }
                for(int i=0;i<2;i++)result.add(claim(a,rules,w,new Location(w,site.x()+.5+8*i-4,76,site.z()+.5),ids.get(i)));
                Files.write(file,result.stream().map(k->k.encounter()+" "+k.owner()+" "+k.level()).toList(),StandardOpenOption.CREATE_NEW);
            }finally{
                blocks.forEach((b,data)->b.setBlockData(data,false));
                w.removePluginChunkTickets(this);
            }
        }
        check(result.size()==2&&!result.getFirst().encounter().equals(result.getLast().encounter()),"encounters");
        for(int i=0;i<2;i++)check(result.get(i).owner().equals(ids.get(i)),"owner");
        return List.copyOf(result);
    }
    private void contest(ValtheraLoot loot,List<Kill> kills,List<UUID> ids,boolean warm)throws Exception{
        var pool=Executors.newFixedThreadPool(4);
        var barrier=new CyclicBarrier(4);
        try{
            List<Future<ValtheraLoot.Result>> jobs=new ArrayList<>();
            for(Kill k:kills)for(int p:new int[]{3,4}){
                var peers=List.of(new HuntShare.Member(ids.get(2),1,1),new HuntShare.Member(ids.get(p),1,1));
                jobs.add(pool.submit(()->{
                    barrier.await(10,TimeUnit.SECONDS);
                    return loot.settleHunt(k,null,peers).get(30,TimeUnit.SECONDS);
                }));
            }
            for(int i=0;i<2;i++){
                var left=jobs.get(i*2).get(45,TimeUnit.SECONDS);
                var right=jobs.get(i*2+1).get(45,TimeUnit.SECONDS);
                check(left.receipt().equals(right.receipt())&&left.xp()==right.xp()&&left.gold()==right.gold()
                        &&left.materials().equals(right.materials()),"results");
                check((left.creditedNow()?1:0)+(right.creditedNow()?1:0)==(warm?0:1),"duplicates");
                getLogger().info("contest-result "+kills.get(i).encounter()+" "+left.receipt()+" "+left.creditedNow()+" "+right.creditedNow());
            }
        }finally{pool.shutdown();}
    }
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"contest-failed",t);}
    public void onEnable(){
        Bukkit.getPluginManager().registerEvents(this,this);
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.contest")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var a=field(field(core.getCombat(),"skills"),"valthera");
                var loot=(ValtheraLoot)field(a,"loot");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(ids.size()==5&&new HashSet<>(ids).size()==5,"owners");
                boolean warm=Boolean.getBoolean("qa.warm");
                var kills=prepare(a,ids,warm);
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{contest(loot,kills,ids,warm);getLogger().info("contest-verified warm="+warm);}
                    catch(Throwable t){fail(t);}
                    finally{getLogger().info("contest-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("contest-finished");}
        },60);
    }
}
