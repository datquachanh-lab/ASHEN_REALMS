package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.character.GuildManager;
import com.ashenrealms.rpg.character.GuildManager.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.world.TowerPortal;
import java.util.*;
import java.util.function.*;
import java.nio.file.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

/** Service checks only. Synthetic sessions, no player connections. */
public final class SocialProbe extends JavaPlugin {
    private AshenRPG core;
    private Class<?> type(String name)throws Exception{
        return Class.forName("com.ashenrealms.rpg.listeners."+name,true,core.getClass().getClassLoader());
    }
    private Object invoke(String name,String method,Class<?>[] sig,Object...args)throws Exception{
        var m=type(name).getDeclaredMethod(method,sig);m.setAccessible(true);
        return m.invoke(null,args);
    }
    private String button(Component msg,String channel,String suffix){
        var codec=GsonComponentSerializer.gson();
        var wire=codec.serialize(msg);
        var received=codec.deserialize(wire);
        var buttons=received.children().stream().map(Component::clickEvent).filter(Objects::nonNull).toList();
        check(buttons.equals(List.of(ClickEvent.runCommand("/ashen "+channel+" accept "+suffix),
                ClickEvent.runCommand("/ashen "+channel+" decline "+suffix))),"wire "+wire);
        return buttons.getFirst().value().split(" ")[channel.equals("party")?4:3];
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.fit") && Bukkit.getPort()==25755 && Bukkit.getIp().equals("127.0.0.1")
                    && Bukkit.getOnlinePlayers().isEmpty() && Files.isRegularFile(Path.of("social27/owners.txt")),"isolation");
                core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{verify();}catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",e);}
                });
            }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",e);}
        },120L);
    }
    void verify()throws Exception{
        var people=core.getCharacterManager();
        var members=new ArrayList<Member>();
        for(var line:Files.readAllLines(Path.of("social27/owners.txt"))){
            var id=UUID.fromString(line);
            var session=people.sessions().beginSession(id);
            var row=people.loadPlayer(id,"QA"+members.size(),session.sessionEpoch()).join().orElseThrow();
            check(row.generation()==1,"generation");
            members.add(new Member(session,1));
        }
        var guilds=new GuildManager(core.getDatabaseManager(),people);
        var leader=members.getFirst();var guest=members.get(3);
        check(guilds.list(leader).join().size()==3,"baseline");
        var old=guilds.invite(leader,guest,1);
        var next=guilds.invite(leader,guest,601);
        var chosen=Bukkit.getScheduler().callSyncMethod(this,()->{
            var inbox=new HashMap<Member,Invitation>();
            inbox.put(guest,next);
            var signature=new Class[]{Map.class,Member.class,String.class,int.class};
            for(var offer:List.of(old,next)){
                var msg=(Component)invoke("InviteMessage","guild",new Class[]{String.class,String.class,UUID.class},"QA0","Dawn",offer.token());
                var token=button(msg,"guild",offer.token().toString());
                var result=invoke("PaperGuild","takeOffer",signature,inbox,guest,token,602);
                check(result==(offer==old?null:next),"wrong guild action");
            }
            check(inbox.isEmpty(),"replay");
            return next;
        }).get();
        check(guilds.accept(guest,chosen,602).join() && guilds.list(leader).join().size()==4,"accepted");
        check(!guilds.accept(guest,chosen,602).join(),"replay");
        check(guilds.leave(guest).join() && guilds.list(leader).join().size()==3,"left");
        getLogger().info("guild roster 3 4 3 stale-blocked replay-blocked");
        Bukkit.getScheduler().callSyncMethod(this,()->{team(members);return true;}).get();
        for(var m:members)people.unloadPlayer(m.id(),m.session().sessionEpoch()).join();
        getLogger().info("survey-ended social");
    }
    void team(List<Member> members)throws Exception{
        check(Bukkit.getOnlinePlayers().isEmpty(),"client");
        var party=field(field(field(core.getCombat(),"skills"),"party"),"manager");
        var seat=type("PartyManager$Seat");
        var ctor=seat.getDeclaredConstructor(SessionKey.class,long.class);ctor.setAccessible(true);
        var seats=new ArrayList<Object>();
        for(var member:members)seats.add(ctor.newInstance(member.session(),member.generation()));
        var a=seats.getFirst();
        check(call(party,"create",new Class[]{seat},a).toString().equals("OK"),"create");
        for(var guest:seats.subList(1,5)){
            String last=null;
            for(int n=0;n<2;n++){
                check(call(party,"invite",new Class[]{seat,seat,int.class},a,guest,10).toString().equals("OK"),"invite");
                var id=(UUID)call(party,"tokenFor",new Class[]{seat},guest);
                var msg=(Component)invoke("InviteMessage","party",new Class[]{String.class,UUID.class},"QA0",id);
                String token=button(msg,"party","QA0 "+id);
                var sig=new Class[]{seat,seat,int.class,boolean.class,String.class};
                if(last!=null)check(call(party,"answer",sig,guest,a,10,true,last).toString().equals("EXPIRED"),"stale");
                check(call(party,"answer",sig,guest,a,10,n==1,token).toString().equals("OK"),"reply");
                last=token;
            }
        }
        var roster=call(party,"roster",new Class[]{seat},a);
        var types=new Class[]{party.getClass(),seat,roster.getClass(),Function.class,Predicate.class};
        Function<Object,Object> identity=Function.identity();
        for(int mask=0;mask<16;mask++){
            int bits=mask;
            Predicate<Object> visible=s->(bits & (1<<(seats.indexOf(s)-1)))!=0;
            var result=invoke("PartyMessages","audience",types,party,a,roster,identity,visible);
            check(seats.subList(1,5).stream().filter(visible).toList().equals(result),"visibility");
        }
        call(party,"leave",new Class[]{seat},seats.getLast());
        check(((List<?>)invoke("PartyMessages","audience",types,party,a,roster,identity,(Predicate<Object>)s->true)).isEmpty(),"old roster");
        for(var member:members)call(party,"quit",new Class[]{SessionKey.class},member.session());
        check(((Collection<?>)call(party,"teams",new Class[]{})).isEmpty(),"team leak");
        getLogger().info("party seats=5 visibility=16 stale=4 cleared");
        var worlds=new ArrayList<>(TowerPortal.FLOORS);
        worlds.add(TowerPortal.HUB);worlds.add(TowerPortal.FINALE);
        var rally=type("PartyMessages$Rally").getDeclaredConstructor(String.class,int.class,int.class,int.class);
        rally.setAccessible(true);
        for(String w:worlds){
            var world=Objects.requireNonNull(Bukkit.getWorld(w));
            var point=rally.newInstance(world.getName(),3,72,-4);
            for(String v:worlds){
                var viewer=Objects.requireNonNull(Bukkit.getWorld(v));
                var text=call(point,"describe",new Class[]{String.class,int.class,int.class,int.class},viewer.getName(),0,70,0);
                getLogger().info("rally "+w+" "+v+" "+text);
            }
        }
    }
}
