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
    private final Predicate<ItemStack> disposable;
    SkillInventoryListener(Predicate<ItemStack> marked) { this(marked,marked); }
    SkillInventoryListener(Predicate<ItemStack> marked,Predicate<ItemStack> disposable) {
        this.marked=marked;
        this.disposable=disposable;
    }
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
    @EventHandler(priority=EventPriority.HIGHEST,ignoreCancelled=true)
    public void death(PlayerDeathEvent e) {
        if (e.isCancelled()) return;
        var drops=e.getDrops();
        clearDrops(drops);
        if (e.getKeepInventory() || drops.stream().noneMatch(marked)) return;
        var current=java.util.Arrays.asList(e.getEntity().getInventory().getContents());
        // An unmatched keep entry can trigger Paper addItem. Never synthesize a replacement.
        preserve(current,drops,e.getItemsToKeep(),s -> marked.test(s) && s.getAmount()==1
                && !s.containsEnchantment(org.bukkit.enchantments.Enchantment.VANISHING_CURSE),
                SkillInventoryListener::instance);
    }

    private static String instance(ItemStack stack) {
        if (!stack.hasItemMeta()) return null;
        var key=new org.bukkit.NamespacedKey("ashenrpg","item_instance_id");
        var data=stack.getItemMeta().getPersistentDataContainer();
        if (!data.has(key)) return null;
        var type=org.bukkit.persistence.PersistentDataType.STRING;
        if (!data.has(key,type)) return "";
        String raw=data.get(key,type);
        try {
            return raw!=null && java.util.UUID.fromString(raw).toString().equals(raw) ? raw : "";
        } catch (IllegalArgumentException invalid) { return ""; }
    }

    static <T> void preserve(java.util.List<T> current,java.util.List<T> drops,java.util.List<T> keep,
            Predicate<T> locked,java.util.function.Function<T,String> instance) {
        for (int i=drops.size()-1;i>=0;i--) {
            T item=drops.get(i);
            if (item==null || !locked.test(item)) continue;
            String id=instance.apply(item);
            if (id!=null && id.isEmpty()) continue;
            Predicate<T> same=x -> x!=null && (item.equals(x) || (id!=null && id.equals(instance.apply(x))));
            if (!current.contains(item) || current.stream().filter(same).count()!=1
                    || drops.stream().filter(same).count()!=1 || keep.stream().anyMatch(same)) continue;
            drops.remove(i);
            keep.add(item);
        }
    }
    void clearDrops(java.util.List<ItemStack> drops) { drops.removeIf(disposable); }
}
