package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.*;
import static qa.BossHealthProbe.*;

/** Server service checks only. No Player, input event, damage or teleport. */
public final class FirstlessonProbe extends JavaPlugin {
    private final UUID id=UUID.nameUUIDFromBytes("qa-firstlesson-v1".getBytes(java.nio.charset.StandardCharsets.UTF_8));
    private final boolean warm=Boolean.getBoolean("qa.warm");
    private final Executor main=r->Bukkit.getScheduler().runTask(this,r);
    private Object training;
    private Class<?> step;
    private String hint(Life life,String dir){
        return (String)call(training,"fieldHint",new Class[]{Life.class,long.class,boolean.class,String.class},life,1L,false,dir);
    }
    @SuppressWarnings({"unchecked","rawtypes"})
    private void act(Life life,String key,String expected){
        var result=call(training,"advance",new Class[]{Life.class,long.class,step},life,1L,Enum.valueOf((Class)step,key));
        check(result.toString().equals(expected),key+" got "+result);
    }
    private void finish(Throwable t){
        if(t==null)getLogger().info("firstlesson-verified warm="+warm+" owner="+id+" generation=1 tutorial=true class=VANGUARD training=false dawnwatch=true");
        else getLogger().log(java.util.logging.Level.SEVERE,"firstlesson-failed",t);
        getLogger().info("firstlesson-finished");
    }
    @Override public void onEnable(){Bukkit.getScheduler().runTaskLater(this,()->{
        try{
            check(Boolean.getBoolean("qa.firstlesson") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getOnlinePlayers().isEmpty()
                && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_firstlesson","play","server")),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var m=core.getCharacterManager();
            var skills=field(core.getCombat(),"skills");
            training=Objects.requireNonNull(field(skills,"training"));
            step=Class.forName(training.getClass().getName()+"$Step",true,training.getClass().getClassLoader());
            String world="floor_01_valthera",name="QAFirstRoad";
            var guide=(HuntDirectory)((Map<?,?>)field(field(skills,"valthera"),"guides")).get(world);
            var area=Bukkit.getWorld(world).getUID();
            var session=m.sessions().beginSession(id);
            long epoch=session.sessionEpoch();
            m.loadPlayer(id,name,epoch).thenComposeAsync(row->{
                check(row.isPresent()==warm,"initial state");
                if(warm)return CompletableFuture.completedFuture(true);
                return m.selectRace(id,name,Race.HUMAN).thenComposeAsync(r->{
                    check(r.isSuccess(),"race "+r);
                    return m.selectGender(id,1,epoch,CharacterGender.MALE);
                },main).thenComposeAsync(ok->{
                    check(ok,"gender");
                    return m.selectClass(id,PlayerClass.VANGUARD);
                },main).thenComposeAsync(r->{
                    check(r==SelectionResult.TUTORIAL_NOT_COMPLETED,"early class "+r);
                    return m.mayEnterDawnwatch(id,1,epoch);
                },main).thenComposeAsync(allowed->{
                    check(!allowed,"early town");
                    return m.mayEnterTraining(id,1,epoch);
                },main).thenComposeAsync(allowed->{
                    check(allowed,"training access");
                    var old=new Life(session,1,area);
                    var next=new Life(session,2,area);
                    var dir=guide.practiceDirection(95.5,175.5);
                    check(dir.contains("X 98  Z 175")&&guide.practiceDirection(37.5,21.5).contains("X 20  Z -50")
                        &&guide.practiceDirection(20.5,-49.5).contains("Tìm quái thường"),"directions");
                    act(old,"INTRO","STARTED");
                    act(old,"DODGE","NEED_BLADE");
                    check(hint(old,dir).contains("1/2")&&hint(old,dir).contains(dir),"first dodge");
                    call(training,"retire",new Class[]{Life.class},old);
                    check(hint(next,dir).contains("0/2")&&hint(next,dir).contains(dir),"new life");
                    act(next,"BLADE","NEED_DODGE");
                    check(hint(next,dir).contains("1/2")&&!hint(next,dir).contains(dir),"blade");
                    act(next,"DODGE","SUBMIT");
                    check(hint(next,dir).contains("2/2"),"pair");
                    call(training,"retire",new Class[]{Life.class},next);
                    getLogger().info("firstlesson-road early=denied life1=dodge retired=true life2=0/2,blade,dodge route=98/175,20/-50");
                    return m.completeValtheraTraining(id,1,epoch);
                },main).thenComposeAsync(done->{
                    check(done,"completion");
                    return m.selectClass(id,PlayerClass.VANGUARD);
                },main).thenApply(r->r.isSuccess());
            },main).thenComposeAsync(ok->{
                var c=m.getCached(id).orElseThrow();
                check(ok&&c.generation()==1&&c.gender()==CharacterGender.MALE&&c.isTutorialCompleted()&&c.getPlayerClass()==PlayerClass.VANGUARD,"stored profile");
                return m.mayEnterTraining(id,1,epoch);
            },main).thenComposeAsync(open->{
                check(!open,"retraining");
                return m.mayEnterDawnwatch(id,1,epoch);
            },main).thenComposeAsync(open->{
                check(open,"town");
                return m.unloadPlayer(id,epoch);
            },main).whenCompleteAsync((v,t)->finish(t),main);
        }catch(Throwable t){finish(t);}
    },50);}
}
