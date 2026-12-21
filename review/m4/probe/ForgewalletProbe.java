package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.HuntDirectory;
import com.ashenrealms.rpg.gui.ForgeSources;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import org.bukkit.*;
import org.bukkit.plugin.java.JavaPlugin;
import static qa.BossHealthProbe.*;

public final class ForgewalletProbe extends JavaPlugin {
    private Object adapter;
    private AshenRPG core;
    private UUID owner;
    private boolean closed;
    private void finish(Throwable error){
        if(closed)return;
        closed=true;
        if(error!=null)getLogger().log(java.util.logging.Level.SEVERE,"forgewallet-failed",error);
        else getLogger().info("forgewallet-verified warm="+Boolean.getBoolean("qa.warm"));
        getLogger().info("forgewallet-finished");
    }
    public void onEnable(){Bukkit.getScheduler().runTaskLater(this,()->{
        try{
            check(Boolean.getBoolean("qa.forgewallet")&&Bukkit.getIp().equals("127.0.0.1")&&Bukkit.getPort()==25755
                &&Bukkit.getOnlinePlayers().isEmpty()&&Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_forgewallet","play","server")),"sandbox");
            core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
            adapter=field(field(core.getCombat(),"skills"),"valthera");
            owner=UUID.fromString(Files.readAllLines(Path.of("owners.txt")).getFirst());
            for(int f=1;f<=7;f++)checkRules(f);
            read(0);
        }catch(Throwable t){finish(t);}
    },60);}
    private HuntDirectory guide(int floor)throws Exception{
        return (HuntDirectory)((Map<?,?>)field(adapter,"guides")).get(TowerPortal.FLOORS.get(floor-1));
    }
    private String messages(int floor,Visit v){
        return call(adapter,"questLines",new Class[]{int.class,Visit.class},floor,v).toString();
    }
    private void checkRules(int floor)throws Exception{
        var menu=guide(floor);
        var rule=core.getEnhancementConfig().findUpgradeRule(ForgeSources.dropTier(floor)).orElseThrow();
        var stone=core.getItemRegistry().findStone(rule.stoneTier()).orElseThrow();
        for(long gold:new long[]{rule.goldCost()-1,rule.goldCost()})
            for(long count:new long[]{rule.stoneCost()-1,rule.stoneCost()}){
                var quote=new ForgeBudget(rule,stone.id(),count);
                var state=new Visit(2,null,Map.of(),gold,0,1,50,false,false,false,false,false,List.of(),null,ForgeCheck.NOT_PROVEN,quote);
                String text=messages(floor,state);
                var path=menu.questRoute(state,0,0,Map.of(),core.getItemRegistry());
                check((count<rule.stoneCost()?path.size()==2:path.isEmpty())&&text.contains(quote.summary(gold)),"wrong tip "+text+path);
                getLogger().info("forgewallet-case "+floor+" "+count+" "+gold+" "+path.size()+" "+quote.summary(gold));
            }
    }
    @SuppressWarnings("unchecked")
    private void read(int iteration){
        var future=(CompletableFuture<Visit>)call(adapter,"inspect",new Class[]{UUID.class,long.class,int.class},owner,1L,1);
        future.whenComplete((state,error)->Bukkit.getScheduler().runTask(this,()->{
            try{
                if(error!=null)throw new IllegalStateException(error);
                var budget=Objects.requireNonNull(state.forgeBudget());
                var menu=guide(1);
                check(state.gold()==583&&budget.stones()==2&&budget.missingStones()==0&&state.level()==2
                        &&state.completed()==2&&state.forgeCheck()==ForgeCheck.NOT_PROVEN&&state.award()==null,"snapshot");
                check(menu.questRoute(state,95.5,175.5,Map.of(),core.getItemRegistry()).isEmpty()
                        &&menu.townRoute(state,95.5,175.5).isEmpty(),"unnecessary trip");
                String text=messages(1,state);
                check(text.contains("Đá T1 2/2")&&text.contains("Vàng 583/200")&&!text.contains("Bãi 2"),"wallet "+text);
                getLogger().info("forgewallet-read "+iteration+" "+text);
                if(iteration==0)read(1);else finish(null);
            }catch(Throwable t){finish(t);}
        }));
    }
}
