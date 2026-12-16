package qa;

import com.ashenrealms.rpg.AshenRPG;
import org.bukkit.NamespacedKey;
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
    private int page;
    private static final String[] RACES={"human","high_elf","dwarf","drakari","beastfolk","umbrakin","seraphim"};
    private static final String[] IDS={"vanguard_greatsword","vanguard_longsword","vanguard_warhammer","arcanist_staff","arcanist_grimoire","arcanist_wand","ranger_longbow","ranger_crossbow","ranger_twin_daggers","warden_tower_mace","warden_halberd","warden_runic_blade"};
    public void onEnable() {
        if (!getDataFolder().toPath().toAbsolutePath().normalize().toString().replace('\\','/').endsWith("/m3_ki_atelier/server/plugins/GalleryQA")
                || !Bukkit.getIp().equals("127.0.0.1") || Bukkit.getPort()!=25719) throw new IllegalStateException();
        Bukkit.getPluginManager().registerEvents(this,this);
    }
    private void display(){
        var reg=((AshenRPG)Bukkit.getPluginManager().getPlugin("AshenRPG")).getItemRegistry();
        String race=RACES[page/2];
        for(int row=0;row<6;row++){
            String id=IDS[6*(page%2)+row];
            var t=reg.getTemplates().get("wpn_"+id);
            var mat=PaperAssetResolver.resolveMaterial(t.asset(),Material.AIR);
            for(int tier=1;tier<=7;tier++){
                String key="ashen:atelier/"+race+"_"+id+"_t"+tier;
                String name=race+" / "+t.displayName()+" [T"+tier+"]";
                ItemStack icon=new ItemStack(mat);
                icon.editMeta(m->{m.setItemModel(NamespacedKey.fromString(key));m.displayName(Component.text(name));});
                int slot=9*row+tier;
                gallery.setItem(slot,icon);
                getLogger().info("KH "+page+" "+slot+" "+gallery.getItem(slot).getItemMeta().getItemModel());
            }
        }
        var next=new ItemStack(Material.ARROW,page+1);
        next.editMeta(m->m.displayName(Component.text(race+" / "+(page+1)+" of 14")));
        gallery.setItem(53,next);
    }
    @EventHandler public void join(PlayerJoinEvent e) {
        var p=e.getPlayer();
        if(!p.getUniqueId().toString().equals("597b8668-c570-3381-8404-90fc22d4c220")) return;
        Bukkit.getScheduler().runTaskLater(this,()->{
            if(!p.isOnline() || gallery!=null || !p.getItemOnCursor().isEmpty() || p.getOpenInventory().getType()!=InventoryType.CRAFTING) return;
            gallery=Bukkit.createInventory(null,54,Component.text("Atelier II     T1 - T7"));
            display();
            p.openInventory(gallery);
        },160L);
    }
    @EventHandler(priority=EventPriority.HIGHEST) public void click(InventoryClickEvent e){
        if(!e.getInventory().equals(gallery))return;
        e.setCancelled(true);
        if(e.getRawSlot()==53 && e.getClick()==ClickType.LEFT && page<13){
            page++;
            display();
        }
    }
    @EventHandler(priority=EventPriority.HIGHEST) public void drag(InventoryDragEvent e){
        if(e.getInventory().equals(gallery))e.setCancelled(true);
    }
}