package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.TowerPortal;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import static qa.BossHealthProbe.*;
public final class DirectionProbe extends JavaPlugin {
    record Sample(int floor,ValtheraJournal.Visit visit){}
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.direction") && Bukkit.getIp().equals("127.0.0.1")&& Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var givers=field(adapter,"givers");
                var guides=(Map<?,?>)field(adapter,"guides");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(adapter,"route");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(new HashSet<>(ids).size()==5,"owners");
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var samples=new ArrayList<Sample>();
                        for(int i=0;i<5;i++)for(int f=1;f<=(i==4?7:1);f++){
                            var v=journal.inspect(ids.get(i),1,f,route.forest(),route).join();
                            check(v.award()==null&&v.completed()==List.of(0,1,1,4,5).get(i),"step");
                            if(i==1||i==2)check(v.counts().get("meadow")== (i==1?0:8)&&v.supplies().size()==2,"count");
                            if(i>=3)check(v.guardianDefeated()&&v.passageOpen()==(i==4),"proof");
                            samples.add(new Sample(f,v));
                        }
                        for(int n=1;n<=2;n++){
                            try{
                                journal.inspect(ids.getFirst(),n==1?2:1,n,route.forest(),route).join();
                                throw new AssertionError("foreign generation or locked floor");
                            }catch(CompletionException expected){ }
                        }
                        Bukkit.getScheduler().runTask(this,()->{
                            try{
                                int j=0;
                                for(var sample:samples){
                                    var lines=(List<?>)call(adapter,"questLines",new Class[]{int.class,ValtheraJournal.Visit.class},sample.floor,sample.visit);
                                    check(lines.getFirst().toString().contains("Tầng "+sample.floor+" ·"),"floor");
                                    if(j==1)check(lines.toString().contains("Thiếu 4")&&lines.toString().contains("Thiếu 2"),"empty");
                                    if(j==2)check(!lines.toString().contains("Thiếu")&&lines.toString().contains("Đủ"),"full");
                                    if(j==3)check(lines.toString().contains("Nhận ấn"),"guardian");
                                    var menu=(HuntDirectory)guides.get(TowerPortal.FLOORS.get(sample.floor-1));
                                    var hints=menu.questRoute(sample.visit,95,175);
                                    if(j==1)check(hints.size()==2&&hints.getFirst().contains("Còn 8 ")&&hints.getLast().contains("Bãi "),"route");
                                    else if(j==2)check(hints.size()==1&&hints.getFirst().contains("NPC"),"turn-in");
                                    else check(hints.isEmpty(),"unrelated");
                                    getLogger().info("direction-journal "+j+" "+sample.floor+" "+hints);
                                    j++;
                                }
                                check(j==11,"cases");
                                for(int floor=1;floor<=7;floor++){
                                    String world=TowerPortal.FLOORS.get(floor-1);
                                    var menu=(HuntDirectory)guides.get(world);
                                    var q=floor==1?((Valthera)field(adapter,"rules")).quests():
                                        ((UpperHunts)call(adapter,"upper",new Class[]{World.class},Bukkit.getWorld(world))).quests();
                                    int required=q.objectives().get(1).required();
                                    for(int progress=0;progress<3;progress++){
                                        var fake=new ValtheraJournal.Visit(3,null,Map.of("elite",progress==0?required-1:required,
                                            "mini",progress==2?q.objectives().get(2).required():0),0,0,50,50,false);
                                        var hint=menu.questRoute(fake,0,0);
                                        check(hint.getFirst().contains(List.of("1 tinh anh","mini boss","NPC").get(progress)),"stage");
                                        getLogger().info("direction-synthetic "+floor+" "+progress+" "+hint);
                                    }
                                }
                                getLogger().info("direction-verified samples="+j+" denied=2 warm="+Boolean.getBoolean("qa.warm"));
                            }catch(Throwable t){fail(t);}
                            finally{getLogger().info("direction-finished");}
                        });
                    }catch(Throwable t){fail(t);getLogger().info("direction-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("direction-finished");}
        },60);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"direction-failed",t);}
}
