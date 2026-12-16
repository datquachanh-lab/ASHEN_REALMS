package qa;

import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import com.ashenrealms.rpg.AshenRPG;
import java.util.UUID;
import java.util.List;

/** One isolated sandbox, single grant via generation-bound Core APIs. Empty storage slots receive one vanilla stone each. */
public final class BagQA extends JavaPlugin implements org.bukkit.event.Listener {
    private final UUID owner=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
    private boolean started;
    public void onEnable() {
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        if (!core.isEnabled() || !getDataFolder().toPath().toAbsolutePath().normalize().toString()
                .replace('\\','/').endsWith("/m3_jy_full/server/plugins/BagQA")
                || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25719)
            throw new IllegalStateException("Sandbox only");
        Bukkit.getPluginManager().registerEvents(this,this);
        Bukkit.getScheduler().runTaskTimer(this,()->{
            var p=Bukkit.getPlayer(owner);
            if(started || p==null || p.isDead() || p.getTicksLived()<60 || core.getResourceManager().isCustodyPending(owner))return;
            var data=core.getCharacterManager().getCached(owner).orElse(null);
            if(data==null || data.generation()!=1 || data.getGold()!=0 ||
                    !p.getWorld().getName().equals("floor_01_valthera") ||
                    core.getEquipmentManager().getEffectiveLoadout(owner).slots().size()!=7) return;
            started=true;
            var wallet=core.getTransactionCoordinator().walletRepository();
            core.getDatabaseManager().forGeneration(owner,1,c->{
                var stock=java.util.Map.of("mat_floor_02",4,"mat_floor_04",2);
                for(String id:stock.keySet()) if(wallet.getBalance(c,owner,id)!=0)throw new IllegalStateException(id);
                for(String id:stock.keySet())wallet.credit(c,owner,id,stock.get(id));
                for(String id:stock.keySet()) if(wallet.getBalance(c,owner,id)!=stock.get(id))throw new IllegalStateException(id);
                return true;
            }).thenCompose(ok->core.getCharacterManager().creditGoldAsync(owner,180))
              .whenComplete((result,err)->Bukkit.getScheduler().runTask(this,()->{
                boolean valid=err==null && result.newGold()==180 && Bukkit.getPlayer(owner)==p;
                getLogger().info("JY_FIXTURE "+result+" "+err);
                if(valid){
                    var inv=p.getInventory();
                    int count=0;
                    for(int i=0;i<36;i++)if(inv.getItem(i)==null){
                        inv.setItem(i,new org.bukkit.inventory.ItemStack(org.bukkit.Material.STONE));
                        count++;
                    }
                    getLogger().info("JY_STONE "+count+" empty="+inv.firstEmpty());
                    valid=count>0 && inv.firstEmpty()==-1;
                }
                p.sendMessage(valid?"JY_READY":"JY_ABORT");
              }));
        },1,5);
    }
}