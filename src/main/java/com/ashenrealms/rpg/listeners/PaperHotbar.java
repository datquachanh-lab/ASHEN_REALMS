package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.items.AssetDescriptor;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.inventory.*;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.persistence.*;
import org.bukkit.plugin.Plugin;
import java.util.*;
import net.kyori.adventure.text.Component;

final class PaperHotbar {
    record WeaponProjection(UUID instanceId, String templateId, int revision, AssetDescriptor asset) {
        WeaponProjection {
            Objects.requireNonNull(instanceId, "instanceId must not be null");
            if (templateId == null || templateId.isBlank()) {
                throw new IllegalArgumentException("templateId must not be blank");
            }
            if (revision < 0) {
                throw new IllegalArgumentException("revision must be >= 0, got: " + revision);
            }
        }
    }

    private final String namespace;
    private final NamespacedKey protectedKey,slot,skill,owner,icon,issuance;
    private final NamespacedKey itemInstanceId,itemTemplateId,itemRevision;
    private java.util.function.ToLongFunction<UUID> generation;
    private final NamespacedKey lifeKey, physicalOwner;
    PaperHotbar(Plugin plugin) {
        this(plugin.getName().toLowerCase(Locale.ROOT));
        if (plugin instanceof com.ashenrealms.rpg.AshenRPG core)
            generation = id -> core.getCharacterManager().generation(id);
    }
    PaperHotbar(String namespace) {
        this.namespace=namespace;
        lifeKey=new NamespacedKey(namespace,"character_generation");
        physicalOwner=new NamespacedKey(namespace,"item_owner");
        protectedKey=new NamespacedKey(namespace,"protected");slot=new NamespacedKey(namespace,"hotbar_slot");
        skill=new NamespacedKey(namespace,"skill_id");owner=new NamespacedKey(namespace,"owner_uuid");
        icon=new NamespacedKey(namespace,"skill_icon");issuance=new NamespacedKey(namespace,"issuance");
        itemInstanceId=new NamespacedKey(namespace,"item_instance_id");
        itemTemplateId=new NamespacedKey(namespace,"item_template_id");
        itemRevision=new NamespacedKey(namespace,"item_revision");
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
    // A protection bit restricts use. Only a complete disposable icon may be destroyed.
    boolean generated(ItemStack stack) {
        return marked(stack) && stack.getAmount()==1 && disposable(stack.getItemMeta().getPersistentDataContainer());
    }
    boolean disposable(PersistentDataContainer data) {
        if (data.has(physicalOwner) || data.has(itemInstanceId) || data.has(itemTemplateId) || data.has(itemRevision)
                || !Objects.equals(typed(data,protectedKey,PersistentDataType.BYTE),(byte)1)) return false;
        Integer index=typed(data,slot,PersistentDataType.INTEGER);
        String name=typed(data,skill,PersistentDataType.STRING);
        if (index==null || index<0 || index>=7 || name==null || name.isBlank()) return false;
        // Retired issuances still need cleanup. This is not authorization to cast.
        return canonical(typed(data,owner,PersistentDataType.STRING))
                && canonical(typed(data,issuance,PersistentDataType.STRING))
                && (index==0 ? !data.has(icon) : Objects.equals(typed(data,icon,PersistentDataType.BYTE),(byte)1));
    }
    private static boolean canonical(String id) {
        if (id==null) return false;
        try { return UUID.fromString(id).toString().equals(id); }
        catch (IllegalArgumentException invalid) { return false; }
    }
    private Material material(SkillHotbar.Binding b) {
        if (!b.weapon()) return Material.AMETHYST_SHARD;
        return switch(b.skill()) {
            case "tutorial_blade" -> Material.WOODEN_SWORD; case "basic_ranger" -> Material.BOW;
            case "basic_warden","basic_arcanist" -> Material.BLAZE_ROD; default -> Material.IRON_SWORD;
        };
    }
    private Material material(SkillHotbar.Binding b, WeaponProjection weapon) {
        Material base = material(b);
        if (!b.weapon() || weapon == null) {
            return base;
        }
        return PaperAssetResolver.resolveMaterial(weapon.asset(), base);
    }
    boolean matches(ItemStack stack,SkillHotbar.Binding b) {
        return matches(stack, b, null);
    }
    boolean matches(ItemStack stack,SkillHotbar.Binding b, WeaponProjection weapon) {
        WeaponProjection effective = (b != null && b.weapon()) ? weapon : null;
        if (b==null || !marked(stack) || stack.getAmount()!=1 || stack.getType()!=material(b, effective)) return false;
        return authentic(stack.getItemMeta().getPersistentDataContainer(),b, effective);
    }
    boolean authentic(PersistentDataContainer data,SkillHotbar.Binding b) {
        return authentic(data, b, null);
    }
    boolean authentic(PersistentDataContainer data,SkillHotbar.Binding b, WeaponProjection expectedWeapon) {
        boolean baseValid = b!=null && !data.has(physicalOwner) && Objects.equals(typed(data,protectedKey,PersistentDataType.BYTE),(byte)1)
                && Objects.equals(typed(data,slot,PersistentDataType.INTEGER),b.index())
                && Objects.equals(typed(data,owner,PersistentDataType.STRING),b.owner().toString())
                && Objects.equals(typed(data,issuance,PersistentDataType.STRING),b.issuance().toString())
                && Objects.equals(typed(data,skill,PersistentDataType.STRING),b.skill())
                && (b.weapon()?!data.has(icon):Objects.equals(typed(data,icon,PersistentDataType.BYTE),(byte)1));
        if (baseValid && generation!=null) {
            long life=generation.applyAsLong(b.owner());
            if (life<=0 || b.generation()!=life || !Objects.equals(typed(data,lifeKey,PersistentDataType.LONG),life)) return false;
        }
        if (!baseValid) {
            return false;
        }
        if (b.weapon() && expectedWeapon != null) {
            return Objects.equals(typed(data, itemInstanceId, PersistentDataType.STRING), expectedWeapon.instanceId().toString())
                    && Objects.equals(typed(data, itemTemplateId, PersistentDataType.STRING), expectedWeapon.templateId())
                    && Objects.equals(typed(data, itemRevision, PersistentDataType.INTEGER), expectedWeapon.revision());
        }
        return !data.has(itemInstanceId) && !data.has(itemTemplateId) && !data.has(itemRevision);
    }
    // Cosmetic only. Do not use these keys to validate a binding or resolve a cast.
    static NamespacedKey skillModel(SkillHotbar.Binding binding) {
        if (binding.weapon()) return null;
        return NamespacedKey.minecraft(switch (binding.skill()) {
            case "shield_bash" -> "sentry_armor_trim_smithing_template";
            case "heavy_strike" -> "iron_axe";
            case "iron_wall" -> "iron_ingot";
            case "counter_stance" -> "golden_sword";
            case "unbreakable" -> "totem_of_undying";
            case "arcane_bolt" -> "echo_shard";
            case "flame_burst" -> "blaze_powder";
            case "frost_nova" -> "snowball";
            case "arcane_shield" -> "ender_pearl";
            case "meteor_fall" -> "fire_charge";
            case "precise_shot" -> "spectral_arrow";
            case "rapid_volley" -> "wind_charge";
            case "hunter_trap" -> "tripwire_hook";
            case "shadow_step" -> "rabbit_hide";
            case "rain_of_arrows" -> "firework_rocket";
            case "healing_light" -> "glowstone_dust";
            case "sacred_shield" -> "gold_ingot";
            case "purifying_wave" -> "prismarine_shard";
            case "guardian_bond" -> "chain";
            case "divine_sanctuary" -> "nether_star";
            case "human_resolve" -> "golden_apple";
            case "elven_focus" -> "emerald";
            case "mountain_stance" -> "brick";
            case "dragon_roar" -> "dragon_breath";
            case "predator_instinct" -> "rabbit_foot";
            case "veil_of_shadow" -> "phantom_membrane";
            case "celestial_blessing" -> "feather";
            default -> "amethyst_shard";
        });
    }

    static String skillLabel(SkillHotbar.Binding binding) {
        StringBuilder label = new StringBuilder().append(binding.index() + 1).append(" • ");
        for (String word : binding.skill().split("_")) {
            if (word.isEmpty()) continue;
            label.append(Character.toUpperCase(word.charAt(0))).append(word.substring(1)).append(' ');
        }
        return label.toString().stripTrailing();
    }

    ItemStack create(SkillHotbar.Binding b) {
        return create(b, null);
    }
    ItemStack create(SkillHotbar.Binding b, WeaponProjection weapon) {
        WeaponProjection effective = b.weapon() ? weapon : null;
        var stack=new ItemStack(material(b, effective));
        ItemMeta meta=stack.getItemMeta();var data=meta.getPersistentDataContainer();
        stamp(data,b,effective);
        var useCd=meta.getUseCooldown();
        useCd.setCooldownGroup(cooldownGroup(b.skill()));
        useCd.setCooldownSeconds(1.0f);
        meta.setUseCooldown(useCd);
        if (b.weapon()) {
            meta.displayName(Component.text(b.skill().replace('_', ' ')));
        } else {
            meta.setItemModel(skillModel(b));
            meta.displayName(Component.text(skillLabel(b)).decoration(
                    net.kyori.adventure.text.format.TextDecoration.ITALIC, false));
        }
        meta.setUnbreakable(true);
        stack.setItemMeta(meta);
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
        stamp(data, b, null);
    }
    void stamp(PersistentDataContainer data,SkillHotbar.Binding b, WeaponProjection weapon) {
        if (generation!=null) {
            if (b.generation()<=0 || generation.applyAsLong(b.owner())!=b.generation())
                throw new IllegalStateException("Stale hotbar binding");
            data.set(lifeKey,PersistentDataType.LONG,b.generation());
        }
        data.set(protectedKey,PersistentDataType.BYTE,(byte)1);
        if (!b.weapon()) data.set(icon,PersistentDataType.BYTE,(byte)1);
        data.set(slot,PersistentDataType.INTEGER,b.index());data.set(owner,PersistentDataType.STRING,b.owner().toString());
        data.set(skill,PersistentDataType.STRING,b.skill());data.set(issuance,PersistentDataType.STRING,b.issuance().toString());
        if (b.weapon() && weapon != null) {
            data.set(itemInstanceId, PersistentDataType.STRING, weapon.instanceId().toString());
            data.set(itemTemplateId, PersistentDataType.STRING, weapon.templateId());
            data.set(itemRevision, PersistentDataType.INTEGER, weapon.revision());
        }
    }
    void clean(Player player,int start) {
        var inv=player.getInventory();
        for(int i=start;i<inv.getSize();i++) if(generated(inv.getItem(i))) inv.setItem(i,null);
        if(generated(player.getItemOnCursor())) player.setItemOnCursor(null);
    }
    boolean sync(Player player,List<SkillHotbar.Binding> bindings) {
        return sync(player, bindings, null);
    }
    boolean sync(Player player,List<SkillHotbar.Binding> bindings, WeaponProjection weapon) {
        if (generation!=null) {
            UUID id=player.getUniqueId();
            long current=generation.applyAsLong(id);
            if (current<=0 || bindings.stream().anyMatch(b->b!=null &&
                    (!id.equals(b.owner()) || b.generation()!=current))) return false;
        }
        clean(player,7);var inv=player.getInventory();
        return SkillHotbar.sync(new SkillHotbar.Bag<ItemStack>() {
            @Override public boolean carrying() {
                ItemStack cursor = player.getItemOnCursor();
                return cursor != null && !cursor.getType().isAir();
            }
            public ItemStack item(int i) { var s=inv.getItem(i);return s==null || s.getType().isAir()?null:s; }
            public void set(int i,ItemStack s) { inv.setItem(i,s); }
            public boolean marked(ItemStack s) { return generated(s); }
            public boolean matches(ItemStack s,SkillHotbar.Binding b) { return PaperHotbar.this.matches(s,b,weapon); }
            public ItemStack icon(SkillHotbar.Binding b) { return create(b,weapon); }
        },bindings);
    }
}
