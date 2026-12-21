package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import org.bukkit.*;
import java.nio.file.*;
import java.util.concurrent.CompletableFuture;
import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Synthetic viewer positions. All map blocks, spawning, host registry and zone checks are real. */
public final class SummitProbe extends JavaPlugin {
    private World w;
    private Object adapter;
    private Map<UUID,?> live;
    private final List<Viewer> viewers=new ArrayList<>();
    private void pulse(List<Viewer> points){
        call(adapter,"spawnHunts",new Class[]{World.class,List.class},w,points);
    }

    private Frontier rules;
    private final List<Point> points=List.of(new Point(230,-220),new Point(230,220),new Point(-230,-220),new Point(-230,220),new Point(-230,-600),new Point(220,-590));
    private int batch, number=5;
    private boolean done;
    private final Set<UUID> worlds=new HashSet<>();
    private final List<Frontier> regions=new ArrayList<>();
    private AshenRPG core;
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(done)return;
            try{
                if(batch==0)open();
                sample();
                if(++batch==240){
                    w.removePluginChunkTickets(this);
                    batch=0;
                    if(++number==8){done=true;settle();}
                }
            }catch(Throwable e){fail(e);}
        },60,2);
    }
    private void fail(Throwable e){
        done=true;
        getLogger().log(java.util.logging.Level.SEVERE,"summit-failed",e);
        getLogger().info("summit-finished");
    }
    private void landing(TowerPortal.Arch arch)throws Exception{
        check(Files.isRegularFile(Path.of(arch.world(),"level.dat")),"isolated world");
        w=Bukkit.createWorld(new WorldCreator(arch.world()).type(WorldType.FLAT).generateStructures(false));
        check(w!=null && worlds.add(w.getUID()) && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL,"world");
        var gate=Class.forName("com.ashenrealms.rpg.listeners.TrainingGate",true,core.getClass().getClassLoader())
                .getDeclaredMethod("safeLanding",Location.class,Material.class,String.class);
        gate.setAccessible(true);
        var pos=new Location(w,arch.x()+.5,arch.y(),arch.z()+.5);
        var block=w.getBlockAt(arch.x(),arch.y()-1,arch.z());
        check(block.getType().isAir() && !(Boolean)gate.invoke(null,pos,Material.GOLD_BLOCK,arch.world()),"missing marker");
        block.setType(Material.GOLD_BLOCK,false);
        check((Boolean)gate.invoke(null,pos,Material.GOLD_BLOCK,arch.world()),"landing");
        pos.getBlock().setType(Material.STONE,false);
        check(!(Boolean)gate.invoke(null,pos,Material.GOLD_BLOCK,arch.world()),"obstruction");
        pos.getBlock().setType(Material.AIR,false);
        getLogger().info("summit-landing="+arch.world()+" y="+arch.y()+" uuid="+w.getUID());
    }
    private void open()throws Exception{
        check(Boolean.getBoolean("qa.summit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getOnlinePlayers().isEmpty(),"isolated");
        core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        rules=((FrontierRoute)field(adapter,"route")).floor(number);
        regions.add(rules);
        live=(Map<UUID,?>)field(adapter,"hosts");
        if(number==5)landing(TowerPortal.HOME);
        var town=TowerPortal.upperTown(rules.worldName());
        var origin=TowerPortal.entrance(number);
        var travel=TowerPortal.route(origin.world(),origin.x(),origin.y(),origin.z());
        var back=TowerPortal.route(town.world(),0,town.y(),84);
        check(town.equals(travel.destination(null)) && back.destination(null).equals(TowerPortal.HOME),"route");
        for(var r:List.of(travel,back))check((Boolean)call(skills,"routeEnabled",new Class[]{TowerPortal.Route.class},r),"closed");
        landing(town);
        var view=field(adapter,"givers");
        var journal=(ValtheraJournal)field(view,"journal");
        var active=(Map<Valthera.Giver,Villager>)field(view,"active");
        var locations=new ArrayList<Location>();
        for(var site:rules.givers()){
            w.addPluginChunkTicket(site.x()>>4,site.z()>>4,this);
            var base=w.getBlockAt(site.x(),site.y()-1,site.z());
            var original=base.getType();
            check(w.getHighestBlockYAt(site.x(),site.z())==65,"plain fixture");
            for(int y=site.y();y<=65;y++)w.getBlockAt(site.x(),y,site.z()).setType(Material.AIR,false);
            check(original.isAir(),"fixture support");base.setType(Material.STONE,false);
            locations.add(new Location(w,site.x(),site.y(),site.z()));
        }
        call(view,"refresh",new Class[]{World.class,List.class},w,List.of());
        check(active.isEmpty(),"vacant");
        call(view,"refresh",new Class[]{World.class,List.class},w,locations);
        check(active.size()==3,"giver count");
        for(var site:rules.givers()){
            var npc=active.get(site);
            check(npc!=null && npc.getWorld()==w && npc.isValid() && !npc.isPersistent() && npc.isInvulnerable()
                    && npc.getLocation().getBlockX()==site.x() && npc.getLocation().getBlockY()==site.y()
                    && npc.getLocation().getBlockZ()==site.z(),"site");
            getLogger().info("summit-npc="+site.id()+" uuid="+npc.getUniqueId()+" xyz="+site.x()+","+site.y()+","+site.z());
        }
        call(view,"refresh",new Class[]{World.class,List.class},w,List.of());
        check(active.isEmpty(),"retire");

    }
    private void settle() throws Exception {
        var id=UUID.fromString(Files.readString(Path.of("owner.txt")).trim());
        var manager=core.getCharacterManager();
        var loot=(ValtheraLoot)field(adapter,"loot");
        Bukkit.getScheduler().runTaskAsynchronously(this,()->{
            try{
                long epoch=manager.sessions().beginSession(id).sessionEpoch();
                var row=manager.loadPlayer(id,"QA",epoch).join().orElseThrow();
                check(row.generation()==1 && row.getLevel()==50 && row.getXp()==0 && row.getCurrentFloor()==1,"profile");
                check(manager.mayEnterDawnwatch(id,1,epoch).join() && !manager.mayEnterDawnwatch(id,1,epoch+1).join()
                        && !manager.mayEnterDawnwatch(id,2,epoch).join(),"origin");
                for(var f:regions){
                    int n=f.floor();
                    check(TowerPortal.profileSnapshot(row,f.worldName()).getCurrentFloor()==n && row.getCurrentFloor()==1,"projection");
                    var sig=new Class[]{UUID.class,long.class,int.class};
                    for(int i=0;i<2;i++)check(Boolean.TRUE.equals(((CompletableFuture<?>)call(adapter,"upperPassage",sig,id,1L,n)).join()),"denied");
                    var kill=new ValtheraLoot.Kill(UUID.randomUUID(),id,1,f.lairs().getFirst().mob(),f.guardian().maxLevel(),50);
                    var reward=loot.settle(kill).join();
                    var retry=loot.settle(kill).join();
                    check(reward.creditedNow() && !retry.creditedNow() && reward.receipt().equals(retry.receipt()),"duplicate");
                    getLogger().info("summit-proof="+n+" owner="+id+" gen=1 reads=2 receipt="+reward.receipt());
                }
                manager.unloadPlayer(id,epoch).join();
                getLogger().info("summit-verified");
                getLogger().info("summit-finished");
            }catch(Throwable e){fail(e);}
        });
    }
    private void sample() throws Exception {
        check(Bukkit.getOnlinePlayers().isEmpty() && live.isEmpty(),"isolated");
        int index=batch/40;
        var point=points.get(index);
        if(batch%40==0) {
            for(int x=((int)point.x()-49)>>4;x<=((int)point.x()+49)>>4;x++)
                for(int z=((int)point.z()-49)>>4;z<=((int)point.z()+49)>>4;z++)
                    w.addPluginChunkTicket(x,z,this);

        }
        var zone=rules.zone(point);
        var group=List.of(new Viewer(point,66,true));
        if(batch%40==0){
            check(zone!=null,"active district");
            for(int i=0;i<15;i++)pulse(List.of(new Viewer(point,66,false)));
            check(live.isEmpty(),"unverified actor");
        }
        for(int i=0;i<60 && live.size()<6;i++)pulse(group);
        int normal=0,elite=0;
        for(var id:Set.copyOf(live.keySet())){
            var h=(Husk)w.getEntity(id);
            var host=live.get(id);
            var spec=(Valthera.Mob)field(field(host,"agent"),"spec");
            check(h!=null && h.isValid() && rules.zone(new Point(h.getX(),h.getZ()))==zone,"site");
            var visuals=Bukkit.getServicesManager().load(ValtheraHost.Visuals.class);
            var binding=((Map<?,?>)field(visuals,"tracked")).get(id);
            check(binding!=null && field(binding,"tracker")!=null && spec.id().equals(field(binding,"model")),"model");
            check(ValtheraHost.owns(h,spec.id()) && rules.roaming(spec.id()),"foreign");
            getLogger().info("summit-host="+number+"/"+batch+" uuid="+id+" model="+spec.id()+" level="+field(host,"level"));
            if(zone.normal().contains(spec.id()))normal++;
            else{
                check(zone.elite().equals(spec.id()),"foreign species");
                elite++;
                getLogger().info("summit-elite="+index+" batch="+batch+" id="+id+" species="+spec.id()+" level="+field(host,"level"));
            }
        }
        check(normal+elite<=6 && normal+elite>0,"cap");
        getLogger().info("summit-zone="+index+" batch="+batch+" normal="+normal+" elite="+elite);
        for(var id:Set.copyOf(live.keySet()))call(adapter,"retire",new Class[]{Mob.class},w.getEntity(id));
        if(batch%40==39)w.removePluginChunkTickets(this);
    }
}
