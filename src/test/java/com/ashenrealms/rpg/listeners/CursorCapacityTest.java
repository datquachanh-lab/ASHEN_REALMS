package com.ashenrealms.rpg.listeners;

import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.CapacityAFTest.Item;

class CursorCapacityTest {
    private final List<SkillHotbar.Binding> plan = new ArrayList<>();
    private final CursorBag bag = new CursorBag();

    static class CursorBag extends CapacityAFTest.Bag {
        Item cursor;
        @Override public boolean carrying() { return cursor != null; }
        void lift(int index) {
            assertNull(cursor);
            cursor = Objects.requireNonNull(slots[index]);
            slots[index] = null;
        }
        // Unique, unmergeable items only. Model the free-slot branch on close.
        boolean returnCursor() {
            for (int i = 0; i < 36; i++) if (slots[i] == null) {
                slots[i] = cursor;
                cursor = null;
                return true;
            }
            return false;
        }
    }

    CursorCapacityTest() {
        for (int i = 0; i < 7; i++) plan.add(new SkillHotbar.Binding(
                new UUID(1, 1), i, "skill" + i, new UUID(1, 2), 1));
        for (int i = 0; i < 36; i++) bag.slots[i] = new Item(i, 1, 100 + i, null);
    }

    @Test void lastVacancyIsNotCapacityUntilCursorSettles() {
        for (int slot = 0; slot < 36; slot++) {
            Item[] before = bag.slots.clone();
            bag.lift(slot);
            for (int tick = 0; tick < 220; tick++) SkillHotbar.sync(bag, plan);
            assertSame(before[slot], bag.cursor);
            assertTrue(bag.returnCursor(), "no free slot for real cursor item from " + slot);
            assertArrayEquals(before, bag.slots);
            assertEquals(0, bag.writes);
        }
    }

    @Test void oneActualVacancyThenFullRecoveryInSameSession() {
        for (int tick = 0; tick < 220; tick++) assertFalse(SkillHotbar.sync(bag, plan));
        Item[] initial = bag.slots.clone();
        bag.lift(35);
        var storage = new ArrayList<Item>();
        storage.add(bag.slots[34]);
        bag.slots[34] = null;
        assertFalse(SkillHotbar.sync(bag, plan));
        assertEquals(0, bag.writes);
        assertTrue(bag.returnCursor());
        assertFalse(SkillHotbar.sync(bag, plan));
        assertEquals(plan.get(0), bag.slots[0].icon());
        assertSame(initial[0], bag.slots[35]);
        for (int i = 1; i < 7; i++) assertSame(initial[i], bag.slots[i]);
        for (int i = 20; i < 26; i++) {
            storage.add(bag.slots[i]);
            bag.slots[i] = null;
        }
        assertTrue(SkillHotbar.sync(bag, plan));
        for (int i = 0; i < 7; i++) assertEquals(plan.get(i), bag.slots[i].icon());
        int writes = bag.writes;
        assertTrue(SkillHotbar.sync(bag, plan));
        assertEquals(writes, bag.writes);
        for (Item item : bag.slots) if (item.icon() == null) storage.add(item);
        assertEquals(36, storage.size());
        for (Item item : initial) assertEquals(1, storage.stream().filter(s -> s == item).count());
    }

    @Test void noFalseCompletionWithCursorAndEmptyReservedSlots() {
        Arrays.fill(bag.slots, 0, 7, null);
        bag.lift(9);
        assertFalse(SkillHotbar.sync(bag, plan));
        assertEquals(0, bag.writes);
        assertTrue(bag.returnCursor());
        assertTrue(SkillHotbar.sync(bag, plan));
    }
}
