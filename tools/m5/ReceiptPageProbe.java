package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.listeners.ReceiptLinks;
import com.ashenrealms.rpg.database.ItemTransactionLedger.HistoryPage;
import java.util.*;
import java.nio.file.Path;
import java.util.concurrent.*;
import java.util.function.Function;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.check;

/** QA only. Five synthetic identities, no network clients, fresh copy of a sealed fixture. */
public final class ReceiptPageProbe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getPort()==25755 && Bukkit.getOnlinePlayers().isEmpty()
                        && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"isolation");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var ids=new String(Objects.requireNonNull(getResource("owners.txt")).readAllBytes(),
                        java.nio.charset.StandardCharsets.UTF_8).lines().map(UUID::fromString).toList();
                check(new HashSet<>(ids).size()==5 && ids.size()==5,"five fixtures");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{run(core,ids);}catch(Throwable t){fail(t);}
                });
            }catch(Throwable t){fail(t);}
        },140);
    }
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error history",t);}
    private static ReceiptLinks.Query decode(ReceiptLinks channel,ClickEvent event,String expected){
        check(event.equals(ClickEvent.runCommand(expected)),"wire "+event);
        String value=event.value();
        return channel.parse(value.substring(value.indexOf(' ')+1).split(" "));
    }
    private <T> void browse(ReceiptLinks channel,String root,List<UUID> expected,Function<T,UUID> id,
                            Function<UUID,HistoryPage<T>> load){
        var codec=GsonComponentSerializer.gson();
        var query=channel.parse(root.substring(root.indexOf(' ')+1).split(" "));
        var ids=new ArrayList<UUID>();
        int pages=0,buttons=0;
        while(true){
            check(++pages<=5,"cycle");
            var page=load.apply(query.before());
            ids.addAll(page.entries().stream().map(id).toList());
            var bar=codec.deserialize(codec.serialize(channel.controls(query,page.before())));
            var events=bar.children().stream().map(Component::clickEvent).filter(Objects::nonNull).toList();
            buttons+=events.size();
            check(events.size()==(pages>1?1:0)+(page.before()!=null?1:0),"button count");
            if(pages>1){
                var latest=decode(channel,events.getFirst(),root);
                check(latest.before()==null && latest.exact()==null &&
                        load.apply(latest.before()).entries().stream().map(id).toList().equals(expected.subList(0,5)),"refresh");
            }
            if(page.before()==null)break;
            query=decode(channel,events.getLast(),root+" before "+page.before());
            check(page.before().equals(query.before()) && query.exact()==null,"anchor");
        }
        check(ids.equals(expected),"missing, reordered or duplicated "+channel);
        getLogger().info("history-ok "+channel+" entries="+ids.size()+" pages="+pages+" buttons="+buttons);
    }
    private void run(AshenRPG core,List<UUID> ids){
        var people=core.getCharacterManager();
        var db=core.getDatabaseManager();
        var guilds=new GuildManager(db,people);
        var vault=guilds.vault();
        var trade=new TradeManager(db,people);
        var market=new AuctionManager(db,people);
        var members=new ArrayList<Member>();
        try{
            for(UUID id:ids){
                var session=people.sessions().beginSession(id);
                var row=people.loadPlayer(id,"QA"+members.size(),session.sessionEpoch()).join().orElseThrow();
                check(row.generation()==1,"generation");
                members.add(new Member(session,1));
            }
            var leader=members.get(0);var seller=members.get(1);var buyer=members.get(2);
            var swaps=new ArrayList<UUID>();var lots=new ArrayList<UUID>();var deposits=new ArrayList<UUID>();
            String asset="stone_t3";
            boolean replay=getClass().getResource("/sealed.txt")!=null;
            check(replay!=(getClass().getResource("/create-sample.txt")!=null),"explicit QA mode");
            if(!replay){
                check(guilds.create(leader,"Dawn").join(),"create");
                for(var m:List.of(seller,buyer))check(guilds.accept(m,guilds.invite(leader,m,1),2).join(),"join");
            }
            var g=GuildManager.parse(people.getCached(leader.id()).orElseThrow().getGuildId());
            if(replay){
                try(var stream=getResource("sealed.txt")){
                    var lines=new String(stream.readAllBytes(),java.nio.charset.StandardCharsets.UTF_8).lines().toList();
                    check(lines.size()==24,"sealed entries");
                    for(int i=0;i<24;i++)(i<12?swaps:i<18?lots:deposits).add(UUID.fromString(lines.get(i)));
                }catch(java.io.IOException e){throw new IllegalStateException(e);}
                getLogger().info("replay-only 24 sealed entries");
            }else{
                for(int i=0;i<12;i++){
                    var left=i%2==0?seller:buyer;
                    var right=i%2==0?buyer:seller;
                    swaps.addFirst(UUID.randomUUID());
                    var consent=new TradeManager.Agreement(new TradeManager.Offer(swaps.getFirst(),left,right,
                            new TradeManager.Leg(asset,1),new TradeManager.Leg("gold",30),8));
                    check(!consent.confirm(left,swaps.getFirst(),9)&&consent.confirm(right,swaps.getFirst(),10),"consent");
                    check(trade.settle(consent,11).join()==TradeManager.Result.APPLIED,"swap");
                    if(i%2==0){
                        lots.addFirst(UUID.randomUUID());
                        var lot=new AuctionManager.Lot(lots.getFirst(),seller.id(),1,asset,1,50,123);
                        check(market.list(seller,lot).join()==AuctionManager.Result.LISTED,"open");
                        check(market.cancel(seller,lot).join()==AuctionManager.Result.RETURNED,"withdraw");
                        deposits.addFirst(UUID.randomUUID());
                        check(vault.move(deposits.getFirst(),g,seller,seller,true,asset,1).join()==GuildVault.Result.APPLIED,"deposit");
                    }
                }
            }
            browse(ReceiptLinks.TRADE,"/trade history",swaps,TradeManager.Statement::id,
                    before->trade.historyPage(seller,null,before).join());
            browse(ReceiptLinks.AUCTION,"/ah history",lots,AuctionManager.Statement::id,
                    before->market.historyPage(seller,null,before).join());
            browse(ReceiptLinks.VAULT,"/ashen guild vault history",deposits,GuildVault.Entry::tx,
                    before->vault.historyPage(g,seller,null,before).join());
            check(vault.view(g,leader).join().equals(Map.of(asset,6L)),"reserve");
            check(vault.history(g,leader,deposits.getFirst()).join().size()==1,"leader exact");
            check(vault.history(g,buyer,deposits.getFirst()).join().isEmpty(),"private");
            check(people.getCached(seller.id()).orElseThrow().getGold()==0 &&
                    people.getCached(buyer.id()).orElseThrow().getGold()==150,"gold");
        }finally{
            for(var m:members)people.unloadPlayer(m.id(),m.session().sessionEpoch()).join();
        }
        getLogger().info("survey-ended summit 24 receipts");
    }
}
