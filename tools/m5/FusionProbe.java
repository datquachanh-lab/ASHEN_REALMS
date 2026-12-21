package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import com.ashenrealms.rpg.database.CraftingBalances;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.crafting.EnhancementConfig;
import org.bukkit.Bukkit;
import org.bukkit.inventory.Inventory;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.*;
import java.nio.file.Path;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import static qa.BossHealthProbe.*;

/** Actual Paper inventory and item meta. Synthetic effective gear and balances, no clicks. */
public final class FusionProbe extends JavaPlugin {
    public void onEnable(){
        getServer().getScheduler().runTaskLater(this,()->{
            try{run();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"survey-error",t);}
        },120L);
    }
    void run()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_towncity01","server"))
            && Bukkit.getIp().equals("127.0.0.1") && Bukkit.getPort()==25755 && Boolean.getBoolean("qa.fit")
            && Bukkit.getOnlinePlayers().isEmpty(),"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var smith=core.getBlacksmithGui();
        var describe=Class.forName("com.ashenrealms.rpg.gui.FusionBudget").getDeclaredMethod("describe",UUID.class,long.class,
                Collection.class,Tier.class,EnhancementConfig.class,CraftingBalances.class);
        describe.setAccessible(true);
        var id=UUID.randomUUID();
        var plain=PlainTextComponentSerializer.plainText();
        int count=0;
        for(var t:Tier.values()){
            if(t.isMax())continue;
            var gear=new ArrayList<ItemInstance>();
            for(String key:List.of("armor_ashen_helmet","acc_ashen_ring")){
                gear.add(new ItemInstance(UUID.randomUUID(),id,key,Rarity.COMMON,t,DurabilityState.full(100),0,0,SocketState.EMPTY,1));
            }
            var rule=core.getEnhancementConfig().findUpgradeRule(t).orElseThrow();
            long reserve=2*rule.stoneCost();
            for(boolean packed:List.of(false,true))for(long have:new long[]{4,reserve+4,reserve+5,reserve+6}){
                var inv=Bukkit.createInventory(null,54);
                var state=new BlacksmithGui.SessionState();
                state.setActiveTab(BlacksmithGui.Tab.STONE_FUSION);
                state.setSelectedFusionSourceTier(t);
                call(smith,"renderFusionTab",new Class<?>[]{Inventory.class,BlacksmithGui.SessionState.class,boolean.class},inv,state,packed);
                var price=new CraftingBalances(100,have,3);
                var lines=describe.invoke(null,id,1L,gear,t,core.getEnhancementConfig(),price);
                call(smith,"fusionAction",new Class<?>[]{Inventory.class,BlacksmithGui.SessionState.class,List.class},inv,state,lines);
                var lore=inv.getItem(BlacksmithGui.ACTION_SLOT).getItemMeta().lore().stream().map(plain::serialize).toList();
                check(lore.contains("Trong ví • "+t+" ×"+have+" · "+t.next().orElseThrow()+" ×3"),"wallet");
                check(lore.contains("Giữ "+reserve+" đá để thử nâng mỗi món 1 lần."),"need");
                check(lore.contains("Sẽ thiếu 1 đá "+t+" để nâng.")==(have==reserve+4),"deficit");
                check(lore.contains("Thiếu 1 đá "+t+" để ghép.")==(have==4),"short");
                check(lore.contains("Đá T7 chưa dùng để nâng trang bị.")==(t==Tier.T6),"last step");
                check(lore.stream().noneMatch(l->l.contains("Đang kiểm tra")),"loading");
                getLogger().info("fusion-ok "+t+" "+packed+" "+have+" "+reserve+" "+lore.size());
                if(t==Tier.T5&&packed&&have==reserve+4)getLogger().info("fusion-example "+lore);
                count++;
            }
        }
        getLogger().info("survey-ended fusion="+count);
    }
}
