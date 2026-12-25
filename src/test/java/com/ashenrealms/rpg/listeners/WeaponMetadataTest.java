package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.crafting.TransactionCoordinator.TxOutcome;
import com.ashenrealms.rpg.crafting.TransactionCoordinator.TxStatus;
import java.lang.reflect.Proxy;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.persistence.PersistentDataContainer;
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class WeaponMetadataTest {
    final UUID owner = UUID.randomUUID(), id = UUID.randomUUID();
    final WeaponCustody held = new WeaponCustody(owner,1,2,7,id,"wpn_vanguard_greatsword",0);
    final Map<String,Object> tags = new HashMap<>();
    final PersistentDataContainer pdc = (PersistentDataContainer) Proxy.newProxyInstance(
            getClass().getClassLoader(), new Class<?>[]{PersistentDataContainer.class}, (proxy,method,args) -> {
                var k = (NamespacedKey)args[0];
                assertEquals("ashenrpg",k.getNamespace());
                return switch (method.getName()) {
                    case "has" -> tags.containsKey(k.getKey());
                    case "get" -> tags.get(k.getKey());
                    case "set" -> { tags.put(k.getKey(),args[2]); yield null; }
                    default -> throw new AssertionError(method);
                };
            });

    @BeforeEach void setup() {
        tags.put("item_owner",owner.toString());
        tags.put("character_generation",1L);
        tags.put("item_instance_id",id.toString());
        tags.put("item_template_id",held.template());
        tags.put("item_revision",0);
        tags.put("other","unchanged");
    }

    private boolean coreWear(Material material) throws Exception {
        return PaperAssetResolver.coreDurability(pdc, ItemConfigLoader.loadFromPaths(
                Path.of("src/main/resources/config/items.yml"), Path.of("src/main/resources/config/runes.yml")), material);
    }

    @Test void coreWearPreservesFreshAndUpgradedStacks() throws Exception {
        assertTrue(coreWear(Material.IRON_SWORD));
        tags.put("item_revision",3);
        var before = Map.copyOf(tags);
        assertTrue(coreWear(Material.IRON_SWORD));
        assertEquals(before,tags);
    }

    @Test void coreWearCoversArmorByTemplateOnly() throws Exception {
        tags.put("item_template_id","armor_ashen_helmet");
        assertTrue(coreWear(Material.IRON_HELMET));
        assertFalse(coreWear(Material.IRON_SWORD));
        tags.put("item_template_id","missing");
        assertFalse(coreWear(Material.IRON_HELMET));
    }

    @Test void vanillaAndPartialTagsStayOutsideCoreWear() throws Exception {
        for (String key : List.of("item_owner","character_generation","item_instance_id","item_revision","item_template_id")) {
            Object old = tags.remove(key);
            assertFalse(coreWear(Material.IRON_SWORD),key);
            tags.put(key,old);
        }
        tags.clear();
        assertFalse(coreWear(Material.IRON_SWORD));
    }

    @Test void malformedAndSkillTagsAreNotEquipment() throws Exception {
        for (var entry : Map.<String,Object>of("item_owner","invalid","character_generation",0L,
                "item_instance_id","bad","item_revision",-1,"protected",1).entrySet()) {
            Object old = tags.put(entry.getKey(),entry.getValue());
            assertFalse(coreWear(Material.IRON_SWORD),entry.getKey());
            if (old==null) tags.remove(entry.getKey()); else tags.put(entry.getKey(),old);
        }
    }

    @Test void fallbackIsIdempotentRequiresDatabaseAndCannotWriteTags() throws Exception {
        var registry = ItemConfigLoader.loadFromPaths(Path.of("src/main/resources/config/items.yml"),
                Path.of("src/main/resources/config/runes.yml"));
        var row = ItemInstance.createNew(id, owner, registry.requireTemplate(held.template()), Rarity.COMMON).issuedFor(1);
        var model = new AtomicReference<>("ashen:weapon/vanguard_greatsword");
        var before = Map.copyOf(tags);
        Runnable reset = () -> model.set("minecraft:iron_sword");
        assertFalse(PaperAssetResolver.restoreVerified(pdc,held,row.withNextRevision(),registry,
                Material.IRON_SWORD,model.get(),reset));
        assertFalse(PaperAssetResolver.restoreVerified(pdc,held,row.withOwner(UUID.randomUUID()),registry,
                Material.IRON_SWORD,model.get(),reset));
        assertTrue(PaperAssetResolver.restoreVerified(pdc,held,row,registry,Material.IRON_SWORD,model.get(),reset));
        assertFalse(PaperAssetResolver.restoreVerified(pdc,held,row,registry,Material.IRON_SWORD,model.get(),reset));
        assertEquals(before,tags);
    }

    @Test void onlyOneRevisionMayAdvance() {
        var expected = new HashMap<>(tags);
        expected.put("item_revision",1);
        assertThrows(IllegalStateException.class, () -> PaperAssetResolver.compareAndSet(pdc,held,2));
        PaperAssetResolver.compareAndSet(pdc,held,1);
        assertThrows(IllegalStateException.class, () -> PaperAssetResolver.compareAndSet(pdc,held,1));
        assertEquals(expected,tags);
    }

    @Test void commitAmbiguityAndLateResultsFailClosed() {
        var tx = UUID.randomUUID();
        var failure = new TxOutcome(tx,TxStatus.DATABASE_ERROR,null,null,null,"unknown");
        var rollback = new TxOutcome(tx,TxStatus.ROLLED_BACK,null,null,null,"rollback");
        assertTrue(PaperWeapons.ambiguous(tx,failure,null));
        assertTrue(PaperWeapons.ambiguous(tx,null,new IllegalStateException()));
        assertTrue(PaperWeapons.ambiguous(UUID.randomUUID(),rollback,null));
        assertFalse(PaperWeapons.ambiguous(tx,rollback,null));
        assertEquals(0,tags.get("item_revision"));
    }

    @Test void rejectProxyOrChangedIdentity() {
        tags.put("protected",(byte)1);
        assertThrows(IllegalStateException.class, () -> PaperAssetResolver.compareAndSet(pdc,held,1));
        tags.remove("protected");
        tags.put("item_instance_id",UUID.randomUUID().toString());
        assertThrows(IllegalStateException.class, () -> PaperAssetResolver.compareAndSet(pdc,held,1));
        assertEquals(0,tags.get("item_revision"));
    }
}
