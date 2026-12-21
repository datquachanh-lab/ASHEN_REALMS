package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.GuildManager;
import com.ashenrealms.rpg.world.MobModels;
import com.ashenrealms.rpg.character.TradeManager;
import com.ashenrealms.rpg.character.TradeManager.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Direct exchange and model checks on a fresh synthetic SQLite fixture. No inventory, AI or client input. */
public final class TradeProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.trade") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                boolean warm=Boolean.getBoolean("qa.warm");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var manager=core.getCharacterManager();
                check(core.getCommand("trade")!=null && core.getCommand("trade").getExecutor()!=core,"trade command");
                var service=new TradeManager(core.getDatabaseManager(),manager);
                var nativeIds=new TreeSet<String>();
                var worlds=new TreeSet<String>();
                try(var files=Files.walk(Path.of("plugins/BetterModel/models"))){
                    for(var path:files.filter(f->f.toString().endsWith(".bbmodel")).toList()){
                        var model=path.getFileName().toString().replace(".bbmodel","");
                        var world=MobModels.nativeWorld(model);
                        if(world.isEmpty())continue;
                        check(nativeIds.add(model)&&MobModels.matches(world.get(),model,path),"duplicate or mismatched "+model);
                        worlds.add(world.get());
                    }
                }
                check(nativeIds.size()==161 && worlds.size()==7,"models");
                int allowed=0,denied=0;
                for(var w:worlds)for(var species:nativeIds)for(var art:nativeIds){
                    if(MobModels.permits(w,species,art)){
                        check(species.equals(art)&&MobModels.nativeWorld(art).orElseThrow().equals(w),"foreign model");allowed++;
                    }else denied++;
                }
                check(allowed==161 && denied==181286,"ownership");
                getLogger().info("trade-models allowed="+allowed+" denied="+denied);
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(ids.size()==5 && new HashSet<>(ids).size()==5,"owners");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var members=new ArrayList<GuildManager.Member>();
                        for(var id:ids){
                            var session=manager.sessions().beginSession(id);
                            var row=manager.loadPlayer(id,"QA",session.sessionEpoch()).join().orElseThrow();
                            check(row.generation()==1,"generation");
                            members.add(new GuildManager.Member(session,1));
                        }
                        var seller=members.get(1);
                        var buyer=members.get(2);
                        var id=UUID.nameUUIDFromBytes(("trade"+seller.id()).getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        var o=new Offer(id,seller,buyer,new Leg("stone_t3",2),new Leg("gold",150),8);
                        var agreement=new Agreement(o);
                        check(!agreement.confirm(seller,id,9),"only one");
                        check(service.settle(agreement,10).join()==Result.DENIED,"premature");
                        check(agreement.confirm(buyer,id,11),"both");
                        var result=service.settle(agreement,12).join();
                        check(result==(warm?Result.REPLAY:Result.APPLIED),"exchange");
                        check(service.settle(agreement,12).join()==Result.REPLAY,"duplicate");
                        check(manager.getCached(seller.id()).orElseThrow().getGold()==150,"seller");
                        check(manager.getCached(buyer.id()).orElseThrow().getGold()==0,"buyer");
                        for(var m:members)manager.unloadPlayer(m.id(),m.session().sessionEpoch()).join();
                        getLogger().info("trade-transfer "+result+" seller="+o.receipt(seller)+" buyer="+o.receipt(buyer));
                        getLogger().info("trade-verified warm="+warm+" owners=5");
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("trade-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("trade-finished");}
        },60);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"trade-failed",t);}
}
