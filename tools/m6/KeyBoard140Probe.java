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

public final class KeyBoard140Probe extends JavaPlugin {
    static void check(boolean ok,String detail){if(!ok)throw new IllegalStateException(detail);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            check(Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25757
                    && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                try{
                    var dir=Path.of("").toRealPath();
                    check(dir.endsWith(Path.of(".runtime_sandbox","m4_keyboard140","server")),"folder");
                    verify(Files.createDirectory(dir.resolveSibling("wallet-test")));
                    getLogger().info("KeyBoard140 verified 63 distinct market links, orders, balances and reopen");
                }catch(Throwable failure){getLogger().log(java.util.logging.Level.SEVERE,"KeyBoard140 failed",failure);}
            });
        },50L);
    }
    private static Member member(CharacterManager people,UUID id){
        var session=people.sessions().beginSession(id);
        var data=people.loadPlayer(id,"QA",session.sessionEpoch()).join().orElseThrow();
        return new Member(session,data.generation());
    }
    private static void collect(Component component,List<String> links){
        var click=component.clickEvent();
        if(click!=null)links.add(click.value());
        component.children().forEach(child->collect(child,links));
    }
    private void verify(Path dir)throws Exception{
        var sellers=new ArrayList<UUID>();
        for(int f=1;f<=7;f++)sellers.add(UUID.randomUUID());
        UUID customer=UUID.randomUUID();
        var type=Class.forName("com.ashenrealms.rpg.listeners.HuntKeyBoard");
        var method=type.getDeclaredMethod("lines",BossFragments.View.class,java.util.function.IntFunction.class,boolean.class);
        method.setAccessible(true);
        var codec=GsonComponentSerializer.gson();
        for(boolean reopen:List.of(false,true)){
            var db=new DatabaseManager(dir.resolve("market.db").toFile(),DatabaseManager.identityMigrations(),getLogger());
            db.initialize();
            try{
                var repo=new CharacterRepository();
                var people=CharacterManager.open(db,repo,null,getLogger(),dir);
                var subjects=new ArrayList<>(sellers);
                subjects.add(customer);
                if(!reopen)for(var id:subjects){
                    var data=CharacterData.createNew(id,"QA",Race.HUMAN,1,123);
                    data.setPlayerClass(PlayerClass.VANGUARD);
                    data.setTutorialCompleted(true);
                    check(db.forCharacter(id,c->repo.insert(c,data)).join(),"insert");
                }
                var buyer=member(people,customer);
                var actors=sellers.stream().map(id->member(people,id)).toList();
                var market=new AuctionManager(db,people);
                var expected=new HashMap<String,Lot>();
                if(!reopen){
                    people.creditGoldAsync(customer,63).join();
                    for(int f=1;f<=7;f++){
                        var seller=actors.get(f-1);
                        var assets=new ArrayList<String>();
                        assets.add("chest_"+f);
                        for(int i=1;i<=4;i++){
                            assets.add("key_"+f+"_"+i);
                            assets.add("summon_"+f+"_"+i);
                        }
                        db.forGeneration(seller.id(),1,c->{
                            var wallet=new MaterialWalletRepository();
                            for(var id:assets)wallet.credit(c,seller.id(),id,1);
                            return null;
                        }).join();
                        for(var id:assets){
                            var lot=new Lot(UUID.randomUUID(),seller.id(),1,id,1,1,123);
                            check(market.list(seller,lot).join()==Result.LISTED,"post "+id);
                            expected.put(id,lot);
                        }
                    }
                    for(int f=1;f<=7;f++){
                        var view=BossFragments.request(db,customer,1,f,-1).join();
                        var links=new ArrayList<String>();
                        java.util.function.IntFunction<String> names=i->"B"+i;
                        for(Object line:(List<?>)method.invoke(null,view,names,true))
                            collect(codec.deserialize(codec.serialize((Component)line)),links);
                        check(links.remove("/ah wallet") && links.size()==9,"board");
                        for(var command:links){
                            check(command.startsWith("/ah find "),"read command");
                            String asset=command.substring("/ah find ".length());
                            check(asset.split("_")[1].equals(""+f),"floor");
                            var lot=Objects.requireNonNull(expected.remove(asset));
                            var page=market.catalogue(buyer,1,false,asset).join();
                            check(!page.more() && page.lots().equals(List.of(lot)),"mixed lots");
                            check(market.buy(buyer,lot).join()==Result.BOUGHT,"buy");
                        }
                    }
                    check(expected.isEmpty(),"missing links");
                }
                for(var seller:actors)check(market.wallet(seller).join().equals(new Wallet(9,List.of())),"seller");
                var wallet=market.wallet(buyer).join();
                check(wallet.gold()==0 && wallet.stock().size()==63 && wallet.stock().stream().allMatch(t->t.quantity()==1),"buyer");
                check(market.browse(buyer,1,false).join().isEmpty() && !db.requiresReconciliation(),"open orders");
            }finally{db.shutdown();}
        }
    }
}
