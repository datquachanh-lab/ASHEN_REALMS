package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.GuardianTrial.*;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Visit;
import com.ashenrealms.rpg.world.valthera.ValtheraLoot.Kill;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import com.ashenrealms.rpg.gui.HuntDirectory;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.*;
import java.util.*;
import static qa.BossHealthProbe.*;

/** Exercise real journal and settlement services with synthetic encounter inputs. No players or actual damage. */
public final class ForgeproofProbe extends JavaPlugin {
    UUID owner;
    Object adapter;
    Valthera rules;
    ValtheraJournal journal;
    ValtheraLoot loot;
    FrontierRoute route;
    final List<HuntDirectory> menus=new ArrayList<>();
    final List<UUID> worlds=new ArrayList<>();
    boolean warm;
    int steps,replays;
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.forgeproof")&&Bukkit.getOnlinePlayers().isEmpty()&&Bukkit.getIp().equals("127.0.0.1"),"sandbox");
                owner=UUID.fromString(Files.readString(Path.of("owners.txt")).strip());
                warm=Boolean.getBoolean("qa.warm");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                adapter=field(field(core.getCombat(),"skills"),"valthera");
                rules=(Valthera)field(adapter,"rules");
                route=(FrontierRoute)field(adapter,"route");
                journal=(ValtheraJournal)field(field(adapter,"givers"),"journal");
                loot=(ValtheraLoot)field(adapter,"loot");
                for(String name:TowerPortal.FLOORS){
                    worlds.add(Objects.requireNonNull(Bukkit.getWorld(name)).getUID());
                    menus.add((HuntDirectory)((Map<?,?>)field(adapter,"guides")).get(name));
                }
                Bukkit.getScheduler().runTaskAsynchronously(this,()->{
                    try{
                        for(int i=1;i<=7;i++)runFloor(i);
                        check(steps==(warm?3:32),"step total");
                        getLogger().info("forgeproof-verified warm="+warm+" steps="+steps+" replays="+replays);
                    }catch(Throwable t){fail(t);}
                    finally{getLogger().info("forgeproof-finished");}
                });
            }catch(Throwable t){fail(t);getLogger().info("forgeproof-finished");}
        },55);
    }
    void fail(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"forgeproof-failed",t);}
    Visit read(int f){
        Visit v=journal.inspect(owner,1,f,route.forest(),route).join();
        check(v.level()==50&&v.award()==null,"readonly");
        return v;
    }
    Visit turn(int f,ValtheraQuests q,int step){
        String npc=q.giver(step);
        Visit v=(switch(f){
            case 1->journal.visit(owner,1,npc);
            case 2->journal.visitForest(owner,1,npc,route.forest());
            case 3->journal.visitMines(owner,1,npc,route.forest(),route.mines());
            default->journal.visitFrontier(owner,1,npc,route,f);
        }).join();
        check(v.completed()==step&&v.award()!=null&&read(f).completed()==step,"turn "+f+"/"+step);
        steps++;
        getLogger().info("forgeproof-step "+f+" "+step+" "+v.award().quest());
        return v;
    }
    void hint(int f,String want){
        var lines=menus.get(f-1).questRoute(read(f),0,0);
        check(lines.toString().contains(want),"hint "+f+" "+lines);
        getLogger().info("forgeproof-hint "+f+" "+lines);
    }
    void verifyForge(int f,ValtheraQuests q){
        var v=read(f);
        var second=read(f);
        check(v.completed()==2 && second.completed()==2 && v.gold()==second.gold(),"no automatic turn-in");
        check(v.forgeCheck()==ValtheraJournal.ForgeCheck.READY && v.forgeCheck()==second.forgeCheck(),"receipt chain "+f);
        String text;
        try{
            text=Bukkit.getScheduler().callSyncMethod(this,()->((List<?>)call(adapter,"questLines",
                    new Class[]{int.class,Visit.class},f,v)).get(1).toString()).get(10,java.util.concurrent.TimeUnit.SECONDS);
        }catch(Exception e){throw new IllegalStateException(e);}
        check(text.contains("Không cần nâng thêm") && text.contains("T"+Math.min(f+1,7))&&!text.contains("T8"),"hint "+text);
        getLogger().info("forgeproof-ready "+f+" "+q.forgeTier()+" "+v.gold()+" "+text);
    }
    void runFloor(int f){
        var upper=switch(f){case 1->(UpperHunts)null;case 2->route.forest();case 3->route.mines();default->route.floor(f);};
        var atlas=f==1?rules.atlas():upper.atlas();
        var q=f==1?rules.quests():upper.quests();
        check(atlas.terrainV4(),"layout");
        if(warm&&f<7){
            var v=read(f);
            check(v.completed()==5&&v.guardianDefeated()&&v.passageOpen(),"lost seal "+f);
            return;
        }
        if(!warm){
            check(read(f).completed()==0,"initial");
            turn(f,q,1);
            hint(f,"Bãi ");
        }
        if(warm){
            verifyForge(f,q);
            turn(f,q,3);
        }
        for(var obj:q.objectives()){
            boolean mini=obj.name().equals("mini");
            if(warm&&obj.step()==2)continue;
            if(!warm&&mini)hint(f,"Tâm sân");
            String id=obj.species().getFirst();
            var m=f==1?rules.registry().get(id):upper.book().require(upper.worldName(),id).mob();
            int level=m.maxLevel();
            if(!mini){
                var site=atlas.zones().stream().filter(z->z.normal().contains(id)||z.elite().equals(id)).findFirst().orElseThrow();
                level=Math.min(m.maxLevel(),atlas.high(atlas.zones().indexOf(site)));
                check(level>=m.minLevel(),"species");
            }
            for(int i=0;i<obj.required();i++){
                var kill=new Kill(UUID.nameUUIDFromBytes((owner+"/"+f+"/"+obj.name()+"/"+i).getBytes(java.nio.charset.StandardCharsets.UTF_8)),owner,1,id,level,50);
                var before=read(f);
                check(before.counts().get(obj.name())==i,"initial count "+before);
                var result=loot.settle(kill).join();
                check(result.creditedNow(),"first credit");
                var retry=loot.settle(kill).join();
                check(!retry.creditedNow()&&retry.receipt().equals(result.receipt()),"duplicate");
                replays++;
                Visit after=read(f);
                check(after.counts().get(obj.name())==i+1&&after.gold()==before.gold()+result.gold(),"counter "+after);

            }
            if(obj.step()==2){
                hint(f,"NPC");
                turn(f,q,2);
                verifyForge(f,q);
                if(f==7)return;
                turn(f,q,3);
                hint(f,"tinh anh");
            }
        }
        hint(f,"NPC");
        turn(f,q,4);
        var member=new Member(new Life(new SessionKey(owner,f+10),1,worlds.get(f-1)),1,50);
        var site=atlas.arena();
        var trial=GuardianTrial.prepare(rules,journal,List.of(new Entry(member,new Valthera.Point(site.x(),site.z()))),upper,route.forest(),route).join();
        var eid=UUID.randomUUID();
        trial.begin(eid,List.of(member));
        var boss=f==1?rules.registry().get(atlas.guardian()):upper.guardian();
        var victory=trial.finish(new Kill(eid,owner,1,boss.id(),boss.maxLevel(),50),member.life(),List.of(member)).getFirst();
        check(loot.guardian(victory).join().creditedNow()&&!loot.guardian(victory).join().creditedNow(),"boss");
        check(read(f).guardianDefeated(),"victory");
        check(turn(f,q,5).passageOpen(),"seal");
    }
}
