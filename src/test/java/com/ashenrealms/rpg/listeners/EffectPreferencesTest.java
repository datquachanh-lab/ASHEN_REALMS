package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.EffectPreferences.Mode.*;

class EffectPreferencesTest {
    final EffectPreferences settings=new EffectPreferences();
    final SessionKey a=new SessionKey(UUID.randomUUID(),1), b=new SessionKey(UUID.randomUUID(),1);

    @Test void viewerSelectionIsIndependentOfCaster() {
        settings.command(a,new String[]{"effects","LIGHT"});
        assertFalse(settings.mode(a).own());
        assertFalse(settings.mode(a).allies());
        assertFalse(settings.mode(a).enemies());
        assertTrue(settings.mode(b).allies());
        settings.command(b,new String[]{"effects","solo"});
        assertTrue(settings.mode(b).own());
        assertTrue(settings.mode(b).enemies());
        assertFalse(settings.mode(b).allies());
        assertEquals(LIGHT,settings.mode(a));
        settings.command(a,new String[]{"effects","full"});
        assertTrue(settings.mode(a).allies());
        assertTrue(settings.mode(a).own());
        assertTrue(settings.mode(a).enemies());
    }

    @Test void sessionChangeAndLateQuit() {
        settings.command(a,new String[]{"effects","light"});
        var next=new SessionKey(a.uuid(),2);
        assertEquals(FULL,settings.mode(next));
        settings.command(next,new String[]{"effects","solo"});
        settings.quit(a);
        assertEquals(SOLO,settings.mode(next));
        assertEquals(FULL,settings.mode(a));
        settings.clear();
        assertEquals(FULL,settings.mode(next));
    }

    @Test void usageAndInvalidArgumentsNeverChangeVisibility() {
        settings.command(a,new String[]{"effects","solo"});
        assertTrue(settings.command(a,new String[]{"effects"}).contains(SOLO.description));
        settings.command(a,new String[]{"effects","disable"});
        settings.command(a,new String[]{"effects","light","someone"});
        assertEquals(SOLO,settings.mode(a));
        var zero=new SessionKey(b.uuid(),0);
        settings.command(zero,new String[]{"effects","light"});
        assertEquals(FULL,settings.mode(zero));
    }
}
