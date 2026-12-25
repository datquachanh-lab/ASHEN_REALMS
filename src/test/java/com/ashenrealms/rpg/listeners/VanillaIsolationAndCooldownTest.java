package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.hud.HudPlayerSnapshot;
import com.ashenrealms.rpg.hud.HudSnapshotCollector;
import com.ashenrealms.rpg.resources.ResourceType;
import com.ashenrealms.rpg.skills.PaperBridgeHarness;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.World;
import org.bukkit.attribute.AttributeInstance;
import org.bukkit.entity.Player;
import org.bukkit.event.entity.EntityRegainHealthEvent;
import org.bukkit.event.entity.EntityResurrectEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.persistence.PersistentDataContainer;
import org.junit.jupiter.api.Test;

import java.lang.reflect.Proxy;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

class VanillaIsolationAndCooldownTest extends PaperBridgeHarness {

    @Test
    void vanillaRegainTotemAndGoldenAppleAreCancelledInManagedWorldOnly() {
        UUID worldId = caster.world();
        var worldName = new String[]{"floor_01_valthera"};
        World world = (World) Proxy.newProxyInstance(getClass().getClassLoader(), new Class[]{World.class}, (p, m, args) -> switch (m.getName()) {
            case "getUID" -> worldId;
            case "getName" -> worldName[0];
            default -> throw new AssertionError(m);
        });
        AttributeInstance maxAttr = (AttributeInstance) Proxy.newProxyInstance(getClass().getClassLoader(), new Class[]{AttributeInstance.class}, (p, m, args) -> switch (m.getName()) {
            case "getBaseValue", "getValue" -> 20.0;
            case "setBaseValue" -> null;
            default -> throw new AssertionError(m);
        });
        Player player = (Player) Proxy.newProxyInstance(getClass().getClassLoader(), new Class[]{Player.class}, (p, m, args) -> switch (m.getName()) {
            case "getUniqueId" -> caster.id();
            case "isOnline" -> true;
            case "isDead" -> false;
            case "getWorld" -> world;
            case "getHealth" -> 20.0;
            case "setHealth", "setAbsorptionAmount", "setHealthScale", "setHealthScaled" -> null;
            case "getAbsorptionAmount" -> 0.0;
            case "getHealthScale" -> 20.0;
            case "isHealthScaled" -> true;
            default -> throw new AssertionError(m);
        });

        VanillaHealthBridge bridge = new VanillaHealthBridge(w -> PaperCombat.managedWorld(w.getName(), List.of()), id -> player, p -> maxAttr);
        bridge.setBridgeReady(caster, true);

        var regain = new EntityRegainHealthEvent(player, 2.0, EntityRegainHealthEvent.RegainReason.SATIATED);
        bridge.onRegainHealth(regain);
        assertTrue(regain.isCancelled());

        var resurrect = new EntityResurrectEvent(player, EquipmentSlot.OFF_HAND);
        bridge.onResurrect(resurrect);
        assertTrue(resurrect.isCancelled());

        assertTrue(bridge.shouldCancelGoldenApple(player, Material.GOLDEN_APPLE));
        assertTrue(bridge.shouldCancelGoldenApple(player, Material.ENCHANTED_GOLDEN_APPLE));
        assertFalse(bridge.shouldCancelGoldenApple(player, Material.APPLE));

        // Outside managed RPG world -> Vanilla events pass through untouched
        worldName[0] = "world";
        var outsideRegain = new EntityRegainHealthEvent(player, 2.0, EntityRegainHealthEvent.RegainReason.SATIATED);
        bridge.onRegainHealth(outsideRegain);
        assertFalse(outsideRegain.isCancelled());
        assertFalse(bridge.shouldCancelGoldenApple(player, Material.GOLDEN_APPLE));
    }

    @Test
    void pendingDeathAndZeroHpAliveJoinGateHealthWrites() {
        var writes = new int[]{0};
        World world = (World) Proxy.newProxyInstance(getClass().getClassLoader(), new Class[]{World.class}, (p, m, args) -> switch (m.getName()) {
            case "getUID" -> caster.world();
            case "getName" -> "floor_01_valthera";
            default -> throw new AssertionError(m);
        });
        AttributeInstance maxAttr = (AttributeInstance) Proxy.newProxyInstance(getClass().getClassLoader(), new Class[]{AttributeInstance.class}, (p, m, args) -> switch (m.getName()) {
            case "getBaseValue", "getValue" -> 20.0;
            case "setBaseValue" -> null;
            default -> throw new AssertionError(m);
        });
        Player player = (Player) Proxy.newProxyInstance(getClass().getClassLoader(), new Class[]{Player.class}, (p, m, args) -> switch (m.getName()) {
            case "getUniqueId" -> caster.id();
            case "isOnline" -> true;
            case "isDead" -> false;
            case "getWorld" -> world;
            case "getHealth" -> 10.0;
            case "setHealth" -> {
                writes[0]++;
                yield null;
            }
            case "getAbsorptionAmount" -> 0.0;
            case "setAbsorptionAmount", "setHealthScale", "setHealthScaled" -> null;
            case "getHealthScale" -> 20.0;
            case "isHealthScaled" -> true;
            default -> throw new AssertionError(m);
        });

        VanillaHealthBridge bridge = new VanillaHealthBridge(w -> PaperCombat.managedWorld(w.getName(), List.of()), id -> player, p -> maxAttr);
        HudSnapshotCollector collector = new HudSnapshotCollector(pools, combatLife, skills);

        // Before bridgeReady=true (e.g. 0 HP aliveJoin before Sanctuary restore) -> 0 writes
        HudPlayerSnapshot beforeReady = collector.collect(caster, true, "", 0, 0).orElseThrow();
        bridge.sync(player, beforeReady);
        assertEquals(0, writes[0]);

        // After restore completes -> bridgeReady=true -> writes normalized health
        bridge.setBridgeReady(caster, true);
        bridge.sync(player, beforeReady);
        assertEquals(1, writes[0]);

        // Lethal claim / DEATH_PENDING -> 0 positive writes
        long deathId = combatLife.claim(caster.session());
        assertTrue(deathId > 0);
        HudPlayerSnapshot pending = collector.collect(caster, true, "", 0, 0).orElseThrow();
        assertTrue(pending.combat().deathPending());
        bridge.sync(player, pending);
        assertEquals(1, writes[0], "Must never write positive health during DEATH_PENDING");

        // Respawned new generation -> re-opens cleanly
        combatLife.settle(caster.session(), deathId, true);
        assertTrue(combatLife.recover(caster.session(), () -> {}));
        Life next = new Life(caster.session(), caster.generation() + 1, caster.world());
        renew(caster, next);
        bridge.setBridgeReady(next, true);
        pools.restore(next.id(), ResourceType.HP, 100);
        HudPlayerSnapshot respawned = collector.collect(next, true, "", 0, 0).orElseThrow();
        bridge.sync(player, respawned);
        assertEquals(2, writes[0]);
    }

    @Test
    void sharedMaterialIconsKeepIndependentCooldownGroupsAndSyncDeadlines() {
        PaperHotbar hotbar = new PaperHotbar("ashenrpg");
        assertEquals(new NamespacedKey("ashenrpg", "skill_shield_bash"), hotbar.cooldownGroup("shield_bash"));
        assertEquals(new NamespacedKey("ashenrpg", "skill_iron_wall"), hotbar.cooldownGroup("iron_wall"));
        assertNotEquals(hotbar.cooldownGroup("shield_bash"), hotbar.cooldownGroup("iron_wall"));

        var b1 = new SkillHotbar.Binding(caster.id(), 1, "shield_bash", UUID.randomUUID());
        var b2 = new SkillHotbar.Binding(caster.id(), 2, "iron_wall", b1.issuance());

        FakeIconHolder slot1 = fakeSkillItem(b1, hotbar);
        FakeIconHolder slot2 = fakeSkillItem(b2, hotbar);
        Map<Integer, FakeIconHolder> slots = Map.of(1, slot1, 2, slot2);
        Map<NamespacedKey, Integer> groupTicks = new HashMap<>();

        // Dodge cancel 1.5s -> 30 ticks on shield_bash only; iron_wall stays 0
        PaperHotbar.syncCooldowns(
                List.of(b1, b2),
                slots::get,
                (icon, binding) -> icon != null && hotbar.authentic(icon.pdc(), binding),
                icon -> groupTicks.getOrDefault(icon.group(), 0),
                (icon, ticks) -> groupTicks.put(icon.group(), ticks),
                b -> b.skill().equals("shield_bash") ? 1_500_000_000L : 0L
        );
        assertEquals(30, groupTicks.get(hotbar.cooldownGroup("shield_bash")));
        assertEquals(0, groupTicks.getOrDefault(hotbar.cooldownGroup("iron_wall"), 0));

        // Stagger fizzle 2.0s -> 40 ticks on iron_wall; shield_bash expired -> 0; null slot in plan is safely skipped
        List<SkillHotbar.Binding> withNullSlot = new java.util.ArrayList<>();
        withNullSlot.add(null);
        withNullSlot.add(b1);
        withNullSlot.add(b2);
        PaperHotbar.syncCooldowns(
                withNullSlot,
                slots::get,
                (icon, binding) -> icon != null && hotbar.authentic(icon.pdc(), binding),
                icon -> groupTicks.getOrDefault(icon.group(), 0),
                (icon, ticks) -> groupTicks.put(icon.group(), ticks),
                b -> b.skill().equals("iron_wall") ? 2_000_000_000L : 0L
        );
        assertEquals(0, groupTicks.get(hotbar.cooldownGroup("shield_bash")));
        assertEquals(40, groupTicks.get(hotbar.cooldownGroup("iron_wall")));
    }

    private record FakeIconHolder(PersistentDataContainer pdc, NamespacedKey group) {}

    private FakeIconHolder fakeSkillItem(SkillHotbar.Binding binding, PaperHotbar hotbar) {
        Map<NamespacedKey, Object> pdcValues = new HashMap<>();
        PersistentDataContainer pdc = (PersistentDataContainer) Proxy.newProxyInstance(getClass().getClassLoader(), new Class[]{PersistentDataContainer.class}, (p, m, args) -> switch (m.getName()) {
            case "set" -> {
                pdcValues.put((NamespacedKey) args[0], args[2]);
                yield null;
            }
            case "has" -> pdcValues.containsKey(args[0]);
            case "get" -> pdcValues.get(args[0]);
            default -> throw new AssertionError(m);
        });
        hotbar.stamp(pdc, binding);
        return new FakeIconHolder(pdc, hotbar.cooldownGroup(binding.skill()));
    }
}
