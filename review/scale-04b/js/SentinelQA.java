package qa;

import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import com.ashenrealms.rpg.AshenRPG;
import java.util.UUID;
import java.util.List;

/** One isolated sandbox, single grant via generation-bound Core APIs. No item or event injection. */
public final class SentinelQA extends JavaPlugin {
    private final UUID owner=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
    private boolean started;
    public void onEnable() {
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        if (!core.isEnabled() || !getDataFolder().toPath().toAbsolutePath().normalize().toString()
                .replace('\\','/').endsWith("/m3_sentinel/server/plugins/SentinelQA")
                || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25719)
            throw new IllegalStateException("Sandbox only");
        Bukkit.getScheduler().runTaskTimer(this,()->{
            var p=Bukkit.getPlayer(owner);
            if (started || p==null || p.isDead() || p.getTicksLived()<45 || core.getResourceManager().isCustodyPending(owner)) return;
            var data=core.getCharacterManager().getCached(owner).orElse(null);
            if(data==null || data.generation()!=1 || data.getGold()!=0 ||
                    !p.getWorld().getName().equals("floor_01_valthera") ||
                    core.getEquipmentManager().getEffectiveLoadout(owner).slots().size()!=5) return;
            started=true;
            var wallet=core.getTransactionCoordinator().walletRepository();
            core.getDatabaseManager().forGeneration(owner,1,c->{
                var ids=List.of("mat_floor_04","mat_floor_05","mat_floor_06","mat_floor_07");
                for(String id:ids) if(wallet.getBalance(c,owner,id)!=0)throw new IllegalStateException(id);
                for(String id:ids)wallet.credit(c,owner,id,2);
                for(String id:ids) if(wallet.getBalance(c,owner,id)!=2)throw new IllegalStateException(id);
                return true;
            }).thenCompose(ok->core.getCharacterManager().creditGoldAsync(owner,250))
              .whenComplete((result,err)->Bukkit.getScheduler().runTask(this,()->{
                boolean valid=err==null && data.getGold()==250 && Bukkit.getPlayer(owner)==p;
                getLogger().info("JS_FIXTURE "+result+" "+err);
                p.sendMessage(valid?"JS_READY":"JS_ABORT");
              }));
        },1,5);
    }
}