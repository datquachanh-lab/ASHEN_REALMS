package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.*;
import static qa.BossHealthProbe.check;

/** Only for the synthetic 5-player trade fixture on a local, empty test server. */
public final class EconomyProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            check(Boolean.getBoolean("qa.fit")&&Bukkit.getIp().equals("127.0.0.1")
                    && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                try{verify(core);}
                catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",e);}
            });
        },120);
    }
    void verify(AshenRPG core)throws Exception{
        var folder=Path.of("economy17");
        boolean warm=Files.exists(folder.resolve("restart"));
        var people=core.getCharacterManager();
        var db=core.getDatabaseManager();
        var guilds=new GuildManager(db,people);
        var vault=guilds.vault();
        var trade=new TradeManager(db,people);
        var market=new AuctionManager(db,people);
        var members=new ArrayList<Member>();
        for(var line:Files.readAllLines(folder.resolve("owners.txt"))){
            var id=UUID.fromString(line);
            var session=people.sessions().beginSession(id);
            var row=people.loadPlayer(id,"QA"+members.size(),session.sessionEpoch()).join().orElseThrow();
            check(row.generation()==1,"generation");
            members.add(new Member(session,1));
        }
        var leader=members.get(0);var seller=members.get(1);var buyer=members.get(2);
        var tx=Files.readAllLines(folder.resolve("ids.txt")).stream().map(UUID::fromString).toList();
        var pay=tx.get(0);var give=tx.get(1);var swap=tx.get(2);var lot=tx.get(3);
        if(!warm){
            check(guilds.create(leader,"Dawn").join(),"create");
            for(var m:List.of(seller,buyer))check(guilds.accept(m,guilds.invite(leader,m,1),2).join(),"accept");
        }
        var g=GuildManager.parse(people.getCached(leader.id()).orElseThrow().getGuildId());
        var asset="stone_t3";
        var stones=new TradeManager.Leg(asset,2);var coins=new TradeManager.Leg("gold",30);
        if(!warm){
            check(vault.move(pay,g,seller,seller,true,asset,4).join()==GuildVault.Result.APPLIED,"deposit");
            check(vault.move(give,g,leader,buyer,false,asset,3).join()==GuildVault.Result.APPLIED,"give");
            var agreement=new TradeManager.Agreement(new TradeManager.Offer(swap,seller,buyer,stones,coins,8));
            check(!agreement.confirm(seller,swap,9)&&agreement.confirm(buyer,swap,10),"consent");
            check(trade.settle(agreement,11).join()==TradeManager.Result.APPLIED,"trade");
            var offer=new AuctionManager.Lot(lot,seller.id(),1,asset,3,120,123);
            check(market.list(seller,offer).join()==AuctionManager.Result.LISTED,"list");
            check(market.history(seller,lot).join().getFirst().status()==AuctionManager.Status.OPEN,"open");
            check(market.buy(buyer,offer).join()==AuctionManager.Result.BOUGHT,"buy");
        }
        check(vault.view(g,leader).join().equals(Map.of(asset,1L)),"reserve");
        check(people.getCached(seller.id()).orElseThrow().getGold()==150&&people.getCached(buyer.id()).orElseThrow().getGold()==0,"gold");
        for(var m:members){
            boolean s=m==seller,b=m==buyer;
            var a=trade.history(m,null).join();
            check(a.equals(trade.history(m,swap).join())&&a.equals(s||b?List.of(new TradeManager.Statement(swap,s?stones:coins,s?coins:stones)):List.of()),"trade read");
            var l=market.history(m,null).join();
            check(l.equals(market.history(m,lot).join())&&l.equals(s||b?List.of(new AuctionManager.Statement(lot,asset,3,120,s?AuctionManager.Status.SOLD:AuctionManager.Status.BOUGHT)):List.of()),"market read");
            if(s||b||m==leader){
                var p=new GuildVault.Entry(pay,true,asset,4);var r=new GuildVault.Entry(give,false,asset,3);
                check(vault.history(g,m,null).join().equals(s?List.of(p):b?List.of(r):List.of()),"personal");
                check(vault.history(g,m,pay).join().equals(b?List.of():List.of(p)),"payment");
                check(vault.history(g,m,give).join().equals(s?List.of():List.of(r)),"distribution");
            }
        }
        for(var m:members)people.unloadPlayer(m.id(),m.session().sessionEpoch()).join();
        getLogger().info("survey-ended economy warm="+warm+" owners=5 history=29");
    }
}
