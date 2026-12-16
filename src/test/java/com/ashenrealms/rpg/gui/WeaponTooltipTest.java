package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.crafting.CraftingConfigLoader;
import java.nio.file.Path;
import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class WeaponTooltipTest {
    private final Path dir=Path.of("src/main/resources/config");
    private final ItemRegistry registry=ItemConfigLoader.loadFromPaths(dir.resolve("items.yml"),dir.resolve("runes.yml"));
    private final ItemTemplate sword=registry.requireTemplate("wpn_vanguard_greatsword");
    private final UUID owner=UUID.randomUUID();
    private final ItemInstance fresh=ItemInstance.createNew(UUID.randomUUID(),owner,sword,Rarity.COMMON).issuedFor(1);
    WeaponTooltipTest() throws Exception {}

    private static WeaponCustody proof(ItemInstance item) {
        return new WeaponCustody(item.ownerUuid(),1,2,7,item.instanceId(),item.templateId(),item.revision());
    }

    private static List<String> text(EquipmentLabel label) {
        return label.lore().stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
    }

    @Test void allWeaponLinesHaveMatchingT1CardsAndBasePower() throws Exception {
        var types=EnumSet.noneOf(WeaponType.class);
        for (var recipe: CraftingConfigLoader.loadRecipes(dir.resolve("recipes.yml")).getRecipes().values()) {
            var t=registry.requireTemplate(recipe.templateId());
            if (!t.slot().isWeapon()) continue;
            types.add(t.weaponType());
            var item=ItemInstance.createNew(UUID.randomUUID(),owner,t,recipe.rarity()).issuedFor(1);
            var card=WeaponTooltip.crafted(t,recipe.rarity());
            assertEquals(card,WeaponTooltip.of(t,item));
            assertTrue(text(card).get(1).contains(t.weaponType().getDisplayName()));
            assertTrue(text(card).get(2).startsWith("Sức mạnh vũ khí: "));
            assertTrue(text(card).get(3).startsWith("Gốc: "));
            assertTrue(text(card).getLast().contains("/ashen equip"));
            assertTrue(WeaponTooltip.refresh(card,t,item,proof(item),2).isEmpty());
        }
        assertEquals(EnumSet.allOf(WeaponType.class),types);
    }

    @Test void oldRevisionZeroAndTierChangesReplaceOnlyTheKnownBlock() {
        var legacy=EquipmentLabel.of(sword,Tier.T1,Rarity.COMMON);
        var notes=new ArrayList<>(legacy.lore());
        notes.add(Component.text("Kỷ vật"));
        var old=new EquipmentLabel(Component.text("Sol"),notes);
        var first=WeaponTooltip.refresh(old,sword,fresh,proof(fresh),2).orElseThrow();
        assertTrue(text(first).contains("Sức mạnh vũ khí: 18"));
        var up=fresh.withTier(Tier.T3).withRevision(3).withDurability(fresh.durability().withDamage(10));
        var after=WeaponTooltip.refresh(first,sword,up,proof(up),2).orElseThrow();
        assertEquals(old.name(),after.name());
        assertEquals("Kỷ vật",text(after).getLast());
        assertTrue(text(after).contains("Sức mạnh vũ khí: 23,76"));
        assertTrue(text(after).contains("Gốc: STR +7,92 • VIT +3,96"));
        assertTrue(text(after).contains("Độ bền RPG: 130/140"));
        assertEquals(first.lore().size(),after.lore().size());
        assertTrue(WeaponTooltip.refresh(after,sword,up,proof(up),2).isEmpty());
    }

    @Test void brokenThenRepairedAndSocketChangesDoNotInventTier() {
        var old=WeaponTooltip.of(sword,fresh);
        var broken=fresh.withDurability(fresh.durability().withDamage(140)).withNextRevision();
        var damaged=WeaponTooltip.refresh(old,sword,broken,proof(broken),2).orElseThrow();
        assertTrue(text(damaged).getLast().contains("Đã hỏng"));
        var repaired=fresh.withSockets(new SocketState(1,1,List.of("rune"))).withRevision(2);
        var restored=WeaponTooltip.refresh(damaged,sword,repaired,proof(repaired),2).orElseThrow();
        assertTrue(text(restored).contains("Rune: 1/1 • Ô hỏng: 1"));
        assertTrue(text(restored).contains("Độ bền RPG: 140/140"));
        assertEquals(text(old).getFirst(),text(restored).getFirst());
    }

    @Test void proofAndCustomLoreAreRespected() {
        var old=EquipmentLabel.of(sword,Tier.T1,Rarity.COMMON);
        var live=proof(fresh);
        assertTrue(WeaponTooltip.refresh(old,sword,fresh,live,3).isEmpty());
        assertTrue(WeaponTooltip.refresh(old,sword,fresh,new WeaponCustody(owner,2,2,7,fresh.instanceId(),sword.templateId(),0),2).isEmpty());
        assertTrue(WeaponTooltip.refresh(old,sword,fresh.withNextRevision(),live,2).isEmpty());
        assertTrue(WeaponTooltip.refresh(old,sword,fresh.withOwner(UUID.randomUUID()),live,2).isEmpty());
        var custom=new EquipmentLabel(old.name(),List.of(Component.text("Tự đặt")));
        assertTrue(WeaponTooltip.refresh(custom,sword,fresh,live,2).isEmpty());
    }

    @Test void socketDetailsFollowLevelRarityAndDurabilityWithoutCountingTwice() {
        var socketed = ItemInstance.createNew(UUID.randomUUID(), owner, sword, Rarity.RARE).issuedFor(1)
                .withSockets(new SocketState(3, 0, List.of("rune_ruby:2", "rune_diamond", "unknown")));
        var prior = WeaponTooltip.of(sword, socketed);
        var notes = new ArrayList<>(prior.lore());
        notes.add(Component.text("Kỷ vật"));
        var custom = new EquipmentLabel(Component.text("Sol"), notes);
        var label = WeaponTooltip.refresh(custom, sword, socketed, proof(socketed), 2, registry).orElseThrow();
        assertTrue(text(label).contains("◇ 1 RUBY Lv.2 · STR +9,44"));
        assertTrue(text(label).stream().anyMatch(x -> x.startsWith("◇ 2 DIAMOND Lv.1") &&
                x.contains("DEF +4,72") && x.contains("CRIT +1,77%")));
        assertTrue(text(label).contains("◇ 3 Chưa xác định"));
        assertEquals(custom.name(), label.name());
        assertTrue(WeaponTooltip.refresh(label, sword, socketed, proof(socketed), 2, registry).isEmpty());
        var changed = socketed.withSockets(new SocketState(3, 0, List.of("rune_sapphire"))).withNextRevision();
        assertTrue(WeaponTooltip.refresh(label, sword, changed, proof(socketed), 2, registry).isEmpty());
        var next = WeaponTooltip.refresh(label, sword, changed, proof(changed), 2, registry).orElseThrow();
        assertEquals(List.of("◇ 1 SAPPHIRE Lv.1 · INT +4,72"),
                text(next).stream().filter(x -> x.startsWith("◇")).toList());
        var damaged = changed.withDurability(changed.durability().withDamage(140)).withNextRevision();
        var broken = WeaponTooltip.refresh(next, sword, damaged, proof(damaged), 2, registry).orElseThrow();
        assertTrue(text(broken).stream().noneMatch(x -> x.startsWith("◇")));
        assertEquals("Kỷ vật", text(broken).getLast());
        var repaired = changed.withRevision(damaged.revision() + 1);
        assertEquals(next, WeaponTooltip.refresh(broken, sword, repaired, proof(repaired), 2, registry).orElseThrow());
    }

    private static List<String> preview(RuneDefinition rune, ItemInstance target) {
        return BlacksmithGui.runePreview(rune, target).stream()
                .map(PlainTextComponentSerializer.plainText()::serialize).toList();
    }

    @Test void allSmithRuneForecastsMatchWeaponDetailsForLevelOne() {
        assertEquals(6, registry.getRunes().size());
        for (var rarity : Rarity.values()) {
            var empty = ItemInstance.createNew(UUID.randomUUID(), owner, sword, rarity).issuedFor(1)
                    .withSockets(new SocketState(1, 0, List.of()));
            for (var rune : registry.getRunes().values()) {
                var expected = preview(rune, empty);
                assertEquals(2, expected.size());
                assertTrue(expected.getFirst().contains(rarity.getDisplayName()));
                var socketed = empty.withSockets(empty.sockets().withSocketedRune(rune.id())).withNextRevision();
                assertTrue(text(WeaponTooltip.of(sword, socketed, registry))
                        .contains("◇ 1 " + rune.runeType().name() + " Lv.1 · " + expected.get(1)));
                assertEquals("Chưa có ô rune trống.", preview(rune, socketed).getLast());
            }
        }
    }

    @Test void smithSeparatesUnscaledPreviewMissingSocketsAndBrokenGear() {
        var ruby = registry.findRune("rune_ruby").orElseThrow();
        var base = preview(ruby, null);
        assertTrue(base.getFirst().contains("Chỉ số gốc"));
        assertEquals("STR +4", base.get(1));
        assertTrue(base.getLast().startsWith("Chọn trang bị"));
        var item = fresh.withSockets(new SocketState(1, 1, List.of()))
                .withDurability(fresh.durability().withDamage(140));
        var locked = preview(ruby, item);
        assertTrue(locked.contains("Trang bị hỏng không nhận chỉ số."));
        assertEquals("Cần sửa ô rune trước.", locked.getLast());
    }

    private List<String> upgrade(ItemInstance item) throws Exception {
        var config = CraftingConfigLoader.loadEnhancement(dir.resolve("enhancement.yml"));
        return BlacksmithGui.upgradePreview(item, registry, config).stream()
                .map(PlainTextComponentSerializer.plainText()::serialize).toList();
    }

    @Test void upgradeShowsOnlyBaseGainsAndDisclosesFailedRollCost() throws Exception {
        var t2 = fresh.withTier(Tier.T2);
        var lines = upgrade(t2);
        assertTrue(lines.containsAll(List.of("Sức mạnh vũ khí: 20,7 → 23,76", "STR: 6,9 → 7,92",
                "VIT: 3,45 → 3,96", "Đá T2 ×3 • 400 vàng", "Tỉ lệ cơ bản: 70%",
                "Thất bại giữ bậc, mất vàng và đá.")), lines.toString());
        assertEquals(lines, upgrade(t2.withSockets(new SocketState(1, 0, List.of("rune_ruby:2")))));
        assertTrue(upgrade(t2.withDurability(t2.durability().withDamage(140)))
                .contains("Trang bị vẫn hỏng sau khi nâng bậc."));
        assertEquals("Đã đạt bậc tối đa", upgrade(t2.withTier(Tier.T7)).getLast());
        assertEquals(2, upgrade(t2.withTier(Tier.T7)).size());
        assertTrue(upgrade(fresh).contains("Tỉ lệ cơ bản: 85%"));
    }

    @Test void upgradeKeepsPercentUnitsRarityAndSlotAcrossAllTemplates() throws Exception {
        var ring = registry.requireTemplate("acc_ashen_ring");
        var rare = ItemInstance.createNew(UUID.randomUUID(), owner, ring, Rarity.RARE).issuedFor(1);
        assertTrue(upgrade(rare).contains("CRIT: 2,95% → 3,39%"));
        assertThrows(IllegalArgumentException.class, () ->
                WeaponTooltip.compareTiers(sword, Tier.T2, Tier.T4, Rarity.COMMON));
        var plain = PlainTextComponentSerializer.plainText();
        int count = 0;
        for (var t : registry.getTemplates().values()) {
            for (var rarity : Rarity.values()) {
                for (var tier : Tier.values()) {
                    if (tier.isMax()) continue;
                    var to = tier.next().orElseThrow();
                    var lines = WeaponTooltip.compareTiers(t, tier, to, rarity).stream().map(plain::serialize).toList();
                    assertEquals(t.slot().isWeapon(), lines.getFirst().startsWith("Sức mạnh vũ khí:"));
                    assertEquals(t.baseStats().size() + (t.slot().isWeapon() ? 1 : 0), lines.size());
                    for (var line : lines) {
                        String[] parts = line.split(": | → ");
                        assertEquals(3, parts.length);
                        boolean percent = parts[0].equals("CRIT");
                        for (int index : new int[]{1,2}) {
                            assertEquals(percent, parts[index].endsWith("%"));
                            var evaluated = index == 1 ? tier : to;
                            var actual = Double.parseDouble(parts[index].replace("%", "").replace(',', '.'));
                            double expected = parts[0].equals("Sức mạnh vũ khí") ? t.scaledWeaponPower(evaluated, rarity)
                                    : t.scaledStats(evaluated, rarity).get(com.ashenrealms.rpg.stats.StatType.valueOf(parts[0]));
                            assertEquals(expected, actual, 0.005000001);
                        }
                    }
                    count++;
                }
            }
        }
        assertEquals(648, count);
    }

    private WeaponCustody armorProof(ItemInstance item, int slot) {
        return new WeaponCustody(owner,1,2,slot,item.instanceId(),item.templateId(),item.revision());
    }

    @Test void armorUsesTheRightWornSlotAndRetainsNotesAcrossWearAndRepair() {
        int checked = 0;
        for (var t : registry.getTemplates().values()) {
            if (!t.slot().isArmor()) continue;
            var item = ItemInstance.createNew(UUID.randomUUID(),owner,t,Rarity.COMMON).issuedFor(1);
            int slot = com.ashenrealms.rpg.database.DeathDurability.Armor.index(t.slot());
            var label = EquipmentLabel.of(t,Tier.T1,Rarity.COMMON);
            var crafted = WeaponTooltip.crafted(t,Rarity.COMMON);
            var lines = text(crafted);
            assertTrue(lines.getLast().endsWith("/ashen equip " + t.slot().name().toLowerCase(Locale.ROOT)));
            assertTrue(lines.stream().anyMatch(x -> x.startsWith("Gốc: ")));
            assertTrue(lines.stream().noneMatch(x -> x.contains("Sức mạnh vũ khí")));
            for (int i = 36; i <= 39; i++) {
                var update = WeaponTooltip.refreshArmor(label,t,item,armorProof(item,i),2,registry);
                assertEquals(i == slot, update.isPresent());
                if (i == slot) assertEquals(crafted, update.orElseThrow());
            }
            assertEquals(crafted, WeaponTooltip.refreshArmor(label,t,item,proof(item),2,registry).orElseThrow());
            assertTrue(WeaponTooltip.refreshArmor(label,t,item,armorProof(item,6),2,registry).isEmpty());
            assertTrue(WeaponTooltip.refreshArmor(label,t,item,armorProof(item,slot),3,registry).isEmpty());
            assertTrue(WeaponTooltip.refreshArmor(label,t,item,armorProof(item,slot),2,registry).isPresent());
            assertTrue(WeaponTooltip.refresh(label,t,item,proof(item),2,registry).isEmpty());
            var notes = new ArrayList<>(crafted.lore());
            notes.add(Component.text("Kỷ vật"));
            var named = new EquipmentLabel(Component.text("Sol"),notes);
            var damaged = item.withDurability(item.durability().withDamage(item.durability().max())).withNextRevision();
            assertTrue(WeaponTooltip.refreshArmor(named,t,damaged,armorProof(item,slot),2,registry).isEmpty());
            var broken = WeaponTooltip.refreshArmor(named,t,damaged,armorProof(damaged,slot),2,registry).orElseThrow();
            assertTrue(text(broken).stream().anyMatch(x -> x.startsWith("Đã hỏng")));
            var fixed = item.withRevision(2).withTier(Tier.T2).withSockets(new SocketState(1,0,List.of("rune_ruby")));
            var restored = WeaponTooltip.refreshArmor(broken,t,fixed,armorProof(fixed,slot),2,registry).orElseThrow();
            assertEquals(named.name(),restored.name());
            assertEquals("Kỷ vật",text(restored).getLast());
            assertTrue(text(restored).contains("◇ 1 RUBY Lv.1 · STR +4"));
            assertTrue(WeaponTooltip.refreshArmor(restored,t,fixed,armorProof(fixed,slot),2,registry).isEmpty());
            checked++;
        }
        assertEquals(4, checked);
    }

    @Test void accessoriesIdentifyPhysicalSlotAndEquipCommand() {
        for (var id : List.of("acc_ashen_ring", "acc_ashen_amulet")) {
            var template = registry.requireTemplate(id);
            int column = id.endsWith("ring") ? 8 : 9;
            String command = "/ashen equip " + (column == 8 ? "ring" : "amulet");
            assertTrue(BlacksmithGui.equipmentRestriction(template,null).contains("ô " + column));
            var plain = PlainTextComponentSerializer.plainText();
            assertTrue(plain.serialize(BlacksmithGui.equipHint(template.slot()).orElseThrow()).endsWith(command));
            var lore = WeaponTooltip.crafted(template,Rarity.COMMON).lore();
            assertTrue(lore.stream().map(plain::serialize).anyMatch(l -> l.contains("ô " + column) && l.endsWith(command)));
        }
    }

    @Test void profileUsesCurrentAttackProofAndOnlyShowsText() {
        var gear = new EquipmentManager(registry);
        var player = com.ashenrealms.rpg.character.CharacterData.createNew(owner,"QA",
                com.ashenrealms.rpg.race.Race.HUMAN,1,123).withIdentity(1,null);
        gear.bindGeneration(uuid -> 1L);
        player.setPlayerClass(com.ashenrealms.rpg.classes.PlayerClass.VANGUARD);
        var item = fresh.withTier(Tier.T3).withRevision(3).withDurability(fresh.durability().withDamage(10));
        var live = proof(item);
        gear.bindWeaponGate((candidate,session)->session==2 && live.matches(candidate,session,1));
        assertTrue(WeaponTooltip.profile(gear,owner,1,2,live).isEmpty());
        gear.equip(player,EquipmentSlot.WEAPON,item);
        var label = WeaponTooltip.profile(gear,owner,1,2,live).orElseThrow();
        var lines = text(label);
        assertTrue(lines.contains("Sức mạnh vũ khí: 23,76"));
        assertTrue(lines.contains("Độ bền RPG: 130/140"));
        assertTrue(lines.getLast().startsWith("Đang trang bị"));
        var chat = WeaponTooltip.profileLine(label);
        assertNull(chat.clickEvent());
        assertEquals(net.kyori.adventure.text.event.HoverEvent.Action.SHOW_TEXT,chat.hoverEvent().action());
        var tip = PlainTextComponentSerializer.plainText().serialize((Component)chat.hoverEvent().value());
        assertEquals("Ashen Greatsword [T3]\n"+String.join("\n",lines),tip);
        assertFalse(tip.contains(item.instanceId().toString()));
        assertFalse(tip.contains("/ashen equip"));
        assertTrue(WeaponTooltip.profile(gear,owner,1,2,null).isEmpty());
        assertTrue(WeaponTooltip.profile(gear,UUID.randomUUID(),1,2,live).isEmpty());
        assertTrue(WeaponTooltip.profile(gear,owner,2,2,live).isEmpty());
        assertTrue(WeaponTooltip.profile(gear,owner,1,3,live).isEmpty());
        assertTrue(WeaponTooltip.profile(gear,owner,1,2,proof(fresh)).isEmpty());
        gear.bindWeaponGate((candidate,session)->false);
        assertTrue(WeaponTooltip.profile(gear,owner,1,2,live).isEmpty());
    }

    private List<String> preview(ItemInstance item, BlacksmithGui.Tab tab, boolean selected) throws Exception {
        var config = CraftingConfigLoader.loadEnhancement(dir.resolve("enhancement.yml"));
        return BlacksmithGui.forgeLore(registry.requireTemplate(item.templateId()), item, registry, tab,
                selected, config).stream().map(PlainTextComponentSerializer.plainText()::serialize).toList();
    }

    @Test void repairHoverQuotesActualMissingPointsAndKeepsBrokenWarning() throws Exception {
        var t = registry.requireTemplate("armor_ashen_boots");
        var boots = ItemInstance.createNew(UUID.randomUUID(), owner, t, Rarity.COMMON).issuedFor(1);
        var repair = BlacksmithGui.Tab.REPAIR;
        var broken = preview(boots.withDurability(new DurabilityState(0,110)), repair, true);
        assertTrue(broken.contains("Đã hỏng • Cần sửa tại Lò Rèn"));
        assertTrue(broken.contains("Chi phí sửa: 230 vàng"));
        assertEquals("Đang chọn", broken.getLast());
        var worn = preview(boots.withDurability(new DurabilityState(90,110)), repair, false);
        assertTrue(worn.contains("Chi phí sửa: 50 vàng"));
        assertEquals("Nhấn để chọn", worn.getLast());
        var full = preview(boots, repair, true);
        assertEquals("Độ bền đã đầy.", full.getLast());
        assertFalse(full.stream().anyMatch(s -> s.contains("vàng") || s.contains("/ashen equip")));
        assertTrue(text(WeaponTooltip.of(t, boots)).getLast().contains("/ashen equip boots"));
    }

    @Test void forgeCardsDoNotAskToEquipTheRegisteredWeapon() throws Exception {
        for (var tab : List.of(BlacksmithGui.Tab.STAT_PREVIEW, BlacksmithGui.Tab.TIER_UPGRADE,
                BlacksmithGui.Tab.RUNE_INFUSION)) {
            var menu = preview(fresh, tab, false);
            assertEquals("Nhấn để chọn", menu.getLast());
            assertEquals(text(WeaponTooltip.of(sword, fresh)).subList(0,menu.size()-1), menu.subList(0,menu.size()-1));
            assertEquals("Đang chọn", preview(fresh, tab, true).getLast());
        }
    }
}
