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
public final class MineQuestProbe extends JavaPlugin {
    private World w;
    private Object adapter;
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try {run();}
            catch(Throwable err){getLogger().info("mquest-finished");getLogger().log(java.util.logging.Level.SEVERE,"mquest-failed",err);}
            finally{
                if(w!=null)w.removePluginChunkTickets(this);
            }
        },50);
    }
    @SuppressWarnings("unchecked") private void run() throws Exception {
        check(Boolean.getBoolean("qa.mquest") && Bukkit.getIp().equals("127.0.0.1") &&
                new java.io.File("floor_03_khaz_drumm/level.dat").isFile(),"sandbox only");
        w=Bukkit.createWorld(new WorldCreator("floor_03_khaz_drumm").type(WorldType.FLAT).generateStructures(false));
        check("127.0.0.1".equals(Bukkit.getIp()) && Bukkit.getOnlinePlayers().isEmpty()
                && w.getWorldType()==WorldType.FLAT && w.getDifficulty()==Difficulty.NORMAL
                && Boolean.getBoolean("qa.mquest"),"isolated");

        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        Object skills=field(core.getCombat(),"skills");
        adapter=field(skills,"valthera");
        var forest=(Sylvaris)field(adapter,"forest");
        var rules=(Khazrund)field(adapter,"mines");

        var view=field(adapter,"givers");
        var journal=(ValtheraJournal)field(view,"journal");
        var active=(Map<Valthera.Giver,Villager>)field(view,"active");
        var locations=new ArrayList<Location>();
        for(var site:rules.givers()){
            w.addPluginChunkTicket(site.x()>>4,site.z()>>4,this);
            var base=w.getBlockAt(site.x(),site.y()-1,site.z());
            check(w.getHighestBlockYAt(site.x(),site.z())==65,"plain fixture");
            for(int y=site.y();y<=65;y++)w.getBlockAt(site.x(),y,site.z()).setType(Material.AIR,false);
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
            getLogger().info("mquest-npc="+site.id()+" uuid="+npc.getUniqueId()+" xyz="+site.x()+","+site.y()+","+site.z());
        }
        call(view,"refresh",new Class[]{World.class,List.class},w,List.of());
        check(active.isEmpty(),"retire");
        for(var site:rules.givers())w.getBlockAt(site.x(),site.y()-1,site.z()).setType(Material.AIR,false);
        var owner=UUID.fromString(java.nio.file.Files.readString(java.nio.file.Path.of("owner.txt")).trim());
        var loot=(ValtheraLoot)field(adapter,"loot");
        Bukkit.getScheduler().runTaskAsynchronously(this,()->{
            try{
                var borin=rules.quests().giver(1);
                var dain=rules.quests().giver(3);
                check(journal.visitMines(owner,1,"npc_world_01_quest",forest,rules).join().completed()==0,"foreign");
                var first=journal.visitMines(owner,1,borin,forest,rules).join();
                check(first.completed()==1 && first.award().gold()==450,"first");
                check(journal.visitMines(owner,1,borin,forest,rules).join().award()==null,"repeat");
                long total=first.gold();
                for(int i=0;i<12;i++){
                    var kill=new ValtheraLoot.Kill(UUID.randomUUID(),owner,1,"khazdrumm_basalt_crab",17,16);
                    var award=loot.settle(kill).join();
                    check(award.creditedNow() && !loot.settle(kill).join().creditedNow(),"kill");
                    total+=award.gold();
                }
                var counts=journal.visitMines(owner,1,dain,forest,rules).join();
                check(counts.completed()==1 && counts.counts().get("mine")==12 && counts.gold()==total,"counter");
                check(journal.hasFloorThreeAccess(owner,1,forest).join(),"first floor proof");
                getLogger().info("mquest-verified="+owner+" gen=1 mine=12 first="+first.gold()+" total="+total);
            }catch(Throwable err){getLogger().log(java.util.logging.Level.SEVERE,"mquest-failed",err);}
            finally{getLogger().info("mquest-finished");}
        });
    }
}
