package com.ashenrealms.rpg.gui;

import java.util.List;
import java.util.Locale;
import org.junit.jupiter.api.Test;
import static org.bukkit.event.player.PlayerResourcePackStatusEvent.Status.*;
import static org.junit.jupiter.api.Assertions.*;

class FoundryTest {
    @Test void onlyKnownPairsAndLoadedPack() {
        for (int n=1;n<=14;n++) {
            var id=String.format(Locale.ROOT,"floor_%02d",n);
            String model="ashen:mat/"+id;
            assertEquals(model,ForgeIcon.supply(true,"mat_"+id,model).toString());
            assertNull(ForgeIcon.supply(false,"mat_"+id,model));
        }
        for (int n=1;n<=7;n++) {
            String model="ashen:stone/t"+n;
            assertEquals(model,ForgeIcon.supply(true,"stone_t"+n,model).toString());
            assertNull(ForgeIcon.supply(false,"stone_t"+n,model));
        }
        assertNull(ForgeIcon.supply(true,"stone_t1","ashen:stone/t7"));
        assertNull(ForgeIcon.supply(true,"stone_t8","ashen:stone/t8"));
        assertNull(ForgeIcon.supply(true,"mat_floor_15","ashen:mat/floor_15"));
        assertNull(ForgeIcon.supply(true,"mat_floor_01","other:mat/floor_01"));
        assertNull(ForgeIcon.supply(true,"stone_t3",null));
    }

    @Test void readinessDoesNotLeakAcrossPackVersionsOrConnections() {
        var old=RoyalUi.sentinel("sentinel",null);
        assertSame(old,RoyalUi.foundry("",old));
        var next=RoyalUi.foundry("foundry",old);
        assertNotEquals(old.id(),next.id());
        var sessions=new RoyalUi.Packs<Object>();
        Object player=new Object();
        sessions.update(player,old.id(),SUCCESSFULLY_LOADED,true);
        assertFalse(sessions.foundry(player));
        for (var status:List.of(ACCEPTED,DECLINED,FAILED_DOWNLOAD,FAILED_RELOAD,DISCARDED)) {
            sessions.update(player,next.id(),status,true);
            assertFalse(sessions.foundry(player));
            sessions.update(player,next.id(),SUCCESSFULLY_LOADED,true);
            assertTrue(sessions.foundry(player));
            assertFalse(sessions.foundry(new Object()));
            assertTrue(sessions.update(player,next.id(),status,true));
            assertFalse(sessions.foundry(player));
            assertTrue(sessions.compact(player));
        }
        sessions.reset(player);
        sessions.update(player,next.id(),SUCCESSFULLY_LOADED,false);
        assertFalse(sessions.ready(player));
        sessions.update(player,next.id(),SUCCESSFULLY_LOADED,true);
        assertTrue(sessions.forge(player) && sessions.panel(player) && sessions.compact(player));
        sessions.reset(player);
        assertFalse(sessions.foundry(player));
    }

    @Test void previewSlotsDoNotTriggerCraftOrSelectTabs() {
        assertEquals(38,BlacksmithGui.FIRST_PREVIEW);
        assertEquals(42,BlacksmithGui.SECOND_PREVIEW);
        for (int index : List.of(BlacksmithGui.FIRST_PREVIEW,BlacksmithGui.SECOND_PREVIEW)) {
            assertFalse(BlacksmithGui.isActionSlot(index));
            assertTrue(BlacksmithGui.getTabForSlot(index).isEmpty());
        }
        assertTrue(BlacksmithGui.isActionSlot(40));
    }
}
