package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DeathDurability.*;
import com.ashenrealms.rpg.items.WeaponCustody;
import java.util.*;
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class DeathWindowTest {
    final DeathWindow events = new DeathWindow();
    final UUID owner = UUID.randomUUID(), world = UUID.randomUUID();
    final SessionKey key = new SessionKey(owner,11);

    Snapshot capture(String cause, boolean routed) {
        var s = new Snapshot(owner,1,11,UUID.randomUUID(),world,cause,routed,false,State.NO_WEAPON,null,-1);
        events.captureAtDeathClaim(s);
        return s;
    }

    @Test void routedCoreAndNativeShareOneTokenPerLife() {
        var routed = capture("ENTITY_ATTACK",true);
        capture("CUSTOM",false);
        assertEquals(routed,events.confirm(key,world,true,false,false));
        capture("FALL",false);
        assertNull(events.confirm(key,world,true,false,false));
        events.retire(key);
        var next = capture("FALL",false);
        assertEquals(next,events.confirm(key,world,true,false,false));
    }

    @Test void causesKeepPolicyAndXpExemptionAreIndependent() {
        for (String cause : List.of("ENTITY_ATTACK","PROJECTILE","VOID","FALL","DROWNING"))
            for (boolean keep : List.of(true,false)) {
                events.retire(key);
                var input = capture(cause,false);
                var result = events.confirm(key,world,true,false,keep);
                assertEquals(input.token(),result.token());
                assertEquals(cause,result.cause());
                assertEquals(keep,result.keepInventory());
                assertFalse(result.routed());
            }
    }

    @Test void cancelledOutsideWorldStaleAndUnconfirmedAreIgnored() {
        capture("CUSTOM",true);
        assertNull(events.confirm(key,world,true,true,false));
        capture("ENTITY_ATTACK",false);
        assertNull(events.confirm(key,world,false,false,true));
        capture("VOID",false);
        assertNull(events.confirm(key,UUID.randomUUID(),true,false,true));
        capture("FALL",false);
        assertNull(events.confirm(new SessionKey(owner,12),world,true,false,false));
        events.discard(key);
        assertNull(events.confirm(key,world,true,false,false));
    }

    @Test void ownerPickupNonownerLossDuplicateAndStaleSession() {
        var w = new WeaponCustody(owner,1,11,8,UUID.randomUUID(),"greatsword",0);
        assertTrue(DeathWindow.sameCustody(w,w,owner,1,11,1));
        assertFalse(DeathWindow.sameCustody(w,null,owner,1,11,0));
        assertFalse(DeathWindow.sameCustody(w,w,owner,1,11,2));
        assertFalse(DeathWindow.sameCustody(w,w,UUID.randomUUID(),1,11,1));
        assertFalse(DeathWindow.sameCustody(w,w,owner,2,11,1));
        assertFalse(DeathWindow.sameCustody(w,w,owner,1,12,1));
        var moved = new WeaponCustody(owner,1,11,9,w.id(),w.template(),0);
        assertFalse(DeathWindow.sameCustody(w,moved,owner,1,11,1));
    }

    @Test void missingWrongAndStalePdcAndAlreadyAdvanced() {
        var tags = new WeaponMetadataTest();
        tags.setup();
        tags.tags.remove("item_revision");
        assertThrows(IllegalStateException.class,()->PaperAssetResolver.compareAndSet(tags.pdc,tags.held,1));
        tags.setup();
        tags.tags.put("character_generation",2L);
        assertThrows(IllegalStateException.class,()->PaperAssetResolver.compareAndSet(tags.pdc,tags.held,1));
        tags.setup();
        var original = new HashMap<>(tags.tags);
        PaperAssetResolver.compareAndSet(tags.pdc,tags.held,1);
        original.put("item_revision",1);
        assertEquals(original,tags.tags);
        assertThrows(IllegalStateException.class,()->PaperAssetResolver.compareAndSet(tags.pdc,tags.held,1));
        assertEquals(original,tags.tags);
        assertFalse(tags.tags.containsKey("protected"));
    }
}
