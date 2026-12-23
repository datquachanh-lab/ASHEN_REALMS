package qa;

import com.ashenrealms.rpg.gui.RaceSelectionGui;
import org.bukkit.*;
import org.bukkit.event.entity.*;
import org.bukkit.inventory.Inventory;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;

public final class Origins117Probe extends JavaPlugin {
    private static final String[] IDS={"human","high_elf","dwarf","beastfolk","umbrakin","drakari","seraphim"};
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable failure){
                getLogger().log(java.util.logging.Level.SEVERE,"Origins probe failed",failure);
            }
        },60L);
    }
    private void verify()throws Exception{
        if(!Bukkit.getOnlinePlayers().isEmpty())throw new IllegalStateException("Not isolated");
        var core=Objects.requireNonNull(Bukkit.getPluginManager().getPlugin("AshenRPG"));
        if(!core.getConfig().getBoolean("progression.passive-recovery"))throw new IllegalStateException("Recovery off");
        for(var events:List.of(FoodLevelChangeEvent.getHandlerList(),EntityExhaustionEvent.getHandlerList(),
                EntityDamageEvent.getHandlerList())){
            if(Arrays.stream(events.getRegisteredListeners()).filter(r->r.getPlugin()==core
                    && r.getListener().getClass().getSimpleName().equals("RpgHunger")).count()!=1)
                throw new IllegalStateException("Hunger registration");
        }
        var key=new NamespacedKey(core,"race_id");
        var factory=RaceSelectionGui.class.getDeclaredMethod("create",NamespacedKey.class,boolean.class);
        factory.setAccessible(true);
        for(boolean styled:List.of(true,false)){
            var inv=(Inventory)factory.invoke(null,key,styled);
            if(inv.getSize()!=54 || inv.getItem(49).getType()!=Material.GRAY_DYE)throw new IllegalStateException("Layout");
            String layout=styled?"1122.33441122.3344.5566677..5566677.":"..........1.2.3.4............5.6.7..";
            for(int i=0;i<54;i++){
                var item=inv.getItem(i);
                var meta=item==null?null:item.getItemMeta();
                var actual=meta==null?null:meta.getPersistentDataContainer().get(key,PersistentDataType.STRING);
                int n=i>=layout.length()?-1:layout.charAt(i)-'1';
                if(!Objects.equals(actual,n<0?null:IDS[n]))throw new IllegalStateException("Slot "+i);
                if(n>=0 && styled && !"ashen:origin_slot".equals(String.valueOf(meta.getItemModel())))
                    throw new IllegalStateException("Invisible target "+i);
            }
        }
        getLogger().info("Origins117 verified 108 server slots and 3 hunger handlers");
    }
}
