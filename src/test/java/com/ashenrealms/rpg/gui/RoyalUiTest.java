package com.ashenrealms.rpg.gui;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class RoyalUiTest {
    @Test void onlyStyledCoveredViewsCanMuteIcons() {
        for (var type:AshenGuiHolder.GuiType.values()) {
            assertFalse(AshenGuiHolder.coversInventory(type,false,true));
            assertFalse(AshenGuiHolder.coversInventory(type,true,false));
            assertEquals(type==AshenGuiHolder.GuiType.BLACKSMITH || type==AshenGuiHolder.GuiType.PROFILE
                    || type==AshenGuiHolder.GuiType.SKILLS
                    || type==AshenGuiHolder.GuiType.RACE_SELECTION || type==AshenGuiHolder.GuiType.GENDER_SELECTION
                    || type==AshenGuiHolder.GuiType.CLASS_SELECTION,
                    AshenGuiHolder.coversInventory(type,true,true));
        }
    }

    @Test void fitPreservesThePanelProtocolWithoutSubstitutingArchiveHashes() {
        var a=RoyalUi.archive("fit","panel","journal");
        var b=RoyalUi.archive(null,"panel","journal");
        var c=RoyalUi.archive(null,null,"journal");
        assertEquals(RoyalUi.PANEL_PACK,a.id());
        assertEquals(a.id(),b.id());
        assertNotEquals(a.id(),c.id());
        assertEquals("fit",a.url());
        assertEquals("panel",b.url());
        assertEquals("journal",c.url());
        assertEquals("b54edd98e30e07cf6b7050a2ebc4aa0194b43b73",a.sha1());
        assertEquals("365cbfeb9e10cae3019990fe5132b2a784a0b547",b.sha1());
        assertEquals(RoyalUi.JOURNAL_SHA1,c.sha1());
        assertFalse(RoyalUi.offer(RoyalUi.archive(null,null,null).url(),false,false));
        assertFalse(RoyalUi.offer(RoyalUi.archive("","https://example.org/p.zip",null).url(),false,false));
    }

    @Test void onlyThePanelPackGetsTheExtendedForgeAndPortrait() {
        var packs=new RoyalUi.Packs<Object>();
        var player=new Object();
        var success=org.bukkit.event.player.PlayerResourcePackStatusEvent.Status.SUCCESSFULLY_LOADED;
        packs.update(player,RoyalUi.JOURNAL_PACK,success,true);
        assertFalse(packs.panel(player));
        assertEquals(RoyalUi.page(4),RoyalUi.forgeTitle(false));
        packs.update(player,RoyalUi.PANEL_PACK,success,true);
        assertTrue(packs.panel(player) && packs.journal(player) && packs.forge(player));
        var forge=(net.kyori.adventure.text.TextComponent)RoyalUi.forgeTitle(true);
        assertEquals(48,forge.content().length());
        assertEquals(0xfbf2c6,forge.color().value());
        assertEquals(0xfdf1c7,RoyalUi.profileTitle(RoyalUi.page(5),true).color().value());
        assertNull(RoyalUi.profileTitle(null,true));
        packs.update(player,RoyalUi.PANEL_PACK,org.bukkit.event.player.PlayerResourcePackStatusEvent.Status.DISCARDED,true);
        assertFalse(packs.panel(player));
        assertTrue(packs.journal(player));
    }

    @Test void journalLayoutRequiresItsOwnSuccessfulLoad() {
        var packs=new RoyalUi.Packs<Object>();
        Object session=new Object();
        var loaded=org.bukkit.event.player.PlayerResourcePackStatusEvent.Status.SUCCESSFULLY_LOADED;
        packs.update(session,RoyalUi.FORGE_PACK,loaded,true);
        assertFalse(packs.journal(session));
        packs.update(session,RoyalUi.JOURNAL_PACK,loaded,true);
        assertTrue(packs.journal(session));
        assertTrue(packs.forge(session));
        assertFalse(packs.ready(new Object()));
        assertTrue(packs.update(session,RoyalUi.JOURNAL_PACK,
                org.bukkit.event.player.PlayerResourcePackStatusEvent.Status.DISCARDED,true));
        assertFalse(packs.journal(session));
        assertTrue(packs.forge(session));
        packs.reset(session);
        assertFalse(packs.ready(session));
    }
    @Test void optionalOfferNeverCompetesWithExistingPackOrR4() {
        var local="http://127.0.0.1:25871/AshenRoyalForge.zip";
        assertTrue(RoyalUi.offer(local,false,false));
        assertTrue(RoyalUi.offer("https://example.org/royal.zip",false,false));
        assertFalse(RoyalUi.offer(local,true,false));
        assertFalse(RoyalUi.offer(local,false,true));
        assertEquals(20,java.util.HexFormat.of().parseHex(RoyalUi.JOURNAL_SHA1).length);
    }
    @Test void absentOrInvalidSourceKeepsBasicMenu() {
        assertFalse(RoyalUi.offer(null,false,false));
        for (var url:java.util.List.of("", " ", "http://example.org/x", "file:///a", "https://bad host/",
                "http://127.0.0.1.example.org/x", "https://user@example.org/x", "https://example.org/#x"))
            assertFalse(RoyalUi.offer(url,false,false),url);
    }
    @Test void overlayTilesReturnToTheirColumnWithoutCumulativeDrift() {
        for(int page=0;page<6;page++) {
            String s=((net.kyori.adventure.text.TextComponent)RoyalUi.page(page)).content();
            assertEquals(page<3?16:24,s.length());
            int x=32;
            for(int i=0;i<s.length();i+=2) {
                x+=s.charAt(i)-0xe100;
                assertEquals((i/2)%4*56,x);
                assertEquals(0xe300+12*page+i/2,s.charAt(i+1));
                x+=57;
            }
        }
    }
    @Test void identitiesRetainTheirV5PortraitOrder() {
        assertEquals("HUMAN HIGH_ELF DWARF DRAKARI BEASTFOLK UMBRAKIN SERAPHIM",
            String.join(" ",java.util.Arrays.stream(com.ashenrealms.rpg.race.Race.values()).map(Enum::name).toList()));
    }
}
