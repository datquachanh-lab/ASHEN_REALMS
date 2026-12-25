package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.character.*;
import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.resources.*;
import java.util.*;
import net.kyori.adventure.text.TextComponent;
import org.bukkit.event.player.PlayerResourcePackStatusEvent.Status;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class CompactProfileTest {
    @Test void compactRequiresSuccessfulLoadForThisSession() {
        var packs = new RoyalUi.Packs<Object>();
        var p = new Object();
        var offer = RoyalUi.archive("compact","guide",null,null,null);
        assertEquals("compact",offer.url());
        assertEquals(RoyalUi.COMPACT_PACK,offer.id());
        assertEquals(RoyalUi.archive("guide",null,null,null),RoyalUi.archive(null,"guide",null,null,null));
        packs.update(p,offer.id(),Status.ACCEPTED,true);
        assertFalse(packs.ready(p));
        packs.update(p,offer.id(),Status.SUCCESSFULLY_LOADED,true);
        assertTrue(packs.compact(p) && packs.panel(p) && packs.forge(p) && packs.journal(p));
        assertFalse(packs.compact(new Object()));
        packs.update(p,RoyalUi.PANEL_PACK,Status.SUCCESSFULLY_LOADED,true);
        assertTrue(packs.update(p,offer.id(),Status.DISCARDED,true));
        assertFalse(packs.compact(p));
        assertTrue(packs.panel(p));
        packs.reset(p);
        assertFalse(packs.ready(p));
    }

    @Test void fullNameAndNextFieldRemainAligned() {
        UUID id = UUID.randomUUID();
        var stats = CharacterStats.calculate(id,BaseStats.defaults(),List.of(),List.of(),null);
        var pool = new ResourceSnapshot(id,Map.of(ResourceType.HP,50.),Map.of(ResourceType.HP,100.));
        for (int length=14;length<=17;length++) {
            String name="W".repeat(length);
            var d=CharacterData.createNew(id,name,Race.HUMAN,1,0L).withIdentity(1L,CharacterGender.MALE);
            var old=RoyalUi.profile(d,stats,pool);
            var compact=RoyalUi.profile(d,stats,pool,true);
            if(length==14) assertEquals(old,compact);
            else assertNull(old);
            if(length>16) { assertNull(compact); continue; }
            String content=((TextComponent)compact).content();
            assertEquals(length,content.chars().filter(c->c==0xe400+'W'-32).count());
            assertEquals(length>14?16:0,content.chars().filter(c->c==0xe390).count());
            assertEquals(name,d.getUsername());
        }
    }
}
