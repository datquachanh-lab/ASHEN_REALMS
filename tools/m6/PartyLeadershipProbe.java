package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.Member;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.util.*;
import java.util.function.Predicate;

/** Only for a dedicated empty server. Synthetic queue entries never cross a tick boundary. */
public final class PartyLeadershipProbe extends JavaPlugin {
    static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
    static Object field(Object o,String name)throws Exception{
        var f=o.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(o);
    }
    static Object call(Object o,String name,Object...args){
        try{
            for(var method:o.getClass().getDeclaredMethods())
                if(method.getName().equals(name) && method.getParameterCount()==args.length){
                    method.setAccessible(true);
                    return method.invoke(o,args);
                }
            throw new NoSuchMethodException(name);
        }catch(ReflectiveOperationException e){throw new IllegalStateException(name,e);}
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{probe();}catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"party81 failed",e);}
        },35);
    }
    @SuppressWarnings("unchecked")
    private void probe() throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_party81","server"))
                && Bukkit.isPrimaryThread() && Bukkit.getIp().equals("127.0.0.1")
                && Bukkit.getPort()==25755 && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var command=Objects.requireNonNull(core.getCommand("ashen"));
        var console=Bukkit.getConsoleSender();
        for(String name:List.of("promote","kick")){
            var options=command.tabComplete(console,"ashen",new String[]{"party",name.substring(0,2)});
            check(options.equals(List.of(name)),"completion "+options);
            var messages=new ArrayList<String>();
            var sender=(Player)Proxy.newProxyInstance(Player.class.getClassLoader(),new Class[]{Player.class},
                (proxy,m,args)->switch(m.getName()){
                    case "hasPermission" -> true;
                    case "isOnline","isDead" -> false;
                    case "getName" -> "PartyTest";
                    case "sendMessage" -> {messages.add(String.valueOf(args[0]));yield null;}
                    default -> throw new UnsupportedOperationException(m.getName());
                });
            check(command.getExecutor().onCommand(sender,command,"ashen",new String[]{"party",name,"Other"})
                    && messages.size()==1 && messages.getFirst().contains("Chọn lớp"),"unadmitted "+messages);
        }
        var skills=field(core.getCombat(),"skills");
        var adapter=field(skills,"valthera");
        var arenas=new ArrayList<Object>();
        for(var name:List.of("arena","grove","forge"))arenas.add(field(adapter,name));
        for(int i=3;i<7;i++)arenas.add(((Map<?,?>)field(adapter,"frontierArenas")).get(TowerPortal.FLOORS.get(i)));
        check(new HashSet<>(arenas).size()==7,"distinct arenas");
        var type=field(field(skills,"party"),"manager").getClass();
        var ctor=type.getDeclaredConstructor();ctor.setAccessible(true);
        var team=ctor.newInstance();
        var seat=Class.forName(type.getName()+"$Seat",true,type.getClassLoader())
                .getDeclaredConstructor(SessionKey.class,long.class);
        seat.setAccessible(true);
        var actions=Class.forName(type.getName()+"$Leadership",true,type.getClassLoader()).getEnumConstants();
        check(actions.length==2,"actions");
        var seats=new ArrayList<Object>();
        for(int i=0;i<5;i++){
            var s=seat.newInstance(new SessionKey(UUID.randomUUID(),1),1L);
            if(i==0)check(call(team,"create",s).toString().equals("OK"),"create");
            else{
                check(call(team,"invite",seats.getFirst(),s,1).toString().equals("OK"),"invite");
                check(call(team,"answer",s,seats.getFirst(),2,true).toString().equals("OK"),"join");
            }
            seats.add(s);
        }
        var leader=seats.getFirst();
        var target=seats.getLast();
        var roster=call(team,"roster",leader);
        Predicate<Object> free=s->!(boolean)call(adapter,"signedForGuardian",call(s,"id"));
        int denied=0;
        for(int i=0;i<7;i++){
            var a=arenas.get(i);
            var q=(Map<UUID,Member>)field(a,"queued");
            check(q.isEmpty() && field(a,"trial")==null && field(a,"verification")==null,"arena busy");
            var world=Bukkit.getWorld(TowerPortal.FLOORS.get(i));
            for(var s:seats){
                var key=(SessionKey)call(s,"session");
                var member=new Member(new Life(key,1,world.getUID()),1,50);
                check(free.test(s),"already signed");
                q.put(key.uuid(),member);
                try{
                    check(!free.test(s),"missed registration");
                    for(var action:actions){
                        check(call(team,"manage",roster,leader,target,action,free).toString().equals("BUSY"),"allowed "+i);
                        for(var v:seats)check(call(team,"roster",v)==roster,"roster changed");
                        denied++;
                    }
                }finally{q.remove(key.uuid(),member);}
                check(q.isEmpty() && free.test(s),"cleanup");
            }
            getLogger().info("party81 clear "+world.getName()+" blocked=10");
        }
        for(var name:List.of("PROMOTE","KICK")){
            var action=Arrays.stream(actions).filter(v->v.toString().equals(name)).findFirst().orElseThrow();
            var actor=name.equals("PROMOTE")?leader:target;
            check(call(team,"manage",call(team,"roster",actor),actor,name.equals("PROMOTE")?target:leader,action,free)
                    .toString().equals("OK"),"released "+name);
            check(call(call(team,"roster",target),"leader").equals(target),"leadership");
        }
        check(call(team,"roster",leader)==null && denied==70,"removed");
        getLogger().info("party81 complete denied=70 released=2 unadmitted=2 suggestions=2");
    }
}
