package com.ashenrealms.rpg.gui;
import org.bukkit.event.player.PlayerResourcePackStatusEvent.Status;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class RegaliaStatusTest {
    @Test void requiresExactArchiveAndLiveSession() {
        var packs=new RoyalUi.Packs<Object>();
        var a=new Object();var b=new Object();
        packs.update(a,RoyalUi.FOUNDRY_PACK,Status.SUCCESSFULLY_LOADED,true);
        assertFalse(packs.regalia(a));
        packs.update(a,RoyalUi.REGALIA_PACK,Status.ACCEPTED,true);
        assertFalse(packs.regalia(a));
        packs.update(a,RoyalUi.REGALIA_PACK,Status.SUCCESSFULLY_LOADED,true);
        assertTrue(packs.foundry(a)&&packs.compact(a)&&packs.regalia(a));
        assertFalse(packs.regalia(b));
        packs.update(a,RoyalUi.REGALIA_PACK,Status.FAILED_DOWNLOAD,true);
        assertFalse(packs.regalia(a));
        assertTrue(packs.foundry(a));
        packs.reset(a);
        packs.update(b,RoyalUi.REGALIA_PACK,Status.DECLINED,true);
        assertFalse(packs.ready(a)||packs.ready(b));
    }
}
