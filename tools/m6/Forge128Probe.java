package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.database.UpgradeQuote;
import com.ashenrealms.rpg.gui.BlacksmithGui;
import com.ashenrealms.rpg.world.valthera.*;
import java.nio.file.Path;
import java.util.*;
import org.bukkit.*;
import org.bukkit.inventory.*;
import org.bukkit.plugin.java.JavaPlugin;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;

/** Isolated smoke fixture. No player, purchase or wallet write. */
public final class Forge128Probe extends JavaPlugin {
    public void onEnable(){
        Bukkit.getScheduler().runTaskLater(this,()->{
            try{verify();}catch(Throwable t){getLogger().log(java.util.logging.Level.SEVERE,"Forge failure",t);}
        },55L);
    }
    private static void check(boolean ok,String detail){if(!ok)throw new IllegalStateException(detail);}
    private void verify()throws Exception{
        check(Path.of("").toRealPath().endsWith(Path.of(".runtime_sandbox","m4_forge128","server"))
            && Bukkit.getOnlinePlayers().isEmpty() && Bukkit.getIp().equals("127.0.0.1")
            && Bukkit.getPort()==25757,"isolation");
        var core=(AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG");
        var forge=Objects.requireNonNull(core.getBlacksmithGui());
        var render=BlacksmithGui.class.getDeclaredMethod("renderUpgradeAction",Inventory.class,UUID.class,
            BlacksmithGui.SessionState.class,UpgradeQuote.class,Map.class,boolean.class);
        render.setAccessible(true);
        var state=new BlacksmithGui.SessionState();
        state.setActiveTab(BlacksmithGui.Tab.TIER_UPGRADE);
        Inventory menu=Bukkit.createInventory(null,54);
        UUID id=UUID.randomUUID();
        String[] expected={"T3 ×21","Chưa có nguyên liệu tầng.","Chưa đọc được ví."};
        for(int i=0;i<3;i++){
            render.invoke(forge,menu,id,state,null,i==0?Map.of("stone_t3",21L,"mat_floor_01",44L):i==1?Map.of():null,true);
            var icon=ItemStack.deserializeBytes(menu.getItem(BlacksmithGui.ACTION_SLOT).serializeAsBytes());
            String lore=icon.lore().stream().map(PlainTextComponentSerializer.plainText()::serialize)
                .collect(java.util.stream.Collectors.joining(" "));
            check(lore.contains(expected[i]) && lore.contains("1 ×44")== (i==0) && lore.contains("T3 ×21")== (i==0),lore);
        }
        var w=Objects.requireNonNull(Bukkit.getWorld("floor_01_valthera"));
        int y=w.getMaxHeight()-6;
        var at=new Location(w,4.5,y,4.5);
        at.getChunk().load();
        var floor=w.getBlockAt(4,y-1,4);
        var feet=w.getBlockAt(4,y,4);
        var head=w.getBlockAt(4,y+1,4);
        check(floor.isEmpty() && feet.isEmpty() && head.isEmpty(),"fixture not empty");
        var saved=List.of(floor.getState(),feet.getState(),head.getState());
        var shape=new Valthera.Clearance(0,2);
        try{
            floor.setType(Material.STONE,false);
            check(ValtheraHost.fits(at,shape),"air");
            for(int n=1;n<=8;n++){
                var snow=(org.bukkit.block.data.type.Snow)Material.SNOW.createBlockData();
                snow.setLayers(n);
                feet.setBlockData(snow,false);
                check(ValtheraHost.fits(at,shape)==(n<=2),"layers "+n);
            }
            feet.setType(Material.SNOW,false);
            head.setType(Material.SNOW,false);
            check(!ValtheraHost.fits(at,shape),"blocked head");
            head.setType(Material.AIR,false);
            floor.setType(Material.MAGMA_BLOCK,false);
            check(!ValtheraHost.fits(at,shape),"magma");
        }finally{for(var b:saved)check(b.update(true,false),"restore");}
        getLogger().info("Forge128 verified 3 tooltips and 11 clearance cases");
    }
}
