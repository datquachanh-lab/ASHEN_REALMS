package qa;
import com.ashenrealms.rpg.gui.AshenGuiHolder;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.inventory.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;
import java.util.UUID;

public final class GuardQA extends JavaPlugin implements Listener {
    private final UUID owner=UUID.fromString("597b8668-c570-3381-8404-90fc22d4c220");
    private boolean used;
    private void log(String text){getLogger().info("JP "+Bukkit.getCurrentTick()+" "+text);}
    public void onEnable(){
        if(!getDataFolder().toPath().toAbsolutePath().normalize().toString().replace('\\','/').endsWith("/m3_clickguard/server/plugins/GuardQA")
            || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25719)throw new IllegalStateException("sandbox");
        Bukkit.getPluginManager().registerEvents(this,this);
    }
    private boolean forge(InventoryEvent e){
        return e.getView().getPlayer().getUniqueId().equals(owner)
             && e.getInventory().getHolder() instanceof AshenGuiHolder h
             && h.getGuiType()==AshenGuiHolder.GuiType.BLACKSMITH;
    }
    @EventHandler(priority=EventPriority.MONITOR)
    public void click(InventoryClickEvent e){
        if(!forge(e))return;
        log("CLICK "+e.getClick()+" raw="+e.getRawSlot()+" result="+e.getResult()+" action="+e.getAction());
        if(used||e.getClick()!=ClickType.NUMBER_KEY)return;
        used=true;
        var p=(Player)e.getWhoClicked();
        Bukkit.getScheduler().runTask(this,()->{
            if(!p.isOnline()||p.getOpenInventory().getTopInventory()!=e.getInventory()
                ||!p.getItemOnCursor().getType().isAir()||p.getInventory().contains(Material.COBBLESTONE))return;
            p.setItemOnCursor(new ItemStack(Material.COBBLESTONE,4));
            log("CURSOR "+p.getItemOnCursor().getAmount());
            p.sendMessage("JP_CURSOR");
        });
    }
    @EventHandler(priority=EventPriority.MONITOR)
    public void drag(InventoryDragEvent e){
        if(!forge(e))return;
        log("DRAG slots="+e.getRawSlots()+" result="+e.getResult()+" before="+e.getOldCursor().getAmount());
        Bukkit.getScheduler().runTask(this,()->{
            var p=(Player)e.getWhoClicked();
            log("AFTER cursor="+p.getItemOnCursor().getAmount()+" type="+p.getItemOnCursor().getType()+" bag="+p.getInventory().contains(Material.COBBLESTONE));
        });
    }
}
