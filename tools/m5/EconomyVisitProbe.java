package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.GuildManager.*;
import com.ashenrealms.rpg.character.AuctionManager.Lot;
import com.ashenrealms.rpg.character.TradeManager.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Invoke the actual retirement path on synthetic visits in a player-free QA world. No SQL writes or commands. */
public final class EconomyVisitProbe extends JavaPlugin {
    private Object skills,visits,market,previews,book;
    private Class<?> transfer,preview;
    private UUID hub;
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.fit") && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                    && Bukkit.getOnlinePlayers().isEmpty() && Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_summit05","server")),"sandbox");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                skills=field(core.getCombat(),"skills");
                visits=field(skills,"sessions");
                market=field(skills,"auction");
                previews=field(field(skills,"guild"),"confirmations");
                book=field(field(skills,"trade"),"offers");
                transfer=Class.forName("com.ashenrealms.rpg.listeners.PaperGuild$Transfer",true,core.getClass().getClassLoader());
                preview=Class.forName("com.ashenrealms.rpg.listeners.PaperGuild$Preview",true,core.getClass().getClassLoader());
                hub=Bukkit.getWorld("world_nexus").getUID();
                check(((Map<?,?>)field(visits,"current")).isEmpty(),"active players");
                for(boolean transition:List.of(false,true))for(String intent:List.of("BUY","RETURN","POST"))
                    for(boolean recipient:List.of(false,true))exercise(transition,intent,recipient);
                for(var map:List.of(field(visits,"current"),field(market,"visible"),field(market,"tickets"),
                        field(book,"open"),field(previews,"previews")))check(((Map<?,?>)map).isEmpty(),"leftovers");
                getLogger().info("survey-ended summit 12 economy visits");
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error economy",t);}
        },140);
    }
    private Life begin(Member m){
        return (Life)call(visits,"begin",new Class[]{SessionKey.class,UUID.class},m.session(),hub);
    }
    private void retire(Life life,boolean transition){
        call(skills,"retire",new Class[]{Life.class,boolean.class},life,transition);
    }
    private boolean page(Member m,Life request,Life now,Lot lot){
        return (boolean)call(market,"publishPage",new Class[]{Member.class,Life.class,Life.class,List.class},m,request,now,List.of(lot));
    }
    private Object select(Member m,Lot lot,int tick){
        return call(market,"select",new Class[]{Member.class,String.class,int.class},m,lot.id().toString(),tick);
    }
    private void exercise(boolean transition,String intent,boolean recipient)throws Exception{
        int now=Bukkit.getCurrentTick();
        var a=new Member(new SessionKey(UUID.randomUUID(),1),1);
        var b=new Member(new SessionKey(UUID.randomUUID(),1),1);
        var m=recipient?b:a;
        var life=begin(m);
        var guild=new Guild(a.id(),1,UUID.randomUUID(),"Dawn");
        var id=UUID.randomUUID();
        var ctor=transfer.getDeclaredConstructor(UUID.class,Guild.class,Member.class,boolean.class,String.class,int.class,int.class);
        ctor.setAccessible(true);
        call(previews,"put",new Class[]{Member.class,preview},a,ctor.newInstance(id,guild,b,false,"stone_t3",1,now));
        var trade=new Agreement(new Offer(UUID.randomUUID(),a,b,new Leg("stone_t3",1),new Leg("gold",30),now));
        call(book,"add",new Class[]{Agreement.class},trade);
        check(!trade.confirm(a,trade.offer().id(),now),"first consent");
        var lot=new Lot(UUID.randomUUID(),intent.equals("BUY")?UUID.randomUUID():m.id(),1,"stone_t3",2,50,123);
        check(page(m,life,life,lot),"initial page");
        Object ticket=intent.equals("POST")?call(market,"posting",new Class[]{Member.class,Lot.class,int.class},m,lot,now):select(m,lot,now);
        check(intent.equals(field(ticket,"intent").toString()),"intent");
        String key=field(ticket,"key").toString();
        retire(life,transition);
        var next=begin(m);
        check(next!=life && next.world().equals(life.world()),"return");
        check(!page(m,life,next,lot) && select(m,lot,now)==null,"old page");
        check(call(market,"confirm",new Class[]{Member.class,String.class,int.class},m,key,now)==null,"ticket survived");
        check(!trade.confirm(b,trade.offer().id(),now),"trade survived");
        check(call(previews,"take",new Class[]{Member.class,Guild.class,Class.class,String.class,int.class},
                a,guild,transfer,id.toString(),now)==null,"transfer survived");
        check(page(m,next,next,lot) && select(m,lot,now)!=null,"fresh page");
        retire(next,false);
        getLogger().info("visit-ok "+transition+" "+intent+" "+recipient);
    }
}
