package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.world.*;
import java.nio.file.Path;
import java.util.*;
import org.bukkit.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;

public final class Hunt126Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"Hunt failure",t);}
        },60L);
    }
    private static Object field(Object o,String n)throws Exception{
        var f=o.getClass().getDeclaredField(n);
        f.setAccessible(true);
        return Objects.requireNonNull(f.get(o));
    }
    private static void check(boolean ok,String detail){if(!ok)throw new IllegalStateException(detail);}
    private void verify()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_hunt126","server"))
            && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1")
            && Bukkit.getPort()==25757,"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var guides=(Map<?,?>)field(field(field(core.getCombat(),"skills"),"valthera"),"guides");
        int count=0;
        for(String w:TowerPortal.FLOORS){
            var g=(HuntDirectory)guides.get(w);
            int level=((HuntingAtlas.Floor)field(g,"atlas")).minLevel();
            for(boolean pack:List.of(false,true)){
                var inv=g.create(0.,0.,core.getItemRegistry(),level,0L,Map.of(),List.of(),null,pack);
                check(inv.getSize()==54 && field(inv.getHolder(false),"styled").equals(pack),w+" style "+pack);
                for(int i=0;i<54;i++){
                    count++;
                    String key=w+" "+pack+" "+i;
                    var item=inv.getItem(i);
                    if(!g.pointsTo(i) && HuntPanel.at(i,pack)==null){
                        check(pack?item==null:item!=null && item.getType().name().endsWith("_PANE"),key);
                        continue;
                    }
                    check(item!=null,key);
                    var copy=ItemStack.deserializeBytes(item.serializeAsBytes());
                    var meta=copy.getItemMeta();
                    check(copy.getType()==item.getType() && meta.hasDisplayName() && meta.hasLore(),key);
                    check(pack?new NamespacedKey("ashen","origin_slot").equals(meta.getItemModel()):!meta.hasItemModel(),key);
                }
            }
        }
        check(count==756,"count");
        getLogger().info("Hunt126 verified 14 boards and 756 slots");
    }
}
