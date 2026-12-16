package qa;
import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.race.Race;
import org.bukkit.Bukkit;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.charset.StandardCharsets;

public final class Roles extends JavaPlugin {
    record Fixture(String name,Race race,PlayerClass role,long cost) {}
    public void onEnable() {
        if (!getDataFolder().getAbsolutePath().replace('\\','/').endsWith("/m3_kn_roles/server/plugins/Roles")
                || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25719) throw new IllegalStateException();
        var core=(AshenRPG) Bukkit.getPluginManager().getPlugin("AshenRPG");
        var cm=core.getCharacterManager();
        var wallet=core.getTransactionCoordinator().walletRepository();
        for(var f:List.of(new Fixture("KNRanger",Race.SERAPHIM,PlayerClass.RANGER,155),
                new Fixture("KNArcanist",Race.HIGH_ELF,PlayerClass.ARCANIST,160),
                new Fixture("KNWarden",Race.DRAKARI,PlayerClass.WARDEN,165))) {
            UUID id=UUID.nameUUIDFromBytes(("OfflinePlayer:"+f.name()).getBytes(StandardCharsets.UTF_8));
            cm.adminSetRace(id,f.name(),f.race()).thenCompose(ok->{
                if(!ok) throw new IllegalStateException("race");
                return cm.adminSetClass(id,f.role());
            }).thenCompose(ok->{
                if(!ok) throw new IllegalStateException("class");
                return cm.setTutorialCompleted(id,true);
            }).thenCompose(ok->{
                if(!ok) throw new IllegalStateException("tutorial");
                return core.getDatabaseManager().forGeneration(id,1,c->{
                    for(String mat:List.of("mat_floor_01","mat_floor_02")){
                        if(wallet.getBalance(c,id,mat)!=0) throw new IllegalStateException("wallet");
                        wallet.credit(c,id,mat,mat.endsWith("1")?3:2);
                    }
                    return true;
                });
            }).thenCompose(ok->cm.creditGoldAsync(id,f.cost()))
              .whenComplete((res,err)->getLogger().info("KN "+f.name()+" "+res+" "+err));
        }
    }
}