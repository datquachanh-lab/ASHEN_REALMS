package com.ashenrealms.rpg.listeners;

import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.block.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.inventory.*;
import org.bukkit.event.player.*;
import org.bukkit.inventory.*;
import java.util.function.Predicate;

/** Protect both ends of a transfer. GUI raw slots must be translated via their owning inventory. */
final class SkillInventoryListener implements Listener {
    private final Predicate<ItemStack> marked;
    SkillInventoryListener(Predicate<ItemStack> marked) { this.marked=marked; }
    static boolean reserved(boolean playerInventory,int local) { return playerInventory && local>=0 && local<7; }
    @EventHandler(ignoreCancelled=true) public void click(InventoryClickEvent e) {
        if (!(e.getWhoClicked() instanceof Player p)) return;
        var bag=p.getInventory();
        int button=e.getHotbarButton();
        boolean number=e.getClick()==ClickType.NUMBER_KEY && button>=0 && button<9;
        boolean offhand=e.getClick()==ClickType.SWAP_OFFHAND;
        boolean toReserved=reserved(e.getClickedInventory() instanceof PlayerInventory,e.getSlot());
        if (clickBlocked(e.getClick(),button,toReserved,e.getCursor()!=null && !e.getCursor().getType().isAir(),
                marked.test(e.getCurrentItem()),marked.test(e.getCursor()),number && marked.test(bag.getItem(button)),
                offhand && marked.test(bag.getItemInOffHand()))) e.setCancelled(true);
    }
    static boolean clickBlocked(ClickType click,int button,boolean reserved,boolean carrying,boolean sourceMarked,
            boolean cursorMarked,boolean hotkeyMarked,boolean offhandMarked) {
        boolean number=click==ClickType.NUMBER_KEY && button>=0 && button<9;
        boolean swap=click==ClickType.SWAP_OFFHAND;
        return sourceMarked || cursorMarked || (reserved && (carrying || number || swap))
                || (number && (button<7 || hotkeyMarked)) || (swap && offhandMarked);
    }
    @EventHandler(ignoreCancelled=true) public void drag(InventoryDragEvent e) {
        if (marked.test(e.getOldCursor()) || e.getNewItems().values().stream().anyMatch(marked)
                || e.getRawSlots().stream().anyMatch(raw -> reserved(e.getView().getInventory(raw) instanceof PlayerInventory,
                        e.getView().convertSlot(raw)) || marked.test(e.getView().getItem(raw)))) e.setCancelled(true);
    }
    @EventHandler(ignoreCancelled=true) public void drop(PlayerDropItemEvent e) {
        if (marked.test(e.getItemDrop().getItemStack())) e.setCancelled(true);
    }
    @EventHandler(ignoreCancelled=true) public void move(InventoryMoveItemEvent e) { if(marked.test(e.getItem())) e.setCancelled(true); }
    @EventHandler(ignoreCancelled=true) public void hopper(InventoryPickupItemEvent e) { if(marked.test(e.getItem().getItemStack())) e.setCancelled(true); }
    @EventHandler(ignoreCancelled=true) public void pickup(EntityPickupItemEvent e) {
        if(marked.test(e.getItem().getItemStack())) e.setCancelled(true);
    }
    @EventHandler(ignoreCancelled=true) public void frame(PlayerInteractEntityEvent e) { protectDisplay(e); }
    @EventHandler(ignoreCancelled=true) public void display(PlayerInteractAtEntityEvent e) { protectDisplay(e); }
    static boolean displayBlocked(boolean display,boolean marked) { return display && marked; }
    private void protectDisplay(PlayerInteractEntityEvent e) {
        if (displayBlocked(e.getRightClicked() instanceof ItemFrame || e.getRightClicked() instanceof ArmorStand,
                marked.test(e.getPlayer().getInventory().getItem(e.getHand())))) e.setCancelled(true);
    }
    @EventHandler(ignoreCancelled=true) public void stand(PlayerArmorStandManipulateEvent e) {
        if(marked.test(e.getPlayerItem()) || marked.test(e.getArmorStandItem())) e.setCancelled(true);
    }
    @EventHandler(ignoreCancelled=true) public void block(BlockBreakEvent e) {
        if(marked.test(e.getPlayer().getInventory().getItemInMainHand())) e.setCancelled(true);
    }
    @EventHandler(ignoreCancelled=true) public void place(BlockPlaceEvent e) { if(marked.test(e.getItemInHand())) e.setCancelled(true); }
    @EventHandler public void craft(PrepareItemCraftEvent e) {
        if(java.util.Arrays.stream(e.getInventory().getMatrix()).anyMatch(marked)) e.getInventory().setResult(null);
    }
    @EventHandler public void anvil(PrepareAnvilEvent e) {
        if(marked.test(e.getInventory().getItem(0)) || marked.test(e.getInventory().getItem(1))) e.setResult(null);
    }
    @EventHandler public void smith(PrepareSmithingEvent e) {
        for(int i=0;i<3;i++) if(marked.test(e.getInventory().getItem(i))) {e.setResult(null);return;}
    }
    @EventHandler(priority=EventPriority.HIGHEST) public void death(PlayerDeathEvent e) { clearDrops(e.getDrops()); }
    void clearDrops(java.util.List<ItemStack> drops) { drops.removeIf(marked); }
}
