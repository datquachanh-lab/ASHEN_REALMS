package com.ashenrealms.panel;

import net.minecraft.SharedConstants;
import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.Bootstrap;
import net.minecraft.util.Unit;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerSynchronizer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.nbt.CompoundTag;

public final class PanelCheck implements ContainerSynchronizer {
    NonNullList<ItemStack> output;
    ItemStack cursor, delta;
    int value, offhand;

    public static void main(String[] args) {
        var log = System.err;
        try { check(); } catch (Throwable failure) {
            failure.printStackTrace(log);
            System.exit(1);
        }
    }

    private static void check() {
        if (!PanelCheck.class.desiredAssertionStatus()) throw new IllegalStateException("Enable assertions");
        SharedConstants.tryDetectVersion();
        Bootstrap.bootStrap();
        for (int top : new int[]{9, 27, 54}) {
            PanelCheck recorder = new PanelCheck();
            PanelSync sync = new PanelSync(null, top, recorder);
            ItemStack helmet = new ItemStack(Items.IRON_HELMET);
            CompoundTag tag = new CompoundTag();
            tag.putString("marker", "sandbox");
            helmet.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
            ItemStack original = helmet.copy();
            NonNullList<ItemStack> input = NonNullList.withSize(top + 36, helmet);
            sync.sendInitialData(null, input, helmet, new int[0]);
            assert recorder.cursor == helmet && recorder.output != input;
            for (int i = 0; i < input.size(); i++) {
                ItemStack visible = recorder.output.get(i);
                assert visible.has(DataComponents.HIDE_TOOLTIP) == (i >= top);
                if (i >= top) {
                    assert visible != helmet;
                    visible.remove(DataComponents.HIDE_TOOLTIP);
                    assert ItemStack.matches(visible, original);
                } else assert visible == helmet;
                sync.sendSlotChange(null, i, helmet);
                assert recorder.delta.has(DataComponents.HIDE_TOOLTIP) == (i >= top);
                assert input.get(i) == helmet && ItemStack.matches(helmet, original);
            }
            assert sync.display(null, top + 36, helmet) == helmet;
            assert sync.display(null, -1, helmet) == helmet;
            assert sync.display(null, top, ItemStack.EMPTY) == ItemStack.EMPTY;
            ItemStack hidden = helmet.copy();
            hidden.set(DataComponents.HIDE_TOOLTIP, Unit.INSTANCE);
            assert sync.display(null, top, hidden) == hidden;
            sync.sendCarriedChange(null, hidden);
            sync.sendDataChange(null, 1, 49);
            sync.sendOffHandSlotChange();
            assert recorder.cursor == hidden && recorder.value == 49 && recorder.offhand == 1;
            input = NonNullList.withSize(top + 35, helmet);
            sync.sendInitialData(null, input, helmet, new int[0]);
            assert recorder.output == input;
            Bootstrap.STDOUT.println("PASS top=" + top);
        }
    }

    public void sendInitialData(AbstractContainerMenu m, NonNullList<ItemStack> items, ItemStack c, int[] v) {
        output = items; cursor = c;
    }
    public void sendSlotChange(AbstractContainerMenu m, int slot, ItemStack stack) { delta = stack; }
    public void sendCarriedChange(AbstractContainerMenu m, ItemStack stack) { cursor = stack; }
    public void sendDataChange(AbstractContainerMenu m, int key, int v) { value = v; }
    public void sendOffHandSlotChange() { offhand++; }
}
