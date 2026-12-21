package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DatabaseManager;
import com.ashenrealms.rpg.gui.TowerDirectory;
import com.ashenrealms.rpg.world.TowerPortal.Route;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class GateProgressProbe extends JavaPlugin {
    private record Snapshot(String role,int floor,UUID id,ValtheraJournal.Directory directory,String permissions){}
    private Object skills;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::start,140);}
    private void fail(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error progress",e);}
    private void start(){
        try{
            check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                    && Bukkit.getOnlinePlayers().isEmpty() && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            skills=field(core.getCombat(),"skills");
            var adapter=field(skills,"valthera");
            var rules=(Valthera)field(adapter,"rules");
            var route=(FrontierRoute)field(adapter,"route");
            var lines=new String(getResource("snapshots.txt").readAllBytes(),java.nio.charset.StandardCharsets.UTF_8).lines().toList();
            Path folder=Path.of(lines.getFirst()).toRealPath();
            check(lines.size()==29 && folder.getParent().getParent().equals(Path.of("../../m4_townwalk33").toRealPath())
                    && folder.endsWith("snapshots"),"scratch copies");
            Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                try{
                    var rows=new ArrayList<Snapshot>();
                    for(String entry:lines.subList(1,29)) rows.add(read(folder,entry,rules,route));
                    Bukkit.getScheduler().runTask(this,()->inspect(core,rows));
                }catch(Throwable e){fail(e);}
            });
        }catch(Throwable e){fail(e);}
    }
    private Snapshot read(Path folder,String entry,Valthera rules,FrontierRoute route)throws Exception{
        var parts=entry.split(" ");
        int floor=Integer.parseInt(parts[1]);
        UUID id=UUID.fromString(parts[2]);
        Path f=folder.resolve(parts[0]+"-"+floor+".db").toRealPath();
        check(f.getParent().equals(folder) && HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256")
                .digest(Files.readAllBytes(f))).equals(parts[3]),"snapshot digest");
        var db=new DatabaseManager(f.toFile(),DatabaseManager.identityMigrations(),getLogger());
        db.initialize();
        try{
            var j=new ValtheraJournal(db,rules,(owner,gold,time)->{throw new AssertionError("unexpected write");});
            var d=j.directory(id,1,route.forest(),route).join();
            check(d.exits()==floor,entry+" exits "+d);
            String mask="1"; // Entrance to Valthera checked separately through savedAccess.
            for(int n=2;n<=8;n++){
                var result=switch(n){
                    case 2->j.hasFloorTwoAccess(id,1);
                    case 3->j.hasFloorThreeAccess(id,1,route.forest());
                    case 4->j.hasFloorFourAccess(id,1,route.forest(),route.mines());
                    case 8->j.finale(id,1,route);
                    default->j.admitted(id,1,route,n);
                };
                mask+=result.join()?"1":"0";
            }
            return new Snapshot(parts[0],floor,id,d,mask);
        }finally{
            var stop=db.shutdown();
            check(stop.connectionClosedCleanly() && stop.workerTerminatedCleanly(),"shutdown "+f);
        }
    }
    private void inspect(AshenRPG core,List<Snapshot> snapshots){
        try{
            var plain=PlainTextComponentSerializer.plainText();
            for(var s:snapshots){
                var inv=TowerDirectory.create(s.directory(),r->(Boolean)call(skills,"routeAvailable",new Class[]{Route.class},r));
                String visible="";
                for(int n=1;n<=8;n++){
                    var lore=inv.getItem(n==8?31:9+n).getItemMeta().lore().stream().map(plain::serialize).toList();
                    var a=TowerDirectory.Gate.values()[n-1].route.origin;
                    check(lore.get(2).equals("X "+a.x()+"   Y "+a.y()+"   Z "+a.z()),"inactive gate "+n);
                    visible+=lore.get(1).equals("Đủ điều kiện tiến độ")?"1":"0";
                }
                check(visible.equals(s.permissions()) && visible.equals("1".repeat(s.floor()+1)+"0".repeat(7-s.floor())),s+" "+visible);
                getLogger().info("progress-row "+s.role()+" "+s.floor()+" "+s.id()+" "+s.directory().level()+" "+visible+" "+s.permissions());
            }
            var mid=snapshots.stream().filter(s->s.role().equals("RANGER") && s.floor()==4).findFirst().orElseThrow();
            var manager=core.getCharacterManager();
            var session=manager.sessions().beginSession(mid.id());
            manager.loadPlayer(mid.id(),"QA",session.sessionEpoch()).whenComplete((opt,error)->Bukkit.getScheduler().runTask(this,()->{
                try{
                    if(error!=null)throw new IllegalStateException(error);
                    var row=opt.orElseThrow();
                    check(row.generation()==1 && row.getLevel()==mid.directory().level(),"loaded character");
                    var checks=new ArrayList<CompletableFuture<?>>();
                    for(var gate:TowerDirectory.Gate.values()){
                        boolean expected=mid.permissions().charAt(gate.ordinal())=='1';
                        checks.add(access(session,row,gate.route).thenAccept(ok->check(ok==expected,"access "+gate)));
                        checks.add(access(new SessionKey(mid.id(),session.sessionEpoch()+1),row,gate.route)
                                .thenAccept(ok->check(!ok,"stale "+gate)));
                    }
                    CompletableFuture.allOf(checks.toArray(CompletableFuture[]::new)).whenComplete((v,e)->{
                        if(e!=null){fail(e);return;}
                        getLogger().info("progress-session "+mid.id()+" "+session.sessionEpoch()+" "+mid.permissions()+" 00000000");
                        getLogger().info("survey-ended summit 28 progress");
                    });
                }catch(Throwable e){fail(e);}
            }));
        }catch(Throwable e){fail(e);}
    }
    @SuppressWarnings("unchecked")
    private CompletableFuture<Boolean> access(SessionKey key,CharacterData row,Route route){
        return (CompletableFuture<Boolean>)call(skills,"savedAccess",new Class[]{SessionKey.class,CharacterData.class,Route.class},key,row,route);
    }
}
