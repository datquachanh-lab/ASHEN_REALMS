package qa;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.character.AuctionManager.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.database.*;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import java.nio.file.*;
import com.ashenrealms.rpg.world.valthera.BossFragments;
import java.util.*;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;

public final class Fragments138Probe extends JavaPlugin {
    static void check(boolean ok,String detail){if(!ok)throw new IllegalStateException(detail);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            check(Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25757
                    && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                try{
                    var dir=Path.of("").toRealPath();
                    check(dir.endsWith(Path.of(".runtime_sandbox","m4_fragments138","server")),"folder");
                    verify(Files.createDirectory(dir.resolveSibling("wallet-test")));
                    getLogger().info("Fragments138 verified shard purchase, bound access, chest and reopen");
                }catch(Throwable failure){getLogger().log(java.util.logging.Level.SEVERE,"Fragments138 failed",failure);}
            });
        },50L);
    }
    private static Member member(CharacterManager people,UUID id){
        var session=people.sessions().beginSession(id);
        var data=people.loadPlayer(id,"QA",session.sessionEpoch()).join().orElseThrow();
        return new Member(session,data.generation());
    }
    private static void message(String intent,Lot lot,Quote quote,String expected)throws Exception{
        var type=Class.forName("com.ashenrealms.rpg.listeners.PaperAuction");
        var kind=Class.forName(type.getName()+"$Intent");
        var method=type.getDeclaredMethod("estimate",kind,Lot.class,Quote.class);
        method.setAccessible(true);
        var label=Arrays.stream(kind.getEnumConstants()).filter(v->v.toString().equals(intent)).findFirst().orElseThrow();
        var codec=GsonComponentSerializer.gson();
        var json=codec.serialize((Component)method.invoke(null,label,lot,quote));
        var text=PlainTextComponentSerializer.plainText().serialize(codec.deserialize(json));
        check(text.contains(expected) && !json.contains("run_command"),text);
    }
    private void verify(Path dir)throws Exception{
        var seller=UUID.randomUUID();var first=UUID.randomUUID();var second=UUID.randomUUID();
        var lot=new Lot(UUID.randomUUID(),seller,1,"summon_1_1",3,120,123);
        var unsold=new Lot(UUID.randomUUID(),seller,1,"summon_1_1",2,130,124);
        for(boolean reopen:List.of(false,true)){
            var db=new DatabaseManager(dir.resolve("market.db").toFile(),DatabaseManager.identityMigrations(),getLogger());
            db.initialize();
            try{
                var repo=new CharacterRepository();
                var people=CharacterManager.open(db,repo,null,getLogger(),dir);
                if(!reopen)for(var id:List.of(seller,first,second)){
                    var data=CharacterData.createNew(id,"QA",Race.HUMAN,1,123);
                    data.setPlayerClass(PlayerClass.VANGUARD);
                    data.setTutorialCompleted(true);
                    check(db.forCharacter(id,c->repo.insert(c,data)).join(),"insert");
                }
                var a=member(people,seller);var b=member(people,first);var c=member(people,second);
                var market=new AuctionManager(db,people);
                if(!reopen){
                    db.forGeneration(seller,1,conn->{
                        new MaterialWalletRepository().credit(conn,seller,"summon_1_1",10);
                        return null;
                    }).join();
                    for(var id:List.of(first,second))people.creditGoldAsync(id,150).join();
                    message("POST",lot,market.quote(a,lot,true).join(),"10 → 7");
                    check(market.list(a,lot).join()==Result.LISTED,"post");
                    for(var m:List.of(b,c))message("BUY",lot,market.quote(m,lot,false).join(),"150 → 30");
                    var paid=market.buy(b,lot);
                    var lost=market.buy(c,lot);
                    check(paid.join()==Result.BOUGHT && lost.join()==Result.UNAVAILABLE,"contested sale");
                    message("BUY",lot,market.quote(c,lot,false).join(),"Lô đã đóng");
                    check(market.list(a,unsold).join()==Result.LISTED,"post 2");
                    message("RETURN",unsold,market.quote(a,unsold,false).join(),"5 → 7");
                    message("BUY",unsold,market.quote(b,unsold,false).join(),"Thiếu 100 vàng");
                    check(market.cancel(a,unsold).join()==Result.RETURNED,"return");
                    db.forGeneration(first,1,conn->{
                        var wallet=new MaterialWalletRepository();
                        for(int i=1;i<=4;i++)wallet.credit(conn,first,"key_1_"+i,1);
                        wallet.credit(conn,first,"chest_1",1);
                        return null;
                    }).join();
                    check(BossFragments.request(db,first,1,1,1).join().count("summon_1_1")==0,"bound");
                    check(BossFragments.request(db,first,1,1,0).join().bound().size()==2,"key");
                    check(BossFragments.request(db,first,1,1,5).join().count("chest_1")==0,"open");

                }
                check(market.wallet(a).join().equals(new Wallet(120,List.of(new Stock("summon_1_1",7)))),"seller");
                check(market.wallet(b).join().gold()==30,"buyer gold");
                var status=BossFragments.request(db,first,1,1,-1).join();
                check(status.bound().equals(Set.of(0,1)),"unlock");
                check(BossFragments.request(db,second,1,1,-1).join().bound().isEmpty(),"other character");
                check(BossFragments.request(db,first,1,2,-1).join().bound().isEmpty(),"other floor");
                long shards=0;
                for(int i=1;i<=4;i++)shards+=status.count("summon_1_"+i);
                check(shards>=1 && shards<=2 && status.count("mat_floor_01")+status.count("mat_floor_02")==1,"chest");

                check(market.wallet(c).join().equals(new Wallet(150,List.of())),"other");
                check(market.history(c,null).join().isEmpty() && market.history(b,null).join().size()==1
                        && market.history(a,null).join().size()==2 && market.browse(c,1,false).join().isEmpty(),"history");
                check(!db.requiresReconciliation(),"uncertain");
            }finally{db.shutdown();}
        }
    }
}
