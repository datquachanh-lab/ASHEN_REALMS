package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Two service settlements on a fresh synthetic SQLite fixture. No inventory, AI or client input. */
public final class ParticipationProbe extends JavaPlugin {
    @Override public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.participation") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                boolean warm=Boolean.getBoolean("qa.warm");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var adapter=field(field(core.getCombat(),"skills"),"valthera");
                var loot=(ValtheraLoot)field(adapter,"loot");
                var ids=Files.readAllLines(Path.of("owners.txt")).stream().map(UUID::fromString).toList();
                check(ids.size()==5 && new HashSet<>(ids).size()==5,"owners");
                check(Boolean.TRUE.equals(field(adapter,"activeShare")),"flag");
                var party=field(field(field(core.getCombat(),"skills"),"party"),"manager");
                var loader=party.getClass().getClassLoader();
                String prefix="com.ashenrealms.rpg.listeners.";
                var seat=Class.forName(prefix+"PartyManager$Seat",true,loader);
                var type=Class.forName(prefix+"HuntParticipation",true,loader);
                var actor=Class.forName(prefix+"HuntParticipation$Actor",true,loader);
                var sc=seat.getDeclaredConstructor(SessionKey.class,long.class);
                var hc=type.getDeclaredConstructor();
                sc.setAccessible(true);hc.setAccessible(true);
                var world=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera")).getUID();
                int epoch=warm?102:101;
                var seats=new ArrayList<Object>();
                for(UUID id:ids)seats.add(sc.newInstance(new SessionKey(id,epoch),1L));
                var leader=seats.getFirst();
                check(call(party,"create",new Class[]{seat},leader).toString().equals("OK"),"create");
                for(Object member:seats.subList(1,5)){
                    check(call(party,"invite",new Class[]{seat,seat,int.class},leader,member,1).toString().equals("OK"),"invite");
                    check(call(party,"answer",new Class[]{seat,seat,int.class,boolean.class},member,leader,2,true).toString().equals("OK"),"join");
                }
                var roster=call(party,"roster",new Class[]{seat},leader);
                var ac=actor.getDeclaredConstructor(roster.getClass(),Life.class,seat);
                ac.setAccessible(true);
                var team=new ArrayList<Object>();
                for(int i=0;i<5;i++)team.add(ac.newInstance(roster,new Life(new SessionKey(ids.get(i),epoch),1,world),seats.get(i)));
                var selected=new HashMap<Integer,List<HuntShare.Member>>();
                for(int size:new int[]{3,2}){
                    var tracker=hc.newInstance();
                    var hit=new Class[]{actor,double.class,int.class};
                    call(tracker,"strike",hit,team.get(1),2d,20);
                    call(tracker,"strike",hit,team.get(3),2d,10);
                    call(tracker,"aid",new Class[]{actor,actor,double.class,int.class},team.get(2),team.get(1),size==3?5d:0d,21);
                    var recipients=new ArrayList<HuntShare.Member>();
                    for(int i=1;i<5;i++){
                        boolean earned=(Boolean)call(tracker,"earned",new Class[]{actor,actor,Collection.class,int.class},
                                team.get(0),team.get(i),team,210);
                        check(earned==(i<size),"unexpected participation "+i);
                        if(earned)recipients.add(new HuntShare.Member(ids.get(i),1,1));
                    }
                    selected.put(size,List.copyOf(recipients));
                }
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        var peers=ids.subList(1,5).stream().map(id->new HuntShare.Member(id,1,1)).toList();
                        for(int size:new int[]{3,2}){
                            UUID encounter=UUID.nameUUIDFromBytes(("qa/m4/participation/"+size).getBytes(java.nio.charset.StandardCharsets.UTF_8));
                            var kill=new ValtheraLoot.Kill(encounter,ids.getFirst(),1,"valthera_ashen_wolf",1,1);
                            var result=loot.settleHunt(kill,null,selected.get(size)).join();
                            check(result.creditedNow()!=warm && result.xp()==(size==3?9:13),"payout");
                            check(!loot.settleHunt(kill,null,peers.reversed()).join().creditedNow(),"duplicate");
                            check(!loot.settle(kill).join().creditedNow(),"solo replay");
                            getLogger().info("participation-size="+size+" encounter="+encounter+" tx="+result.receipt()+" granted="+result.creditedNow());
                        }
                        getLogger().info("participation-verified warm="+warm+" encounters=2 owners=5");
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("participation-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("participation-finished");}
        },60);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"participation-failed",t);}
}
