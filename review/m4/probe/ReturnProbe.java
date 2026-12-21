package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.world.TowerPortal;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class ReturnProbe extends JavaPlugin {
    private int index;
    private Object skills;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::next,50);}
    private void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"return-failed",e);
        getLogger().info("return-finished");
    }
    @SuppressWarnings("unchecked")
    private CompletableFuture<Boolean> allowed(SessionKey s,CharacterData row,TowerPortal.Route r)throws Exception{
        return (CompletableFuture<Boolean>)call(skills,"savedAccess",new Class[]{SessionKey.class,CharacterData.class,TowerPortal.Route.class},s,row,r);
    }
    private void next(){
        try{
            check(Boolean.getBoolean("qa.return") && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            skills=field(core.getCombat(),"skills");
            var manager=core.getCharacterManager();
            UUID id=UUID.fromString(Files.readAllLines(Path.of("owners.txt")).get(index));
            var s=manager.sessions().beginSession(id);
            manager.loadPlayer(id,"QA",s.sessionEpoch()).whenComplete((opt,error)->Bukkit.getScheduler().runTask(this,()->{
                try{
                    if(error!=null)throw new IllegalStateException(error);
                    var row=opt.orElseThrow();
                    check(row.generation()==1,"generation");
                    var other=CharacterData.createNew(id,"QA",row.getRace(),1,123L).withIdentity(2,null);
                    other.setTutorialCompleted(true);
                    other.setPlayerClass(row.getPlayerClass());
                    var worlds=new ArrayList<>(TowerPortal.FLOORS);
                    worlds.add(TowerPortal.FINALE);
                    List<CompletableFuture<Void>> checks=new ArrayList<>();
                    for(String w:worlds){
                        var r=Objects.requireNonNull(TowerPortal.entryFor(w));
                        checks.add(allowed(s,row,r).thenAccept(ok->{if(!ok)throw new AssertionError("denied "+w);}));
                        checks.add(allowed(s,null,r).thenAccept(ok->{if(ok)throw new AssertionError("missing "+w);}));
                        checks.add(allowed(new SessionKey(id,s.sessionEpoch()+10),row,r).thenAccept(ok->{if(ok)throw new AssertionError("epoch "+w);}));
                        checks.add(allowed(s,other,r).thenAccept(ok->{if(ok)throw new AssertionError("generation "+w);}));
                        check(allowed(new SessionKey(UUID.randomUUID(),s.sessionEpoch()),row,r).isCompletedExceptionally(),"uuid");
                    }
                    CompletableFuture.allOf(checks.toArray(CompletableFuture[]::new)).whenComplete((v,problem)->Bukkit.getScheduler().runTask(this,()->{
                        if(problem!=null){fail(problem);return;}
                        getLogger().info("return-row "+index+" "+id+" routes=8 checks=40");
                        if(++index<7){next();return;}
                        getLogger().info("return-verified warm="+Boolean.getBoolean("qa.warm"));
                        getLogger().info("return-finished");
                    }));
                }catch(Throwable e){fail(e);}
            }));
        }catch(Throwable e){fail(e);}
    }
}
