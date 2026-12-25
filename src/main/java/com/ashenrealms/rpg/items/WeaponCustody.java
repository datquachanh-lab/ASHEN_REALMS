package com.ashenrealms.rpg.items;

import com.ashenrealms.rpg.database.ItemTransactionLedger.TxRecord;
import com.ashenrealms.rpg.database.ItemTransactionLedger.TxState;
import java.util.*;

/** Immutable evidence from one Paper session. No ItemStack crosses the thread boundary. */
public record WeaponCustody(UUID owner, long life, long epoch, int slot, UUID id,
                            String template, int revision) {
    public static final Set<String> MUTATIONS = Set.of("TIER_UPGRADE", "EQUIP_REPAIR",
            "UNLOCK_SOCKET", "INFUSE_RUNE", "REPAIR_BROKEN_SOCKET");

    /** Hotbar 1 holds the physical weapon. Buttons 2-7 never hold equipment. */
    public static boolean weaponSlot(int index) {
        return index == 0 || index >= 7 && index < 36;
    }

    public boolean matches(ItemInstance item, long session, int copies) {
        return weaponSlot(slot) && matchesEquipment(item,session,copies);
    }

    public boolean matchesEquipment(ItemInstance item, long session, int copies) {
        return owner != null && id != null && item != null && (slot == 0 || slot >= 7 && slot < 40) &&
                life > 0 && epoch > 0 && session == epoch && copies == 1 &&
                item.isOwnedBy(owner) && item.generation() == life && id.equals(item.instanceId()) &&
                item.templateId().equals(template) && revision == item.revision();
    }

    private boolean delivered(TxRecord row) {
        return row != null && row.state() == TxState.DELIVERED && row.attempt() == null &&
                owner.equals(row.ownerUuid()) && life == row.generation() && row.intact();
    }

    private static boolean single(String payload, String field, String value) {
        String key = "\"" + field + "\":";
        return payload.indexOf(key) == payload.lastIndexOf(key) &&
                (payload.contains(key + value + ",") || payload.endsWith(key + value + "}"));
    }

    public boolean issued(List<TxRecord> rows) {
        int hits = 0;
        for (var row : rows) {
            if (!"CRAFT_T1".equals(row.action()) || !row.payloadJson().contains(id.toString())) continue;
            if (!delivered(row) || !single(row.payloadJson(), "instanceId", "\"" + id + "\"") ||
                    !single(row.payloadJson(), "templateId", "\"" + template + "\"")) return false;
            hits++;
        }
        return hits == 1;
    }

    /** One acknowledged transition. A later database revision alone is never evidence. */
    public record Change(UUID tx, String action, String request, WeaponCustody before) {
        public boolean validRequest() {
            String prefix = before.id + "/" + before.revision;
            return MUTATIONS.contains(action) && request != null &&
                    ("INFUSE_RUNE".equals(action) ? request.startsWith(prefix + "/") &&
                            request.length() > prefix.length() + 1 : request.equals(prefix));
        }

        public boolean permits(TxRecord row, WeaponCustody live, ItemInstance target,
                               long currentEpoch, int copies) {
            return before.equals(live) && before.epoch == currentEpoch && copies == 1 &&
                    provesTransition(row, target);
        }

        /** Ledger evidence only. Current physical custody must be established separately. */
        public boolean provesTransition(TxRecord row, ItemInstance target) {
            if (!validRequest() || !before.delivered(row) ||
                    !tx.equals(row.txId()) || !action.equals(row.action()) || !request.equals(row.requestKey())
                    || before.revision < 0 || before.revision == Integer.MAX_VALUE) return false;
            int next = before.revision + 1;
            var after = new WeaponCustody(before.owner, before.life, before.epoch, before.slot,
                    before.id, before.template, next);
            return after.matches(target, before.epoch, 1) &&
                    single(row.payloadJson(), "instanceId", "\"" + before.id + "\"") &&
                    single(row.payloadJson(), "revision", Integer.toString(next));
        }
    }
}
