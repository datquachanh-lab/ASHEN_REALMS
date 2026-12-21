package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Synthetic viewer positions. All map blocks, spawning, host registry and zone checks are real. */
public final class DesertProbe extends JavaPlugin {
    private World w;
    private Object adapter;
    private Map<UUID,?> live;
    private final List<Viewer> viewers=new ArrayList<>();
    private void pulse(List<Viewer> points){
        call(adapter,"spawnHunts",new Class[]{World.class,List.class},w,points);
    }

    private Frontier rules;
    private final List<Point> points=List.of(new Point(230,-220),new Point(230,220),new Point(-230,-220),new Point(-230,220),new Point(-230,-600),new Point(220,-590));
    private int batch;
    private boolean done;
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskTimer(this,()->{
            if(done)return;
            try{
                if(batch==0)run();
                sample();
                if(++batch==240)finish();
            }catch(Throwable err){
                getLogger().log(java.util.logging.Level.SEVERE,"desert-failed",err);
                finish();
            }
        },50,2);
    }
    private void finish(){
        done=true;
        if(w!=null)w.removePluginChunkTickets(this);
        if(batch!=240){getLogger().info("desert-finished batches="+batch);return;}
        try{settle();}catch(Exception e){getLogger().log(java.util.logging.Level.SEVERE,"desert-failed",e);getLogger().info("desert-finished");}
    }
    private void settle() throws Exception {
        var route=(FrontierRoute)field(adapter,"route");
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
            check(original.isOccluding(),"ground");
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
            getLogger().info("desert-npc="+site.id()+" uuid="+npc.getUniqueId()+" xyz="+site.x()+","+site.y()+","+site.z());
        }
        call(view,"refresh",new Class[]{World.class,List.class},w,List.of());
        check(active.isEmpty(),"retire");

        var owner=UUID.fromString(java.nio.file.Files.readString(java.nio.file.Path.of("owner.txt")).trim());
        var loot=(ValtheraLoot)field(adapter,"loot");
        Bukkit.getScheduler().runTaskAsynchronously(this,()->{
            try{
                var krag=rules.quests().giver(1);
                var zul=rules.quests().giver(3);
                check(journal.visitFrontier(owner,1,"npc_world_01_quest",route,4).join().completed()==0,"foreign");
                var first=journal.visitFrontier(owner,1,krag,route,4).join();
                check(first.completed()==1 && first.award().gold()==600,"first");
                check(journal.visitFrontier(owner,1,krag,route,4).join().award()==null,"repeat");
                long total=first.gold();
                for(int i=0;i<14;i++){
                    var kill=new ValtheraLoot.Kill(UUID.randomUUID(),owner,1,"drakgor_bone_vulture",24,23);
                    var award=loot.settle(kill).join();
                    check(award.creditedNow() && !loot.settle(kill).join().creditedNow(),"kill");
                    total+=award.gold();
                }
                var counts=journal.visitFrontier(owner,1,zul,route,4).join();
                check(counts.completed()==1 && counts.counts().get("hunt")==14 && counts.gold()==total,"counter");
                check(journal.admitted(owner,1,route,4).join(),"first floor proof");
                var mini=new ValtheraLoot.Kill(UUID.randomUUID(),owner,1,"drakgor_bone_leviathan",30,23);
                var gain=loot.settle(mini).join();
                check(gain.creditedNow() && !loot.settle(mini).join().creditedNow()
                        && gain.materials().keySet().equals(Set.of("mat_floor_07","mat_floor_08","stone_t4")),"mini");
                var reward=journal.visitFrontier(owner,1,krag,route,4).join();
                check(reward.completed()==2 && reward.award().stones().equals(Map.of("stone_t4",2))
                        && reward.gold()==total+gain.gold()+1200,"quest");
                check(!journal.admitted(owner,1,route,5).join(),"locked");
                getLogger().info("desert-verified="+owner+" gen=1 hunt=14 first="+first.gold()+" total="+total);
            }catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"desert-failed",err);}
            finally{getLogger().info("desert-finished");}
        });
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        check(Boolean.getBoolean("qa.desert") && Bukkit.getIp().equals("127.0.0.1") &&
                new java.io.File("floor_04_drakgor/level.dat").isFile(),"sandbox only");
        w=Bukkit.createWorld(new WorldCreator("floor_04_drakgor").type(WorldType.FLAT).generateStructures(false));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.desert"),"isolated");

        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        rules=((FrontierRoute)field(adapter,"route")).floor(4);
        live=(Map<UUID,?>)field(adapter,"hosts");
        check(live.isEmpty(),"initial");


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
            check(ValtheraHost.owns(h,spec.id()) && spec.id().startsWith("drakgor_"),"foreign");
            getLogger().info("desert-host="+batch+" uuid="+id+" model="+spec.id()+" level="+field(host,"level"));
            if(zone.normal().contains(spec.id()))normal++;
            else{
                check(zone.elite().equals(spec.id()),"foreign species");
                elite++;
                getLogger().info("desert-elite="+index+" batch="+batch+" id="+id+" species="+spec.id()+" level="+field(host,"level"));
            }
        }
        check(normal+elite<=6 && normal+elite>0,"cap");
        getLogger().info("desert-zone="+index+" batch="+batch+" normal="+normal+" elite="+elite);
        for(var id:Set.copyOf(live.keySet()))call(adapter,"retire",new Class[]{Mob.class},w.getEntity(id));
        if(batch%40==39)w.removePluginChunkTickets(this);
    }
}
