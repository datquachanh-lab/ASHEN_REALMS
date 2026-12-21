package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.MobModels;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.combat.SessionKey;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class SupportProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.support") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var nativeIds=new TreeSet<String>();
                var worlds=new TreeSet<String>();
                try(var files=Files.walk(Path.of("plugins/BetterModel/models"))){
                    for(var path:files.filter(f->f.toString().endsWith(".bbmodel")).toList()){
                        var model=path.getFileName().toString().replace(".bbmodel","");
                        var nativeWorld=MobModels.nativeWorld(model);
                        if(nativeWorld.isEmpty())continue;
                        check(nativeIds.add(model)&&MobModels.matches(nativeWorld.get(),model,path),"duplicate or mismatched "+model);
                        worlds.add(nativeWorld.get());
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
                getLogger().info("support-models allowed="+allowed+" denied="+denied);
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(ids.size()==5 && new HashSet<>(ids).size()==5,"owners");

                Object manager=field(field(field(core.getCombat(),"skills"),"party"),"manager");
                var seat=Class.forName(manager.getClass().getName()+"$Seat",true,manager.getClass().getClassLoader());
                var ctor=seat.getDeclaredConstructor(SessionKey.class,long.class);
                ctor.setAccessible(true);
                var one=new SessionKey(ids.getFirst(),21);
                var two=new SessionKey(ids.get(1),22);
                var a=ctor.newInstance(one,1L);
                var b=ctor.newInstance(two,1L);
                var single=new Class<?>[]{seat};
                var pair=new Class<?>[]{seat,Life.class,seat,Life.class};
                check(call(manager,"create",single,a).toString().equals("OK"),"create");
                Set<Object> keys=new HashSet<>();
                for(int round=0;round<2;round++){
                    check(call(manager,"invite",new Class<?>[]{seat,seat,int.class},a,b,100+round*10).toString().equals("OK"),"invite");
                    check(call(manager,"answer",new Class<?>[]{seat,seat,int.class,boolean.class},b,a,101+round*10,true).toString().equals("OK"),"join");
                    for(String x:TowerPortal.FLOORS)for(String y:TowerPortal.FLOORS){
                        var caster=new Life(one,1,Bukkit.getWorld(x).getUID());
                        var target=new Life(two,1,Bukkit.getWorld(y).getUID());
                        Object token=call(manager,"supportLink",pair,a,caster,b,target);
                        check(x.equals(y)?token!=null&&keys.add(token):token==null,"bad support "+x+"/"+y);
                    }
                    check(call(manager,"leave",single,b).toString().equals("OK"),"leave");
                    var w=Bukkit.getWorld(TowerPortal.FLOORS.getFirst()).getUID();
                    check(call(manager,"supportLink",pair,a,new Life(one,1,w),b,new Life(two,1,w))==null,"stale link");
                }
                check(keys.size()==14 && call(manager,"leave",single,a).toString().equals("OK"),"cleanup");
                getLogger().info("support-verified warm="+Boolean.getBoolean("qa.warm")+" synthetic=true keys=14 denied=84 retired=2");
            }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"support-failed",e);}
            finally{getLogger().info("support-finished");}
        },100L);
    }
}
