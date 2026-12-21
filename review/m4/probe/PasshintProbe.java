package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.TowerPortal.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

/** No online players. Use synthetic keys on the server's actual gate and monotonic time. */
public final class PasshintProbe extends JavaPlugin {
    private Object skills,gate;
    record Case(Route route,Life life,Object request,boolean loading){}
    final List<Case> cases=new ArrayList<>();
    long start;
    boolean owns(Object request){
        return (boolean)call(gate,"owns",new Class[]{request.getClass()},request);
    }
    Object begin(Life life,Arch origin,long now){
        return Objects.requireNonNull(call(gate,"begin",new Class[]{Life.class,long.class,long.class,Arch.class},life,1L,now,origin));
    }
    boolean load(Object ticket,long now){
        return (boolean)call(gate,"beginLoad",new Class[]{ticket.getClass(),long.class,boolean.class},ticket,now,true);
    }
    boolean finish(Object ticket,long now){
        return (boolean)call(gate,"finishLoad",new Class[]{ticket.getClass(),long.class},ticket,now);
    }
    void fail(Throwable t){
        getLogger().log(java.util.logging.Level.SEVERE,"passhint-failed",t);
        getLogger().info("passhint-finished");
    }
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.passhint")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                skills=field(core.getCombat(),"skills");
                gate=field(skills,"gate");
                check(!(boolean)call(gate,"waiting",new Class[0]),"occupied");
                start=System.nanoTime();
                for(var route:Route.values()){
                    var a=route.origin;
                    var world=Objects.requireNonNull(Bukkit.getWorld(a.world()));
                    check(TowerPortal.route(world.getName(),a.x(),a.y(),a.z())==route,"world mismatch");
                    for(boolean loading:List.of(false,true)){
                        var life=new Life(new SessionKey(UUID.randomUUID(),1),1,world.getUID());
                        Object prior=begin(life,a,start);
                        check(load(prior,start),"preload");
                        call(gate,"moved",new Class[]{Life.class,String.class,int.class,int.class,int.class},
                                life,a.world(),a.x()+2,a.y(),a.z());
                        Object next=begin(life,a,start);
                        check(prior.equals(next)&&!owns(prior)&&owns(next)&&!finish(prior,start),"superseded");
                        if(loading)check(load(next,start),"pending load");
                        cases.add(new Case(route,life,next,loading));
                    }
                }
                poll();
            }catch(Throwable t){fail(t);}
        },50);
    }
    int checks;
    void poll(){
        try{
            long now=System.nanoTime(),elapsed=now-start;
            boolean expired=elapsed>=5_000_000_000L;
            check(Bukkit.isPrimaryThread()&&Bukkit.getOnlinePlayers().isEmpty(),"server isolation");
            for(var c:cases){
                check(owns(c.request()),"unexpected removal");
                call(skills,"expireGate",new Class[]{Life.class,Player.class,long.class},c.life(),null,now);
                check(owns(c.request())!=expired,"timeout");
                if(!expired)continue;
                var next=begin(c.life(),c.route().origin,now);
                check(!load(c.request(),now)&&!finish(c.request(),now)&&load(next,now)&&finish(next,now)&&!finish(next,now),"late completion");
                getLogger().info("passhint-row "+c.route()+" "+c.loading()+" "+elapsed);
            }
            if(!expired){
                checks++;
                Bukkit.getScheduler().runTaskLater(this,this::poll,1);
                return;
            }
            check(checks>1&&cases.size()==32&&!(boolean)call(gate,"waiting",new Class[0]),"cleanup");
            getLogger().info("passhint-verified warm="+Boolean.getBoolean("qa.warm")+" samples="+checks);
            getLogger().info("passhint-finished");
        }catch(Throwable t){fail(t);}
    }
}
