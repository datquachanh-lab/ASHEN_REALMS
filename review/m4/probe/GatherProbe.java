package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class GatherProbe extends JavaPlugin {
    @Override public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::inspect,50);}
    @SuppressWarnings("unchecked")
    private void inspect(){
        try{
            check(Boolean.getBoolean("qa.gather")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getOnlinePlayers().isEmpty(),"isolation");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var adapter=field(field(core.getCombat(),"skills"),"valthera");
            var guides=(Map<?,?>)field(adapter,"guides");
            var rules=(Valthera)field(adapter,"rules");
            for(int f=1;f<=7;f++){
                var name=TowerPortal.FLOORS.get(f-1);
                var guide=(HuntDirectory)guides.get(name);
                var upper=f==1?null:(UpperHunts)call(adapter,"upper",new Class[]{World.class},Bukkit.getWorld(name));
                var q=f==1?rules.quests():upper.quests();
                var atlas=f==1?rules.atlas():upper.atlas();
                var amounts=new TreeMap<>((Map<String,Integer>)call(q,"materials",new Class[]{}));
                var obj=q.objectives().getFirst();
                check(amounts.size()==2,"wallet keys");
                for(int i=0;i<6;i++){
                    var gate=atlas.gate(i);
                    for(int mask=0;mask<4;mask++){
                        var supplies=new ArrayList<ValtheraJournal.Supply>();
                        var missing=new ArrayList<String>();
                        for(var entry:amounts.entrySet()){
                            boolean need=(mask&(1<<supplies.size()))!=0;
                            int n=entry.getValue();
                            supplies.add(new ValtheraJournal.Supply(entry.getKey(),need?n-1:n,n));
                            if(need)missing.add(core.getItemRegistry().findMaterial(entry.getKey()).orElseThrow().displayName());
                        }
                        var v=new ValtheraJournal.Visit(1,null,Map.of(obj.name(),obj.required()),0,0,atlas.low(i),50,
                                false,false,false,false,false,supplies);
                        var lines=guide.questRoute(v,gate.x()+.5,gate.z()+.5,Map.of(),core.getItemRegistry());
                        check(lines.stream().filter(l->l.contains("% mỗi lần hạ")).count()==missing.size(),"materials "+lines);
                        for(String label:missing)check(lines.toString().contains(label),"localized "+label);
                        if(mask==0)check(lines.size()==1&&lines.getFirst().contains("NPC"),"return");
                        else check(lines.get(1).contains("Bãi ")&&!lines.toString().contains("mat_floor_"),"guidance");
                        getLogger().info("gather-row "+f+" "+i+" "+mask+" "+lines);
                    }
                }
            }
            getLogger().info("gather-verified warm="+Boolean.getBoolean("qa.warm"));
        }catch(Throwable e){getLogger().log(java.util.logging.Level.SEVERE,"gather-failed",e);}
        finally{getLogger().info("gather-finished");}
    }
}
