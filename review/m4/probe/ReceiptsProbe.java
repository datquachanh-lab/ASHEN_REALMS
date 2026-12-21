package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class ReceiptsProbe extends JavaPlugin {
    private int index;
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,this::next,50);}
    private void fail(Throwable e){
        getLogger().log(java.util.logging.Level.SEVERE,"receipts-failed",e);
        getLogger().info("receipts-finished");
    }
    private void next(){
        try{
            check(Boolean.getBoolean("qa.receipts") && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1"),"sandbox");
            var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            var adapter=field(field(core.getCombat(),"skills"),"valthera");
            var g=field(adapter,"givers");
            var journal=(ValtheraJournal)field(g,"journal");
            var route=(FrontierRoute)field(g,"route");
            int floor=index%7+1;
            UUID id=UUID.fromString(Files.readAllLines(Path.of("owners.txt")).get(index/7));
            journal.inspect(id,1,floor,route.forest(),route).whenComplete((v,error)->
                Bukkit.getScheduler().runTask(this,()->{
                    try{
                        if(error!=null)throw new IllegalStateException("read "+index,error);
                        var r=v.firstGuardian();
                        check(v.guardianDefeated()&&r!=null&&!r.creditedNow()&&v.award()==null,"proof");
                        var lines=(List<?>)call(adapter,"questLines",new Class[]{int.class,ValtheraJournal.Visit.class},floor,v);
                        check(lines.stream().filter(s->s.toString().contains("Thưởng lần thắng đầu")).count()==1,"history");
                        var text=lines.toString();
                        check(!text.contains("Guardian · Đã nhận") && lines.contains("§bGuardian · Thưởng lần thắng đầu §f· "+r.xp()+" XP §6· "+r.gold()+" vàng"),"history label and exact xp/gold "+index);
                        for(var entry:r.materials().entrySet()){
                            String label=core.getItemRegistry().findMaterial(entry.getKey()).map(com.ashenrealms.rpg.items.MaterialDefinition::displayName).orElse(entry.getKey());
                            check(text.contains(label+" ×"+entry.getValue()),"materials");
                        }
                        getLogger().info("receipts-row "+index+" "+r.receipt()+" "+r.xp()+" "+r.gold()+" "+new TreeMap<>(r.materials()));
                        if(++index<49){next();return;}
                        getLogger().info("receipts-verified warm="+Boolean.getBoolean("qa.warm"));
                        getLogger().info("receipts-finished");
                    }catch(Throwable e){fail(e);}
                }));
        }catch(Throwable e){fail(e);}
    }
}
