package com.ashenrealms.panel;

import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.util.Unit;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerSynchronizer;
import net.minecraft.world.item.ItemStack;

record PanelSync(AbstractContainerMenu target, int top, ContainerSynchronizer base)
        implements ContainerSynchronizer {
    ItemStack display(AbstractContainerMenu menu, int slot, ItemStack real) {
        if (menu != target || slot < top || slot >= top + 36 || real.isEmpty()
                || real.has(DataComponents.HIDE_TOOLTIP)) return real;
        ItemStack copy = real.copy();
        copy.set(DataComponents.HIDE_TOOLTIP, Unit.INSTANCE);
        return copy;
    }

    @Override public void sendInitialData(AbstractContainerMenu menu, NonNullList<ItemStack> slots,
                                          ItemStack carried, int[] values) {
        if (target != menu || slots.size() != top + 36) {
            base.sendInitialData(menu, slots, carried, values);
            return;
        }
        NonNullList<ItemStack> output = NonNullList.createWithCapacity(slots.size());
        for (int i = 0; i < slots.size(); i++) output.add(display(menu, i, slots.get(i)));
        base.sendInitialData(menu, output, carried, values);
    }

    @Override public void sendSlotChange(AbstractContainerMenu menu, int slot, ItemStack stack) {
        base.sendSlotChange(menu, slot, display(menu, slot, stack));
    }

    @Override public void sendCarriedChange(AbstractContainerMenu menu, ItemStack carried) {
        base.sendCarriedChange(menu, carried);
    }

    @Override public void sendDataChange(AbstractContainerMenu menu, int key, int value) {
        base.sendDataChange(menu, key, value);
    }

    @Override public void sendOffHandSlotChange() {
        base.sendOffHandSlotChange();
    }
}
