package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.valthera.EndlessTower.Stage;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import static qa.BossHealthProbe.*;

/** Real journal + combat mailbox, separate synthetic visits and party objects. Never inserts players. */
public final class PartyLateProbe extends JavaPlugin {
    private enum Case { NORMAL, REFORM, TRANSFER, RECONNECT, SIGNUP, DUPLICATE, WORLD_RETURN }
    private int done;
    private Object adapter;
    private CombatMailbox mailbox;
    private ClassLoader loader;
    private UUID world,away;
    private Class<?> type(String name)throws Exception{
        return Class.forName("com.ashenrealms.rpg.listeners."+name,true,loader);
    }
    private Object create(String name,Class<?>[] types,Object... args)throws Exception{
        var ctor=type(name).getDeclaredConstructor(types);
        ctor.setAccessible(true);
        return ctor.newInstance(args);
    }
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error mailbox",t);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                    && Bukkit.getOnlinePlayers().isEmpty() && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                loader=core.getClass().getClassLoader();
                mailbox=(CombatMailbox)field(core.getCombat(),"mailbox");
                var skills=field(core.getCombat(),"skills");
                check((boolean)call(skills,"endlessActive",new Class[]{}),"season");
                adapter=field(skills,"valthera");
                world=Bukkit.getWorld("world_nexus").getUID();
                away=Bukkit.getWorld("floor_01_valthera").getUID();
                try(var in=new java.io.BufferedReader(getTextResource("council-owners.txt"))){
                    var ids=in.lines().map(UUID::fromString).toList();
                    for(var c:Case.values())scenario(c,ids.get(c.ordinal()),ids.get((c.ordinal()+1)%7));
                }
            }catch(Throwable t){fail(t);}
        },140);
    }
    private void ok(Object result){check("OK".equals(result.toString()),result.toString());}
    private void join(Object manager,Object a,Object b,int tick){
        var seat=a.getClass();
        ok(call(manager,"invite",new Class[]{seat,seat,int.class},a,b,tick));
        ok(call(manager,"answer",new Class[]{seat,seat,int.class,boolean.class},b,a,tick,true));
    }
    @SuppressWarnings("unchecked")
    private void scenario(Case c,UUID owner,UUID mate)throws Exception{
        var visits=create("SkillLives",new Class[]{});
        var party=create("PaperParty",new Class[]{type("PaperCombat"),type("PaperSkills")},null,null);
        var manager=field(party,"manager");
        var reports=field(party,"readiness");
        var key=new SessionKey(owner,1);
        var a=create("PartyManager$Seat",new Class[]{SessionKey.class,long.class},key,1L);
        var b=create("PartyManager$Seat",new Class[]{SessionKey.class,long.class},new SessionKey(mate,1),1L);
        var one=new Class[]{a.getClass()};
        var start=new Class[]{SessionKey.class,UUID.class};
        Life life=(Life)call(visits,"begin",start,key,world);
        int tick=Bukkit.getCurrentTick();
        ok(call(manager,"create",one,a));
        join(manager,a,b,tick);
        var group=call(manager,"roster",one,a);
        var request=Objects.requireNonNull(call(reports,"begin",new Class[]{a.getClass(),Life.class,group.getClass(),int.class,boolean.class},a,life,group,tick,true));
        var read=(CompletableFuture<Stage>)call(adapter,"endlessStage",new Class[]{UUID.class,long.class},owner,1L);
        int[] invoked={0},accepted={0};
        Runnable action=()->{
            try{
                check(Bukkit.isPrimaryThread(),"thread");
                invoked[0]++;
                var team=call(manager,"roster",one,a);
                if((boolean)call(reports,"finishStage",new Class[]{request.getClass(),a.getClass(),Life.class,group.getClass(),int.class,Long.class},
                        request,a,life,team,Bukkit.getCurrentTick(),read.join().number()))accepted[0]++;
            }catch(Throwable t){fail(t);}
        };
        read.whenComplete((step,error)->{
            try{
                if(error!=null)throw new IllegalStateException(error);
                for(int i=0;i<(c==Case.DUPLICATE?2:1);i++)
                    call(visits,"post",new Class[]{CombatMailbox.class,Life.class,Runnable.class},mailbox,life,action);
                mailbox.post(()->{
                    try{
                        check(Bukkit.isPrimaryThread() && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
                        int age=Bukkit.getCurrentTick()-tick;
                        check(age>=0 && age<100,"cooldown expiry");
                        var team=call(manager,"roster",one,a);
                        var visible=call(reports,"stage",new Class[]{a.getClass(),Life.class,group.getClass(),int.class},a,life,team,Bukkit.getCurrentTick());
                        boolean publish=c==Case.NORMAL || c==Case.DUPLICATE;
                        int expected=switch(c){case TRANSFER,RECONNECT,WORLD_RETURN->0;case DUPLICATE->2;default->1;};
                        check(invoked[0]==expected && accepted[0]==(publish?1:0),"counts "+c);
                        check(step.number()==(c.ordinal()<2?1L:8L) && Objects.equals(visible,publish?step.number():null),"stage "+c);
                        getLogger().info("mailbox-ok "+c+" invoked="+invoked[0]+" accepted="+accepted[0]+" age="+age);
                        if(++done==7)getLogger().info("survey-ended summit 7 mailbox cases");
                    }catch(Throwable t){fail(t);}
                });
            }catch(Throwable t){fail(t);}
        });
        // Same main-thread tick, before the next drain. No control over SQLite completion time.
        switch(c){
            case REFORM->{ok(call(manager,"leave",one,b));join(manager,a,b,tick);check(group!=call(manager,"roster",one,a),"fresh roster");}
            case TRANSFER,WORLD_RETURN->{
                call(visits,"retire",new Class[]{Life.class,boolean.class},life,true);
                var other=call(visits,"begin",start,key,away);
                if(c==Case.WORLD_RETURN){
                    call(visits,"retire",new Class[]{Life.class,boolean.class},other,true);
                    call(visits,"begin",start,key,world);
                }
            }
            case RECONNECT->{
                call(party,"quit",new Class[]{SessionKey.class},key);
                call(visits,"retire",new Class[]{Life.class},life);
                call(visits,"begin",start,new SessionKey(owner,2),world);
                check(call(manager,"roster",one,a)==null,"old session");
            }
            case SIGNUP->call(party,"signed",new Class[]{SessionKey.class},key);
            default->{}
        }
    }
}
