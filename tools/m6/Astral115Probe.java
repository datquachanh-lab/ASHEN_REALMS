package qa;

import com.ashenrealms.rpg.world.MobModels;
import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.ValtheraHost;
import kr.toxicity.model.api.BetterModel;
import org.bukkit.*;
import org.bukkit.entity.Husk;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;

public final class Astral115Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable failure){
                getLogger().log(java.util.logging.Level.SEVERE,"Probe failed",failure);
            }
        },80L);
    }
    private void verify(){
        var world=Objects.requireNonNull(Bukkit.getWorld(TowerPortal.FINALE));
        if(!Bukkit.getOnlinePlayers().isEmpty())throw new IllegalStateException("Not isolated");
        String id=MobModels.AETHERION;
        BetterModel.model(id).orElseThrow();
        var core=Objects.requireNonNull(Bukkit.getPluginManager().getPlugin("AshenRPG"));
        var h=world.spawn(new Location(world,.5,100,-33.5),Husk.class,e->{
            e.setAI(false);
            e.setPersistent(false);
            e.setInvulnerable(true);
        });
        var uuid=h.getUniqueId();
        try{
            ValtheraHost.finaleVisual(core,h,null);
            if(ValtheraHost.bound(h))throw new IllegalStateException("Untagged");
            h.addScoreboardTag("ashen.boss");
            ValtheraHost.finaleVisual(core,h,null);
            if(!ValtheraHost.owns(h,id))throw new IllegalStateException("No binding");
            var registry=BetterModel.registry(uuid).orElseThrow();
            if(registry.trackers().size()!=1 || !registry.hitBoxes().isEmpty())
                throw new IllegalStateException("Unexpected registry");
            for(String clip:List.of("mark","cross","pulse","eclipse"))
                ValtheraHost.finaleVisual(core,h,clip);
        }finally{h.remove();}
        Bukkit.getScheduler().runTaskLater(this,()->{
            if(BetterModel.registry(uuid).filter(r->!r.trackers().isEmpty()).isPresent() || h.isValid())
                throw new IllegalStateException("Stale host");
            getLogger().info("Astral115 verified single tracker, zero extra hitboxes, clean retirement");
        },40L);
    }
}
