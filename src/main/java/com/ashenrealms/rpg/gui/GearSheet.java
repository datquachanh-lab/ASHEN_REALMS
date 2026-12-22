package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.database.DeathDurability;
import com.ashenrealms.rpg.items.*;
import com.ashenrealms.rpg.stats.CharacterStats;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import java.util.*;

/** Immutable display data only. Cards carry no equipment or player identifiers. */
public record GearSheet(List<Card> cards,List<String> set) {
    public GearSheet {
        cards=List.copyOf(cards);
        set=List.copyOf(set);
    }
    public record Card(EquipmentSlot slot,ItemTemplate template,Tier tier,EquipmentLabel label) {}

    public static Optional<GearSheet> read(CharacterData data,EquipmentManager equipment,CharacterStats stats,
                                           long epoch,Map<EquipmentSlot,WeaponCustody> proofs) {
        if (epoch<=0 || data.generation()<=0 || !ProfileSet.confirmed(data,equipment,stats,epoch))
            return Optional.empty();
        var registry=equipment.getRegistry();
        var live=equipment.forAttack(data.getUuid(),epoch);
        if (!live.slots().keySet().equals(proofs.keySet())) return Optional.empty();
        var cards=new ArrayList<Card>();
        var seen=new HashSet<UUID>();
        for (var slot:EquipmentSlot.values()) {
            var item=live.slots().get(slot);
            if (item==null) {
                cards.add(new Card(slot,null,null,null));
                continue;
            }
            var proof=proofs.get(slot);
            var template=registry.findTemplate(item.templateId()).orElse(null);
            if (template==null || template.slot()!=slot || proof==null || !seen.add(item.instanceId())
                    || !proof.matchesEquipment(item,epoch,1)
                    || (slot.isWeapon() ? !WeaponCustody.weaponSlot(proof.slot())
                                        : proof.slot()!=DeathDurability.Armor.index(slot))) return Optional.empty();
            var sockets=item.sockets();
            long locked=(long)template.maxSockets()-sockets.unlockedSockets()-sockets.brokenSockets();
            if (locked<0) return Optional.empty();
            var label=WeaponTooltip.of(template,item,registry);
            var lore=new ArrayList<>(label.lore());
            lore.removeLast();
            lore.add(Component.text("Ô trống " + sockets.freeSockets() + " • Khóa " + locked,NamedTextColor.GRAY));
            if (item.isBroken()) {
                for (var raw:sockets.socketedRunes()) {
                    var name=EquipmentStatProvider.resolveRune(registry,raw,item.rarity())
                            .map(r->r.definition().runeType()+" Lv."+r.level()).orElse("Chưa xác định");
                    lore.add(Component.text("◇ "+name+" • Tắt",NamedTextColor.GRAY));
                }
                lore.add(Component.text("Đã hỏng • Không cộng chỉ số hoặc tính bộ",NamedTextColor.RED));
            } else {
                lore.add(Component.text("Đang trang bị",NamedTextColor.GREEN));
            }
            cards.add(new Card(slot,template,item.tier(),new EquipmentLabel(label.name(),List.copyOf(lore))));
        }
        return Optional.of(new GearSheet(cards,BlacksmithGui.setPreview(data,equipment)));
    }
}
