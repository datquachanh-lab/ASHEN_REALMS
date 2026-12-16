package qa;

import com.ashenrealms.rpg.AshenRPG;
import com.ashenrealms.rpg.items.AssetDescriptor;
import com.ashenrealms.rpg.listeners.PaperAssetResolver;
import net.kyori.adventure.text.Component;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.event.*;
import org.bukkit.event.inventory.*;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.inventory.*;
import org.bukkit.plugin.java.JavaPlugin;

// Display-only samples, no ownership tags and no transfer into player inventory.
public final class GalleryQA extends JavaPlugin implements Listener {
    private Inventory gallery;
    private int index;
    public void onEnable() {
        if (!getDataFolder().toPath().toAbsolutePath().normalize().toString().replace('\\','/').endsWith("/m3_ke_gallery/server/plugins/GalleryQA")
                || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25719) throw new IllegalStateException();
        Bukkit.getPluginManager().registerEvents(this,this);
    }
    private void show(String id, String label, AssetDescriptor asset) {
        Material mat=PaperAssetResolver.resolveMaterial(asset,Material.AIR);
        if (!mat.isItem() || mat.isAir() || !mat.name().equalsIgnoreCase(asset.placeholderKey())) throw new IllegalArgumentException(id);
        ItemStack icon=new ItemStack(mat);
        icon.editMeta(m->m.displayName(Component.text(label)));
        gallery.setItem(index,icon);
        getLogger().info("KE "+index+++" "+id+" "+mat.name());
    }
    @EventHandler public void join(PlayerJoinEvent e) {
        var p=e.getPlayer();
        if(!p.getUniqueId().toString().equals("597b8668-c570-3381-8404-90fc22d4c220")) return;
        Bukkit.getScheduler().runTaskLater(this,()->{
            if(!p.isOnline() || gallery!=null || !p.getItemOnCursor().isEmpty() || p.getOpenInventory().getType()!=InventoryType.CRAFTING) return;
            var reg=((AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG")).getItemRegistry();
            gallery=Bukkit.createInventory(null,45,Component.text("QA - Vanilla / 45"));
            reg.getTemplates().values().forEach(t->show(t.templateId(),t.displayName(),t.asset()));
            reg.getMaterials().values().forEach(t->show(t.id(),t.displayName(),t.asset()));
            reg.getStonesByTier().values().forEach(t->show(t.id(),t.displayName(),t.asset()));
            reg.getRunes().values().forEach(t->show(t.id(),t.displayName(),t.asset()));
            if(index==45) p.openInventory(gallery);
        },160L);
    }
    @EventHandler(priority=EventPriority.HIGHEST) public void click(InventoryClickEvent e){
        if(e.getInventory().equals(gallery))e.setCancelled(true);
    }
    @EventHandler(priority=EventPriority.HIGHEST) public void drag(InventoryDragEvent e){
        if(e.getInventory().equals(gallery))e.setCancelled(true);
    }
}