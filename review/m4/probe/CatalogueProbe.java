package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.AuctionManager;
import com.ashenrealms.rpg.character.AuctionManager.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.*;
import static qa.BossHealthProbe.check;

/** Uses an isolated synthetic auction snapshot. No inventory or client events. */
public final class CatalogueProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            check(Boolean.getBoolean("qa.fit")&&Bukkit.getIp().equals("127.0.0.1")
                &&Bukkit.getPort()==25755&&Bukkit.getOnlinePlayers().isEmpty()
                &&Path.of("").toAbsolutePath().endsWith(Path.of(".runtime_sandbox","m4_townwalk17","economy","server")),"sandbox only");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            check(core.getCommand("ah")!=null&&core.getCommand("ah").getExecutor()!=core,"registration");
            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                try{run(core);}catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",e);}
            });
        },140);
    }
    private void run(AshenRPG core)throws Exception{
        Path base=Path.of("catalogue18");
        boolean warm=Files.exists(base.resolve("restart"));
        var manager=core.getCharacterManager();
        var market=new AuctionManager(core.getDatabaseManager(),manager);
        var members=new ArrayList<Member>();
        for(String line:Files.readAllLines(base.resolve("owners.txt"))){
            UUID id=UUID.fromString(line);
            var session=manager.sessions().beginSession(id);
            var player=manager.loadPlayer(id,"QA"+members.size(),session.sessionEpoch()).join().orElseThrow();
            check(player.generation()==1,"generation");
            members.add(new Member(session,1));
        }
        var seller=members.get(1);var b=members.get(2);var c=members.get(3);
        var ids=Files.readAllLines(base.resolve("ids.txt"));
        var lots=new ArrayList<Lot>();
        for(int i=0;i<7;i++)lots.add(new Lot(UUID.fromString(ids.get(i)),seller.id(),1,"stone_t3",
            i==0?3:i==1?2:1,i==0?4:i==1?3:i,100+i));
        if(!warm){
            for(var lot:lots)check(market.list(seller,lot).join()==Result.LISTED,"listing");
            manager.unloadPlayer(seller.id(),seller.session().sessionEpoch()).join();
            check(manager.getCached(seller.id()).isEmpty(),"offline");
            for(var m:List.of(b,c)){
                var first=market.catalogue(m,1,false,"stone_t3").join();
                var last=market.catalogue(m,2,false,"stone_t3").join();
                check(first.lots().equals(lots.subList(0,6))&&first.more(),"page one");
                check(last.lots().equals(lots.subList(6,7))&&!last.more(),"page two");
                check(market.catalogue(m,1,false,"stone_t2").join().lots().isEmpty(),"filter");
            }
            var left=market.buy(b,lots.getFirst());
            var right=market.buy(c,lots.getFirst());
            check(Set.of(left.join(),right.join()).equals(Set.of(Result.BOUGHT,Result.UNAVAILABLE)),"contested purchase");
            getLogger().info("catalogue contest sellerOffline=true left="+left.join()+" right="+right.join());
        }else{
            check(manager.getCached(seller.id()).orElseThrow().getGold()==4,"seller credit");
            check(market.history(seller,lots.getFirst().id()).join().getFirst().status()==Status.SOLD,"sold");
            check(market.catalogue(seller,1,true,"stone_t3").join().lots().equals(lots.subList(1,7)),"own listings");
        }
        for(var m:List.of(b,c)){
            var six=market.catalogue(m,1,false,"stone_t3").join();
            check(six.lots().equals(lots.subList(1,7))&&!six.more(),"six remaining");
            var history=market.history(m,lots.getFirst().id()).join();
            long gold=manager.getCached(m.id()).orElseThrow().getGold();
            check(history.isEmpty()?gold==150:history.size()==1&&history.getFirst().status()==Status.BOUGHT&&gold==146,"buyer");
        }
        if(warm){
            for(var lot:lots.subList(1,7))check(market.cancel(seller,lot).join()==Result.RETURNED,"cancel");
            check(market.catalogue(b,1,false,"stone_t3").join().lots().isEmpty(),"empty");
            check(market.buy(c,lots.getLast()).join()==Result.UNAVAILABLE,"stale listing");
        }
        for(var m:members)if(warm||m!=seller)manager.unloadPlayer(m.id(),m.session().sessionEpoch()).join();
        getLogger().info("survey-ended catalogue warm="+warm+" open="+(warm?0:6));
    }
}
