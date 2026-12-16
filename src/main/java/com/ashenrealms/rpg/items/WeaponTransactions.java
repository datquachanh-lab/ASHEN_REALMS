package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.database.*;
import java.sql.*;
import java.util.*;
import java.util.function.Supplier;

/** Called under DatabaseManager's connection lock from the owning Paper thread. */
public final class WeaponTransactions {
    private final EquipmentManager equipment;
    private final EquipmentRepository slots;
    private final ItemInstanceRepository items;
    private final ItemTransactionLedger ledger;
    private final CharacterRepository characters;
    private final DatabaseManager db;

    public WeaponTransactions(EquipmentManager equipment, EquipmentRepository slots,
            ItemInstanceRepository items, ItemTransactionLedger ledger, CharacterRepository characters,
            DatabaseManager db) {
        this.equipment = equipment;
        this.slots = slots;
        this.items = items;
        this.ledger = ledger;
        this.characters = characters;
        this.db = db;
    }

    public ItemRegistry registry() { return equipment.getRegistry(); }

    public UUID saved(Connection c, UUID owner) throws SQLException {
        return slots.findEquippedSlot(c, owner, EquipmentSlot.WEAPON).orElse(null);
    }

    public ItemInstance owned(Connection c, WeaponCustody held) throws SQLException {
        if (!WeaponCustody.weaponSlot(held.slot())) throw new SQLException("Invalid weapon slot");
        return ownedEquipment(c,held);
    }

    public ItemInstance ownedEquipment(Connection c, WeaponCustody held) throws SQLException {
        requireGeneration(c,held.owner(),held.life());
        return verifiedItem(c,held,ledger.findDeliveredByOwner(c,held.owner()));
    }

    private void requireGeneration(Connection c, UUID owner, long life) throws SQLException {
        if (!GenerationFence.enabled(c) || GenerationFence.expected(owner) != life ||
                GenerationFence.state(c, owner) != life || life <= 0)
            throw new SQLException("Wrong generation");
    }

    /** One read per login batch. Never cache receipts across sessions or use this for equip. */
    public Map<WeaponCustody,ItemInstance> storedLabels(Connection c, UUID owner, long life, long session,
            List<WeaponCustody> candidates, java.util.function.Consumer<String> rejected) throws SQLException {
        requireGeneration(c,owner,life);
        var issued = ledger.findDeliveredByOwner(c,owner).stream()
                .filter(row -> "CRAFT_T1".equals(row.action())).toList();
        var verified = new LinkedHashMap<WeaponCustody,ItemInstance>();
        for (var w : candidates) {
            if (!owner.equals(w.owner()) || w.life()!=life || w.epoch()!=session || w.slot()<7 || w.slot()>=36) {
                rejected.accept(w.id() + " invalid session or slot");
                continue;
            }
            try { verified.put(w,verifiedItem(c,w,issued)); }
            catch (SQLException ex) { rejected.accept(w.id() + " " + ex.getMessage()); }
        }
        return verified;
    }

    private ItemInstance verifiedItem(Connection c, WeaponCustody held,
            List<ItemTransactionLedger.TxRecord> issued) throws SQLException {
        var item = items.findById(c, held.id()).orElseThrow(() -> new SQLException("Missing instance"));
        if (!held.matchesEquipment(item, held.epoch(), 1) || !held.issued(issued))
            throw new SQLException("Ownership, delivery or revision mismatch");
        try (var q = c.prepareStatement("SELECT 1 FROM auction_listings WHERE item_instance_id=?")) {
            q.setString(1, held.id().toString());
            try (var r = q.executeQuery()) {
                if (r.next()) throw new SQLException("Listed item");
            }
        }
        return item;
    }

    public ItemInstance eligible(Connection c, WeaponCustody held, CharacterData cached) throws SQLException {
        return eligible(c,held,cached,EquipmentSlot.WEAPON);
    }

    private ItemInstance eligible(Connection c, WeaponCustody held, CharacterData cached, EquipmentSlot slot) throws SQLException {
        ItemInstance item = slot.isWearable() ? ownedEquipment(c,held) : owned(c, held);
        new DeathDurability(db,this,items,ledger).requireHistory(c,held,item);
        CharacterData row = characters.findByUuid(c, held.owner()).orElseThrow(() -> new SQLException("Missing character"));
        equipment.validateEquip(row, slot, item);
        equipment.validateEquip(cached, slot, item);
        if (row.getPlayerClass() != cached.getPlayerClass() || item.isBroken())
            throw new SQLException("Invalid class or durability");
        return item;
    }

    private ItemInstance check(Connection c, CharacterData data, WeaponCustody held,
                               Supplier<WeaponCustody> live, boolean remove, EquipmentSlot slot) throws SQLException {
        if (held == null || !held.equals(live.get())) throw new SQLException("Lost weapon custody");
        if (slot.isWearable()) {
            if (remove || held.slot()!=DeathDurability.Armor.index(slot)
                    || !data.getUuid().equals(held.owner()) || data.generation()!=held.life())
                throw new SQLException("Invalid worn armor");
            return eligible(c,held,data,slot);
        }
        if (remove && !held.id().equals(saved(c, held.owner()))) throw new SQLException("Weapon changed");
        if (remove) {
            var item = owned(c, held);
            if (item.isBroken()) return item; // Only detach the verified saved instance.
        }
        return eligible(c, held, data);
    }

    /** No publication inside the transaction. Caller rechecks session after successful return. */
    public ItemInstance change(Connection c, CharacterData data, WeaponCustody held,
                               Supplier<WeaponCustody> live, boolean remove) throws SQLException {
        return changeSlot(c,data,held,live,remove,EquipmentSlot.WEAPON);
    }

    /** Explicitly register an already worn item. No stack movement, repair or receipt creation. */
    public ItemInstance registerWorn(Connection c, CharacterData data, EquipmentSlot slot, WeaponCustody proof,
                                     Supplier<WeaponCustody> live) throws SQLException {
        if (slot==null || !slot.isWearable()) throw new SQLException("Armor slot required");
        return changeSlot(c,data,proof,live,false,slot);
    }

    private ItemInstance changeSlot(Connection c, CharacterData data, WeaponCustody held,
                                    Supplier<WeaponCustody> live, boolean remove, EquipmentSlot slot) throws SQLException {
        if (!c.getAutoCommit()) throw new SQLException("Nested equipment transaction");
        ItemInstance original = check(c, data, held, live, remove, slot);
        boolean committing = false;
        boolean ended = false;
        c.setAutoCommit(false);
        try {
            ItemInstance fresh = check(c, data, held, live, remove, slot);
            if (!original.equals(fresh)) throw new SQLException("Instance changed");
            var owner = held.owner();
            if (remove) {
                if (!slots.unequip(c, owner, EquipmentSlot.WEAPON)) throw new SQLException("Missing slot");
            } else if (!held.id().equals(slots.findEquippedSlot(c, owner, slot).orElse(null))) {
                slots.equip(c, owner, slot, held.id());
            }
            if (!Objects.equals(slots.findEquippedSlot(c, owner, slot).orElse(null), remove ? null : held.id()) || !held.equals(live.get()))
                throw new SQLException("Equipment changed before commit");
            committing = true;
            c.commit();
            ended = true;
            return fresh;
        } catch (SQLException | RuntimeException | Error ex) {
            if (committing) db.freezeForReconciliation();
            try {
                c.rollback();
                ended = true;
            } catch (SQLException failed) {
                db.freezeForReconciliation();
                ex.addSuppressed(failed);
            }
            throw ex;
        } finally {
            if (ended) {
                try { c.setAutoCommit(true); }
                catch (SQLException failed) { db.freezeForReconciliation(); throw failed; }
            }
        }
    }
}
