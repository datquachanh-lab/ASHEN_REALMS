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
public final class MembershipProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.membership") && Bukkit.getIp().equals("127.0.0.1")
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
                getLogger().info("membership-models allowed="+allowed+" denied="+denied);
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(ids.size()==5 && new HashSet<>(ids).size()==5,"owners");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var members=new ArrayList<GuildManager.Member>();
                        for(var id:ids){
                            var session=manager.sessions().beginSession(id);
                            var row=manager.loadPlayer(id,id.equals(ids.get(3))?"Departed":"QA",session.sessionEpoch()).join().orElseThrow();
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
                            var guest=members.get(3);
                            check(guild.previewRemoval(a,"Departed",12).join()==null,"online removal");
                            manager.unloadPlayer(guest.id(),guest.session().sessionEpoch()).join();
                            var stale=guild.previewRemoval(a,"Departed",13).join();
                            check(stale!=null,"offline preview");
                            var visit=manager.sessions().beginSession(guest.id());
                            manager.loadPlayer(guest.id(),"Departed",visit.sessionEpoch()).join().orElseThrow();
                            manager.unloadPlayer(guest.id(),visit.sessionEpoch()).join();
                            check(!guild.removeOffline(a,stale,stale.token().toString(),14).join(),"intervening login");
                            var fresh=guild.previewRemoval(a,"departed",15).join();
                            check(fresh!=null && fresh.target().equals(guest.id()),"wrong UUID");
                            check(guild.removeOffline(a,fresh,fresh.token().toString(),16).join(),"remove");
                            check(!guild.removeOffline(a,fresh,fresh.token().toString(),17).join(),"replay");
                            var rejoin=manager.sessions().beginSession(guest.id());
                            manager.loadPlayer(guest.id(),"Departed",rejoin.sessionEpoch()).join().orElseThrow();
                            members.set(3,new GuildManager.Member(rejoin,1));
                            getLogger().info("membership-offline online=denied stale=denied removed=1 replay=denied");
                        }
                        check(!guild.leave(a).join(),"disband");
                        for(int i=0;i<5;i++){
                            var m=members.get(i);
                            var row=manager.getCached(m.id()).orElseThrow();
                            check((row.getGuildId()!=null)==(i<3),"cache");
                            check(guild.list(m).join().size()==(i<3?3:0),"roster");
                            manager.unloadPlayer(m.id(),m.session().sessionEpoch()).join();
                        }
                        check(manager.reviewReset(a.id(),1).join().guildMember(),"reset");
                        getLogger().info("membership-verified warm="+warm+" members=3 owners=5");
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("membership-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("membership-finished");}
        },60);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"membership-failed",t);}
}
