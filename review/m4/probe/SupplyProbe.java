package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.world.valthera.ValtheraJournal.Directory;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.*;
import org.bukkit.inventory.Inventory;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import static qa.BossHealthProbe.*;

public final class SupplyProbe extends JavaPlugin {
    private static List<String> lore(Inventory inv,int index){
        var item=Objects.requireNonNull(inv.getItem(index));
        return item.getItemMeta().lore().stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
    }
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{
                check(Boolean.getBoolean("qa.supply") && Bukkit.getIp().equals("127.0.0.1")
                        && Bukkit.getOnlinePlayers().isEmpty(),"not isolated");
                var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
                var items=core.getItemRegistry();
                var smith=core.getBlacksmithGui();
                for(boolean unlocked:List.of(false,true)){
                    var book=TowerDirectory.create(unlocked?new Directory(50,7,5,true,50):new Directory(1,0,4,false,8),
                        r->unlocked,items);
                    check(book.getHolder(false) instanceof AshenGuiHolder h && h.getGuiType()==AshenGuiHolder.GuiType.TOWER,"holder");
                    for(int f=1;f<=7;f++){
                        var lines=lore(book,9+f);
                        check(lines.size()==8 && lines.get(2).startsWith(unlocked?"X ":"Cổng chưa hoạt động"),"gate "+f);
                        for(int m=2*f-1;m<=2*f;m++){
                            var key=String.format(Locale.ROOT,"mat_floor_%02d",m);
                            check(lines.contains(" • "+items.findMaterial(key).orElseThrow().displayName()),key);
                        }
                        check(lines.contains(" • Đá nâng cấp T"+Math.min(6,f)),"stone "+f);
                        if(unlocked)getLogger().info("supply-floor "+f+" "+lines.subList(4,7));
                    }
                    check(lore(book,31).size()==4,"extra drops at Nexus");
                }
                for(boolean packed:List.of(false,true)){
                    var state=new BlacksmithGui.SessionState();
                    for(var source:Tier.values()){
                        if(source.isMax())continue;
                        state.setSelectedFusionSourceTier(source);
                        var inv=Bukkit.createInventory(null,54);
                        call(smith,"renderFusionTab",new Class<?>[]{Inventory.class,BlacksmithGui.SessionState.class,boolean.class},inv,state,packed);
                        var lines=lore(inv,BlacksmithGui.ACTION_SLOT);
                        check(lines.stream().anyMatch(l->l.contains("Tầng "+source.getValue())),"missing hunt "+source);
                        for(var where:List.of(lines,lore(inv,9+source.getValue()))){
                            check(where.contains("Đá T7 chưa dùng để nâng trang bị.")==(source==Tier.T6),"T7 warning");
                            check(where.contains("Nâng T6 → T7 cần 8 đá T6.")==(source==Tier.T6),"price warning");
                        }
                        if(source==Tier.T6)getLogger().info("supply-fusion packed="+packed+" "+lines);
                    }
                }
                getLogger().info("supply-verified warm="+Boolean.getBoolean("qa.warm")+" gates=14 fusion=12");
            }catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"supply-failed",t);}
            finally{getLogger().info("supply-finished");}
        },60);
    }
}
