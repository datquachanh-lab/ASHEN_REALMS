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

/** Synthetic viewer positions. Temporary supports in an isolated flat world. No clients or real kills. */
public final class ForestQuestProbe extends JavaPlugin {
    private World w;
    private Object adapter;
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {run();}
            catch(Throwable err){getLogger().info("fquest-finished");getLogger().log(java.util.logging.Level.SEVERE,"fquest-failed",err);}
            finally{
                if(w!=null)w.removePluginChunkTickets(this);
            }
        },50);
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        check(Boolean.getBoolean("qa.fquest") && Bukkit.getIp().equals("127.0.0.1") &&
                new java.io.File("floor_02_sylvaris/level.dat").isFile(),"sandbox only");
        w=Bukkit.createWorld(new WorldCreator("floor_02_sylvaris").type(WorldType.FLAT).generateStructures(false));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.fquest"),"isolated");

        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        var rules=(Sylvaris)field(adapter,"forest");

        var view=field(adapter,"givers");
        var journal=(ValtheraJournal)field(view,"journal");
        var active=(Map<Valthera.Giver,Villager>)field(view,"active");
        var locations=new ArrayList<Location>();
        for(var site:rules.givers()){
            w.addPluginChunkTicket(site.x()>>4,site.z()>>4,this);
            var base=w.getBlockAt(site.x(),site.y()-1,site.z());
            check(base.getType().isAir(),"temporary stand");
            base.setType(Material.STONE,false);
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
            getLogger().info("fquest-npc="+site.id()+" uuid="+npc.getUniqueId()+" xyz="+site.x()+","+site.y()+","+site.z());
        }
        call(view,"refresh",new Class[]{World.class,List.class},w,List.of());
        check(active.isEmpty(),"retire");
        for(var site:rules.givers())w.getBlockAt(site.x(),site.y()-1,site.z()).setType(Material.AIR,false);
        var owner=UUID.fromString(java.nio.file.Files.readString(java.nio.file.Path.of("owner.txt")).trim());
        var loot=(ValtheraLoot)field(adapter,"loot");
        Bukkit.getScheduler().runTaskAsynchronously(this,()->{
            try{
                var lyra=rules.quests().giver(1);
                var theren=rules.quests().giver(3);
                check(journal.visitForest(owner,1,"npc_world_01_quest",rules).join().completed()==0,"foreign");
                var first=journal.visitForest(owner,1,lyra,rules).join();
                check(first.completed()==1 && first.award().gold()==300,"first");
                check(journal.visitForest(owner,1,lyra,rules).join().award()==null,"repeat");
                long total=first.gold();
                for(int i=0;i<10;i++){
                    var kill=new ValtheraLoot.Kill(UUID.randomUUID(),owner,1,"sylvaris_amber_beetle",9,8);
                    var award=loot.settle(kill).join();
                    check(award.creditedNow() && !loot.settle(kill).join().creditedNow(),"kill");
                    total+=award.gold();
                }
                var counts=journal.visitForest(owner,1,theren,rules).join();
                check(counts.completed()==1 && counts.counts().get("glade")==10 && counts.gold()==total,"counter");
                check(journal.hasFloorTwoAccess(owner,1).join(),"first floor proof");
                getLogger().info("fquest-verified="+owner+" gen=1 glade=10 first="+first.gold()+" total="+total);
            }catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"fquest-failed",err);}
            finally{getLogger().info("fquest-finished");}
        });
    }
}
