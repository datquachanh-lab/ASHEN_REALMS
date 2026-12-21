package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.GuildManager;
import com.ashenrealms.rpg.world.MobModels;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Membership and model checks on a fresh synthetic SQLite fixture. No inventory, AI or client input. */
public final class VaultProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.vault") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                boolean warm=Boolean.getBoolean("qa.warm");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var manager=core.getCharacterManager();
                var guild=new GuildManager(core.getDatabaseManager(),manager);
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
                getLogger().info("vault-models allowed="+allowed+" denied="+denied);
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
                        var a=members.getFirst();
                        if(!warm){
                            check(guild.create(a,"Dawn").join(),"create");
                            check(!guild.create(members.get(1),"DAWN").join(),"duplicate");
                            for(var guest:members.subList(1,4)){
                                var offer=guild.invite(a,guest,10);
                                check(guild.accept(guest,offer,11).join(),"accept");
                            }
                            check(guild.leave(members.get(3)).join(),"leave");
                        }
                        var g=GuildManager.parse(manager.getCached(a.id()).orElseThrow().getGuildId());
                        var b=members.get(1);
                        var c=members.get(2);
                        var store=guild.vault();
                        var pay=UUID.nameUUIDFromBytes(("pay"+b.id()).getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        var take=UUID.nameUUIDFromBytes(("take"+c.id()).getBytes(java.nio.charset.StandardCharsets.UTF_8));
                        var expected=warm?"REPLAY":"APPLIED";
                        check(store.move(pay,g,b,b,true,"stone_t3",9).join().name().equals(expected),"deposit");
                        check(store.move(take,g,a,c,false,"stone_t3",7).join().name().equals(expected),"allocate");
                        check(store.move(take,g,a,c,false,"stone_t3",7).join().name().equals("REPLAY"),"replay");
                        check(store.move(UUID.randomUUID(),g,b,c,false,"stone_t3",1).join().name().equals("DENIED"),"role");
                        check(store.move(UUID.randomUUID(),g,a,b,false,"stone_t3",3).join().name().equals("INSUFFICIENT"),"overdraw");
                        check(store.view(g,c).join().equals(Map.of("stone_t3",2L)),"stock");
                        getLogger().info("vault-transfer "+expected+" pay="+pay+" take="+take+" stock=2");
                        check(!guild.leave(a).join(),"disband");
                        for(int i=0;i<5;i++){
                            var m=members.get(i);
                            var row=manager.getCached(m.id()).orElseThrow();
                            check((row.getGuildId()!=null)==(i<3),"cache");
                            check(guild.list(m).join().size()==(i<3?3:0),"roster");
                            manager.unloadPlayer(m.id(),m.session().sessionEpoch()).join();
                        }
                        check(manager.reviewReset(a.id(),1).join().guildMember(),"reset");
                        getLogger().info("vault-verified warm="+warm+" members=3 owners=5");
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("vault-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("vault-finished");}
        },60);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"vault-failed",t);}
}
