package com.ashenrealms.rpg.listeners;

import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.inventory.*;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.*;
import org.bukkit.plugin.Plugin;
import java.util.*;
import net.kyori.adventure.text.Component;

final class PaperHotbar {
    private final String namespace;
    private final NamespacedKey protectedKey,slot,skill,owner,icon,issuance;
    PaperHotbar(Plugin plugin) { this(plugin.getName().toLowerCase(Locale.ROOT)); }
    PaperHotbar(String namespace) {
        this.namespace=namespace;
        protectedKey=new NamespacedKey(namespace,"protected");slot=new NamespacedKey(namespace,"hotbar_slot");
        skill=new NamespacedKey(namespace,"skill_id");owner=new NamespacedKey(namespace,"owner_uuid");
        icon=new NamespacedKey(namespace,"skill_icon");issuance=new NamespacedKey(namespace,"issuance");
    }
    NamespacedKey cooldownGroup(String skillId) {
        return new NamespacedKey(namespace,"skill_"+skillId);
    }
    String skillIdOf(ItemStack stack) {
        if(!marked(stack))return "";
        String id=typed(stack.getItemMeta().getPersistentDataContainer(),skill,PersistentDataType.STRING);
        return id==null?"":id;
    }
    private static <P,C> C typed(PersistentDataContainer data, NamespacedKey key, PersistentDataType<P,C> type) {
        return data.has(key,type) ? data.get(key,type) : null;
    }
    boolean marked(ItemStack stack) {
        return stack!=null && !stack.getType().isAir() && stack.hasItemMeta()
                && Objects.equals(typed(stack.getItemMeta().getPersistentDataContainer(),protectedKey,PersistentDataType.BYTE),(byte)1);
    }
    private boolean generated(ItemStack stack) {
        if(!marked(stack))return false;
        var data=stack.getItemMeta().getPersistentDataContainer();
        String issued=typed(data,issuance,PersistentDataType.STRING);
        Integer index=typed(data,slot,PersistentDataType.INTEGER);
        return issued!=null && index!=null && index>=0 && index<7 && data.has(owner,PersistentDataType.STRING)
                && data.has(skill,PersistentDataType.STRING);
    }
    private Material material(SkillHotbar.Binding b) {
        if (!b.weapon()) return Material.AMETHYST_SHARD;
        return switch(b.skill()) {
            case "tutorial_blade" -> Material.WOODEN_SWORD; case "basic_ranger" -> Material.BOW;
            case "basic_warden","basic_arcanist" -> Material.BLAZE_ROD; default -> Material.IRON_SWORD;
        };
    }
    boolean matches(ItemStack stack,SkillHotbar.Binding b) {
        if (b==null || !marked(stack) || stack.getAmount()!=1 || stack.getType()!=material(b)) return false;
        return authentic(stack.getItemMeta().getPersistentDataContainer(),b);
    }
    boolean authentic(PersistentDataContainer data,SkillHotbar.Binding b) {
        return b!=null && Objects.equals(typed(data,protectedKey,PersistentDataType.BYTE),(byte)1)
                && Objects.equals(typed(data,slot,PersistentDataType.INTEGER),b.index())
                && Objects.equals(typed(data,owner,PersistentDataType.STRING),b.owner().toString())
                && Objects.equals(typed(data,issuance,PersistentDataType.STRING),b.issuance().toString())
                && Objects.equals(typed(data,skill,PersistentDataType.STRING),b.skill())
                && (b.weapon()?!data.has(icon):Objects.equals(typed(data,icon,PersistentDataType.BYTE),(byte)1));
    }
    ItemStack create(SkillHotbar.Binding b) {
        var stack=new ItemStack(material(b));
        ItemMeta meta=stack.getItemMeta();var data=meta.getPersistentDataContainer();
        stamp(data,b);
        var useCd=meta.getUseCooldown();
        useCd.setCooldownGroup(cooldownGroup(b.skill()));
        useCd.setCooldownSeconds(1.0f);
        meta.setUseCooldown(useCd);
        meta.displayName(Component.text(b.skill().replace('_',' ')));meta.setUnbreakable(true);stack.setItemMeta(meta);
        return stack;
    }
    static int nanosToTicks(long remainingNanos) {
        return remainingNanos<=0?0:(int)Math.max(1L,(remainingNanos+49_999_999L)/50_000_000L);
    }
    void syncCooldowns(Player player,List<SkillHotbar.Binding> bindings,java.util.function.Function<SkillHotbar.Binding,Long> remainingNanosLookup) {
        if(player==null || bindings==null)return;
        var inv=player.getInventory();
        syncCooldowns(bindings,inv::getItem,this::matches,player::getCooldown,player::setCooldown,remainingNanosLookup);
    }
    static <I> void syncCooldowns(
            List<SkillHotbar.Binding> bindings,
            java.util.function.IntFunction<I> itemAt,
            java.util.function.BiPredicate<I,SkillHotbar.Binding> matcher,
            java.util.function.ToIntFunction<I> currentTicks,
            java.util.function.ObjIntConsumer<I> applyTicks,
            java.util.function.Function<SkillHotbar.Binding,Long> remainingNanosLookup
    ) {
        for(SkillHotbar.Binding b:bindings) {
            if(b==null)continue;
            I stack=itemAt.apply(b.index());
            if(!matcher.test(stack,b))continue;
            int ticks=nanosToTicks(remainingNanosLookup.apply(b));
            if(currentTicks.applyAsInt(stack)!=ticks) applyTicks.accept(stack,ticks);
        }
    }
    void stamp(PersistentDataContainer data,SkillHotbar.Binding b) {
        data.set(protectedKey,PersistentDataType.BYTE,(byte)1);
        if (!b.weapon()) data.set(icon,PersistentDataType.BYTE,(byte)1);
        data.set(slot,PersistentDataType.INTEGER,b.index());data.set(owner,PersistentDataType.STRING,b.owner().toString());
        data.set(skill,PersistentDataType.STRING,b.skill());data.set(issuance,PersistentDataType.STRING,b.issuance().toString());
    }
    void clean(Player player,int start) {
        var inv=player.getInventory();
        for(int i=start;i<inv.getSize();i++) if(generated(inv.getItem(i))) inv.setItem(i,null);
        if(generated(player.getItemOnCursor())) player.setItemOnCursor(null);
    }
    boolean sync(Player player,List<SkillHotbar.Binding> bindings) {
        clean(player,7);var inv=player.getInventory();
        return SkillHotbar.sync(new SkillHotbar.Bag<ItemStack>() {
            public ItemStack item(int i) { var s=inv.getItem(i);return s==null || s.getType().isAir()?null:s; }
            public void set(int i,ItemStack s) { inv.setItem(i,s); }
            public boolean marked(ItemStack s) { return generated(s); }
            public boolean matches(ItemStack s,SkillHotbar.Binding b) { return PaperHotbar.this.matches(s,b); }
            public ItemStack icon(SkillHotbar.Binding b) { return create(b); }
            public boolean drop(ItemStack s) {
                Item dropped=player.getWorld().dropItem(player.getLocation(),s.clone(),e->e.setOwner(player.getUniqueId()));
                return dropped.isValid();
            }
        },bindings);
    }
}
