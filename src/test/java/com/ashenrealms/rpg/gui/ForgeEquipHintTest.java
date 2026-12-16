package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.items.EquipmentSlot;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import java.util.UUID;
import com.ashenrealms.rpg.crafting.TransactionCoordinator;
import static org.junit.jupiter.api.Assertions.*;

class ForgeEquipHintTest {
    @Test void suggestionNeverExecutesOrOffersAccessories() {
        var guide = BlacksmithGui.selectionHint(true, false);
        for (var slot : EquipmentSlot.values()) {
            var hint = BlacksmithGui.equipHint(slot);
            if (slot.isAccessory()) {
                assertTrue(hint.isEmpty());
                continue;
            }
            var text = hint.orElseThrow();
            var button = text.children().getFirst();
            var command = PlainTextComponentSerializer.plainText().serialize(button);
            assertEquals(slot.isWeapon() ? "/ashen equip" : "/ashen equip " +
                    slot.name().toLowerCase(java.util.Locale.ROOT), command);
            assertNull(text.clickEvent());
            assertEquals(ClickEvent.suggestCommand(command), button.clickEvent());
            assertTrue(guide.stream().anyMatch(line -> line.endsWith(command)));
        }
    }

    @Test void onlyConfirmedDeliveryOfTheRequestedCraftIsSuccess() {
        var request = UUID.randomUUID();
        for (var status : TransactionCoordinator.TxStatus.values()) {
            var tx = new TransactionCoordinator.TxOutcome(request, status, null, null, null, "sample");
            assertEquals(status == TransactionCoordinator.TxStatus.COMMITTED_DELIVERED,
                    SmithFeedback.describe(request, "CRAFT_T1", "recipe", null, tx).success());
            assertFalse(SmithFeedback.describe(UUID.randomUUID(), "CRAFT_T1", "recipe", null, tx).success());
        }
        assertFalse(SmithFeedback.describe(request, "CRAFT_T1", "recipe", null, null).success());
    }
}
