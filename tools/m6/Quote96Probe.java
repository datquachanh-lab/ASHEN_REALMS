package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.crafting.EnhancementConfig;
import com.ashenrealms.rpg.database.UpgradeQuote;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.utils.ItemBuilder;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;
import java.nio.file.Path;
import java.util.*;

public final class Quote96Probe extends JavaPlugin {
    static void check(boolean ok,String key){if(!ok)throw new AssertionError(key);}
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try { runProbe(); }
            catch(Throwable e){ getLogger().log(java.util.logging.Level.SEVERE,"quote96 failed",e); }
        },35);
    }

    @SuppressWarnings("unchecked")
    void runProbe() throws Exception {
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_quote96","server"))
                && Bukkit.isPrimaryThread() && Bukkit.getIp().equals("127.0.0.1")
                && Bukkit.getPort()==25755 && Bukkit.getOnlinePlayers().isEmpty(),"sandbox");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var registry=core.getItemRegistry();
        var config=core.getEnhancementConfig();
        var preview=BlacksmithGui.class.getDeclaredMethod("upgradePreview",ItemInstance.class,
                ItemRegistry.class,EnhancementConfig.class,UpgradeQuote.class);
        preview.setAccessible(true);
        var serializer=PlainTextComponentSerializer.plainText();
        var owner=UUID.randomUUID();
        var inv=Bukkit.createInventory(null,54,Component.text("QA96"));
        int count=0;
        for(String key:List.of("wpn_vanguard_greatsword","acc_ashen_ring")){
            var base=ItemInstance.createNew(UUID.randomUUID(),owner,registry.requireTemplate(key),Rarity.COMMON).issuedFor(1);
            for(var tier:Tier.values()){
                if(tier.isMax())continue;
                var rule=config.findUpgradeRule(tier).orElseThrow();
                for(int n:new int[]{0,rule.pityThreshold()-1,rule.pityThreshold()}){
                    var quote=new UpgradeQuote(n==0?0:rule.goldCost(),n==0?0:rule.stoneCost(),n);
                    var lore=(List<Component>)preview.invoke(null,base.withTier(tier),registry,config,quote);
                    var icon=ItemBuilder.of(Material.SMITHING_TABLE).name(Component.text("Nâng bậc trang bị"))
                            .lore(lore).hideFlags().build();
                    inv.setItem(0,icon);
                    var copy=ItemStack.deserializeBytes(inv.getItem(0).serializeAsBytes());
                    var lines=copy.lore().stream().map(serializer::serialize).toList();
                    check(lines.equals(lore.stream().map(serializer::serialize).toList()),"lore round trip");
                    check(lines.contains("Trượt "+n+"/"+rule.pityThreshold()+" • Chung mọi món lên "+rule.toTier()),"progress");
                    boolean ready=n==rule.pityThreshold();
                    check(lines.stream().anyMatch(s->s.contains("100%"))==ready,"guaranteed");
                    check(lines.stream().anyMatch(s->s.startsWith("Thất bại"))!=ready,"failure warning");
                    check(lines.stream().filter(s->s.contains("thiếu ")).count()==(n==0?2:0),"cost");
                    count++;
                }
            }
        }
        check(count==36,"coverage");
        getLogger().info("quote96 complete cards="+count);
    }
}
