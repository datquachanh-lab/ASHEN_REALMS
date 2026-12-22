package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import java.nio.file.*;
import java.util.*;
import java.util.logging.Level;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;

public final class Season82Probe extends JavaPlugin {
    private static Object field(Object obj,String name)throws Exception{
        var f=obj.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(obj);
    }
    private static boolean flag(Object obj,String name)throws Exception{
        var method=obj.getClass().getDeclaredMethod(name);
        method.setAccessible(true);
        return (boolean)method.invoke(obj);
    }
    private static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
    private void fail(Throwable error){getLogger().log(Level.SEVERE,"season82 failed",error);}
    private void flags(Object skills,Object adapter,Object givers,CouncilSeason season,Ending winner)throws Exception{
        for(var e:Ending.values())check(season.enabled(e) && season.active(e)==(e==winner),e.name());
        check(flag(adapter,"sealed")== (winner==Ending.ETERNAL_SEAL),"defense");
        check(((AshenSurge)field(givers,"surge")).active()==(winner==Ending.SHATTERED_REBIRTH),"surge");
        check(flag(adapter,"ascended")== (winner==Ending.DIVINE_ASCENSION),"power");
        check(flag(skills,"endlessActive")== (winner==Ending.MORTAL_FREEDOM),"endless");
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                var dir=Path.of("").toRealPath();
                var winner=Ending.valueOf(dir.getParent().getFileName().toString());
                check(dir.endsWith(Path.of(".runtime_sandbox","m4_seasons82",winner.name(),"server"))
                        && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755
                        && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var skills=field(core.getCombat(),"skills");
                var adapter=field(skills,"valthera");
                var givers=field(adapter,"givers");
                var journal=(ValtheraJournal)field(givers,"journal");
                var route=(FrontierRoute)field(givers,"route");
                var cycle=(Cycle)field(givers,"cycle");
                var season=(CouncilSeason)field(givers,"season");
                check(new Cycle("sandbox-82",2).equals(cycle),"cycle");
                var owners=Files.readAllLines(dir.resolve("owners.txt")).stream().map(UUID::fromString).toList();
                check(owners.size()==4 && new HashSet<>(owners).size()==4,"profiles");
                var restart=Files.exists(dir.getParent().resolve("fresh.json"));
                flags(skills,adapter,givers,season,restart?winner:null);
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var other=Ending.values()[(winner.ordinal()+1)%4];
                        var expected=Map.of(winner,2,other,1);
                        if(!restart)for(int i=0;i<4;i++){
                            var id=owners.get(i);
                            var choice=i%2==0?winner:other;
                            var altar=Altar.at(TowerPortal.FINALE,choice.altarX(),100,-12);
                            var view=journal.council(id,1,route,cycle,altar,false).join();
                            check(!view.recorded() && !view.accountVoted() && view.canVote()==(i<3),"preview");
                            var result=journal.council(id,1,route,cycle,altar,true).join();
                            check(result.recorded()==(i<3) && result.vote()==(i<3?choice:null),"ballot");
                            check(result.winner()==(i<2?null:winner),"winner");
                            if(i==1)check(result.counts().equals(Map.of(winner,1,other,1)),"tie");
                            if(i>=2)check(result.counts().equals(expected),"final");
                            var replay=journal.council(id,1,route,cycle,altar,true).join();
                            check(!replay.recorded() && replay.counts().equals(result.counts()),"replay");
                            if(i<3)check(season.refresh().join()==result.winner(),"refresh");
                            getLogger().info("season82 vote="+i+" recorded="+result.recorded()+" winner="+result.winner());
                        }
                        for(int i=0;i<4;i++){
                            var view=journal.councilGuide(owners.get(i),1,route,cycle).join();
                            check(view.winner()==winner && view.counts().equals(expected) && !view.canVote(),"guide");
                            check(view.vote()==(i==3?null:i==1?other:winner),"personal ballot");
                            check(season.title(view).isPresent()==(winner==Ending.DIVINE_ASCENSION && (i==0 || i==2)),"title");
                            if(winner==Ending.MORTAL_FREEDOM){
                                var stage=journal.endless(owners.get(i),1,route,season).join();
                                check(stage.number()==1 && stage.floor()==1,"first stage");
                            }
                        }
                        Bukkit.getScheduler().runTask(this,()->{
                            try{
                                flags(skills,adapter,givers,season,winner);
                                getLogger().info("season82 verified "+winner+" restart="+restart);
                            }catch(Throwable error){fail(error);}
                        });
                    }catch(Throwable error){fail(error);}
                });
            }catch(Throwable error){fail(error);}
        },80);
    }
}
