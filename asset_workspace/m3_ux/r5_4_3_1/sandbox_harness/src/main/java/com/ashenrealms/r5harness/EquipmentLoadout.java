package com.ashenrealms.r5harness;

import java.util.*;

/**
 * R5.4.3 Hardened Equipment Loadout (R543-AUDIT-04).
 * Enforces strict slot exclusivity across HEAD, CHEST, LEGS, FEET and an explicit piece allowlist.
 */
public final class EquipmentLoadout {

    public enum Slot {
        HEAD,
        CHEST,
        LEGS,
        FEET
    }

    private static final Map<String, Slot> PIECE_ALLOWLIST = Map.of(
            "helmet_t1", Slot.HEAD,
            "helmet_t7", Slot.HEAD,
            "chest_t1", Slot.CHEST,
            "leggings_t1", Slot.LEGS,
            "boots_t1", Slot.FEET
    );

    private final EnumMap<Slot, String> slots = new EnumMap<>(Slot.class);

    public static boolean isAllowedPiece(String piece) {
        return piece != null && PIECE_ALLOWLIST.containsKey(piece.toLowerCase(Locale.ROOT));
    }

    public static Slot slotFor(String piece) {
        if (piece == null) return null;
        return PIECE_ALLOWLIST.get(piece.toLowerCase(Locale.ROOT));
    }

    public synchronized boolean equip(String rawPiece) {
        if (rawPiece == null) return false;
        String piece = rawPiece.toLowerCase(Locale.ROOT);
        if ("all".equals(piece)) {
            slots.put(Slot.HEAD, "helmet_t1");
            slots.put(Slot.CHEST, "chest_t1");
            slots.put(Slot.LEGS, "leggings_t1");
            slots.put(Slot.FEET, "boots_t1");
            assertInvariants();
            return true;
        }
        Slot slot = PIECE_ALLOWLIST.get(piece);
        if (slot == null) {
            return false;
        }
        // Atomic slot replacement: guarantees mutual exclusivity per slot
        slots.put(slot, piece);
        assertInvariants();
        return true;
    }

    public synchronized boolean unequip(String rawTarget) {
        if (rawTarget == null) return false;
        String target = rawTarget.toLowerCase(Locale.ROOT);
        if ("all".equals(target)) {
            slots.clear();
            return true;
        }
        if ("helmet".equals(target) || "head".equals(target)) {
            return slots.remove(Slot.HEAD) != null;
        }
        if ("chest".equals(target)) {
            return slots.remove(Slot.CHEST) != null;
        }
        if ("legs".equals(target) || "leggings".equals(target)) {
            return slots.remove(Slot.LEGS) != null;
        }
        if ("feet".equals(target) || "boots".equals(target)) {
            return slots.remove(Slot.FEET) != null;
        }
        Slot slot = PIECE_ALLOWLIST.get(target);
        if (slot != null && target.equals(slots.get(slot))) {
            slots.remove(slot);
            return true;
        }
        return false;
    }

    public synchronized void clear() {
        slots.clear();
    }

    public synchronized String getEquipped(Slot slot) {
        return slots.get(slot);
    }

    public synchronized boolean hasPiece(String piece) {
        if (piece == null) return false;
        String norm = piece.toLowerCase(Locale.ROOT);
        Slot slot = PIECE_ALLOWLIST.get(norm);
        return slot != null && norm.equals(slots.get(slot));
    }

    public synchronized Set<String> activePieces() {
        return Collections.unmodifiableSet(new LinkedHashSet<>(slots.values()));
    }

    public synchronized void assertInvariants() {
        for (Map.Entry<Slot, String> e : slots.entrySet()) {
            Slot expected = PIECE_ALLOWLIST.get(e.getValue());
            if (expected != e.getKey()) {
                throw new IllegalStateException("Slot invariant violated: " + e.getKey() + " -> " + e.getValue());
            }
        }
    }
}
