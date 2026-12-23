package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.database.UpgradeQuote;
import com.ashenrealms.rpg.gui.*;
import com.ashenrealms.rpg.world.*;
import java.nio.file.Path;
import java.util.*;
import org.bukkit.*;
import org.bukkit.inventory.*;
import org.bukkit.plugin.java.JavaPlugin;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;

/** Cross-check the loaded quest costs with the drop guide and serialized forge icon. */
public final class Materials130Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"Materials failure",t);}
        },55L);
    }
    private static void check(boolean ok,String detail){if(!ok)throw new IllegalStateException(detail);}
    private static Object field(Object o,String name)throws Exception{
        var f=o.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return Objects.requireNonNull(f.get(o));
    }
    private void verify()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_materials130","server"))
            && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1")
            && Bukkit.getPort()==25757,"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var guides=(Map<?,?>)field(field(field(core.getCombat(),"skills"),"valthera"),"guides");
        var forge=Objects.requireNonNull(core.getBlacksmithGui());
        var render=BlacksmithGui.class.getDeclaredMethod("renderUpgradeAction",Inventory.class,UUID.class,
            BlacksmithGui.SessionState.class,UpgradeQuote.class,Map.class,boolean.class);
        render.setAccessible(true);
        var state=new BlacksmithGui.SessionState();
        state.setActiveTab(BlacksmithGui.Tab.TIER_UPGRADE);
        Inventory menu=Bukkit.createInventory(null,54);
        UUID id=UUID.randomUUID();
        var stock=new TreeMap<String,Long>();
        int n=0;
        for(var world:TowerPortal.FLOORS){
            var guide=(HuntDirectory)guides.get(world);
            var atlas=(HuntingAtlas.Floor)field(guide,"atlas");
            var chain=field(guide,"chain");
            var costs=chain.getClass().getDeclaredMethod("materials");
            costs.setAccessible(true);
            var required=(Map<?,?>)costs.invoke(chain);
            int floor=TowerPortal.FLOORS.indexOf(world)+1;
            check(required.size()==2,world);
            double x=atlas.city().x()+.5,z=atlas.city().z()+.5;
            for(var entry:required.entrySet()){
                var key=(String)entry.getKey();
                var material=core.getItemRegistry().findMaterial(key).orElseThrow();
                long amount=((Number)entry.getValue()).longValue();
                check(material.floor()==floor && amount>0 && stock.putIfAbsent(key,amount)==null,key);
                for(int level=atlas.minLevel();level<=atlas.maxLevel();level++){
                    var hint=guide.materialHint(key,level,x,z).orElseThrow();
                    check(!hint.chance().isBlank() && !hint.mob().isBlank() &&
                        guide.route(1,hint.slot(),level,x,z)!=null,key+" "+level);
                    n++;
                }
            }
        }
        check(stock.size()==14 && n==100,"coverage "+n);
        render.invoke(forge,menu,id,state,null,stock,true);
        var icon=ItemStack.deserializeBytes(menu.getItem(BlacksmithGui.ACTION_SLOT).serializeAsBytes());
        var lines=icon.lore().stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
        for(var e:stock.entrySet()){
            var m=core.getItemRegistry().findMaterial(e.getKey()).orElseThrow();
            String text=m.displayName()+" ×"+e.getValue();
            check(lines.stream().filter(l->l.startsWith("Tầng "+m.floor()+" · ")
                && (l.contains(text+" · ") || l.endsWith(text))).count()==1,text);
        }
        lines.stream().filter(l->l.startsWith("Tầng ")).forEach(l->getLogger().info("Materials130 row "+l));
        getLogger().info("Materials130 verified 14 quest materials and 100 level routes");
    }
}
