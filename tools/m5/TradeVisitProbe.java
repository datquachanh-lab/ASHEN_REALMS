package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.character.TradeManager.*;
import com.ashenrealms.rpg.combat.SessionKey;
import java.util.*;
import java.nio.file.Path;
import java.util.concurrent.*;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

/** No physical players. Uses the live preview map in an empty staging server only. */
public final class TradeVisitProbe extends JavaPlugin {
    private AshenRPG core;
    private Object paper,book;
    private final List<Member> members=new ArrayList<>();
    private final List<Agreement> voided=new ArrayList<>();
    private void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error trade",t);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                        && Bukkit.getOnlinePlayers().isEmpty() && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
                core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                paper=field(field(core.getCombat(),"skills"),"trade");
                book=field(paper,"offers");
                check(((Map<?,?>)field(book,"open")).isEmpty(),"already in use");
                try(var in=new java.io.BufferedReader(getTextResource("owners.txt"))){
                    var ids=in.lines().map(UUID::fromString).toList();
                    check(ids.size()==5 && new HashSet<>(ids).size()==5,"fixture");
                    Bukkit.getScheduler().runTaskAsynchronously(this,()->load(ids));
                }
            }catch(Throwable t){fail(t);}
        },140);
    }
    private void load(List<UUID> ids){
        try{
            var people=core.getCharacterManager();
            for(int i=1;i<=2;i++){
                var session=people.sessions().beginSession(ids.get(i));
                var row=people.loadPlayer(ids.get(i),"QA"+i,session.sessionEpoch()).join().orElseThrow();
                check(row.generation()==1,"generation");
                members.add(new Member(session,1));
            }
            Bukkit.getScheduler().runTask(this,this::start);
        }catch(Throwable t){fail(t);}
    }
    private Agreement preview(int tick){
        var a=new Agreement(new Offer(UUID.randomUUID(),members.getFirst(),members.getLast(),
                new Leg("stone_t3",1),new Leg("gold",30),tick));
        call(book,"add",new Class[]{Agreement.class},a);
        check(!a.confirm(members.getFirst(),a.offer().id(),tick),"second consent required");
        return a;
    }
    private void retire(Member m){call(paper,"retire",new Class[]{SessionKey.class},m.session());}
    private void start(){
        try{
            for(var m:members){
                int now=Bukkit.getCurrentTick();
                var a=preview(now);
                retire(m);
                check(!a.confirm(members.getLast(),a.offer().id(),now),"stale confirmation");
                voided.add(a);
            }
            int tick=Bukkit.getCurrentTick();
            var expiring=preview(tick);
            Bukkit.getScheduler().runTaskLater(this,()->finish(expiring,tick),625);
        }catch(Throwable t){fail(t);}
    }
    private void finish(Agreement expired,int tick){
        try{
            check(Bukkit.getOnlinePlayers().isEmpty(),"unexpected player");
            int now=Bukkit.getCurrentTick();
            check(call(book,"get",new Class[]{Member.class},members.getFirst())==null,"expiry task");
            check(!expired.confirm(members.getLast(),expired.offer().id(),tick+10),"not closed");
            voided.add(expired);
            getLogger().info("trade-expired elapsed="+(now-tick));
            var live=preview(now);
            check(live.confirm(members.getLast(),live.offer().id(),now),"final confirmation");
            check((boolean)call(book,"detach",new Class[]{Agreement.class},live),"submit");
            retire(members.getFirst());
            check(((Map<?,?>)field(book,"open")).isEmpty(),"leftover");
            Bukkit.getScheduler().runTaskAsynchronously(this,()->settle(live,now));
        }catch(Throwable t){fail(t);}
    }
    private void settle(Agreement live,int now){
        try{
            var people=core.getCharacterManager();
            var trade=new TradeManager(core.getDatabaseManager(),people);
            for(var a:voided){
                check(trade.settle(a,a.offer().opened()+10).join()==Result.DENIED,"stale trade");
                check(trade.history(members.getFirst(),a.offer().id()).join().isEmpty(),"unexpected receipt");
            }
            check(trade.settle(live,now).join()==Result.APPLIED,"active trade");
            for(var m:members)check(trade.history(m,live.offer().id()).join().size()==1,"proof");
            for(var m:members)people.unloadPlayer(m.id(),m.session().sessionEpoch()).join();
            getLogger().info("survey-ended summit 4 trade visits denied=3 applied=1 id="+live.offer().id());
        }catch(Throwable t){fail(t);}
    }
}
