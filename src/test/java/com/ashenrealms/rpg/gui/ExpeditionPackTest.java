package com.ashenrealms.rpg.gui;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.bukkit.event.player.PlayerResourcePackStatusEvent.Status.*;
import static org.junit.jupiter.api.Assertions.*;

class ExpeditionPackTest {
    private static final String URL="https://assets.example.org/ash/pack.zip";
    @Test void onlyExplicitNonConflictingOffer(){
        assertEquals(URL,ExpeditionPack.endpoint(URL,false,false));
        assertNull(ExpeditionPack.endpoint(null,false,false));
        assertNull(ExpeditionPack.endpoint(URL,true,false));
        assertNull(ExpeditionPack.endpoint(URL,false,true));
        assertTrue(RoyalUi.offer(URL,false,false));
        assertTrue(RoyalUi.supportsSteps(RoyalUi.HUNT_SHA1));
        assertEquals(20,java.util.HexFormat.of().parseHex(ExpeditionPack.SHA1).length);
    }
    @ParameterizedTest @ValueSource(strings={"","http://example.org/p","https://localhost/x","https://127.0.0.1/x",
        "https://example.org/p?private","https://u@example.org/p","https://example.org/p#section",
        "https://example.org/","https://example.org:67000/x","file:///pack","https://[::1]/x","bad url"})
    void invalidEndpoints(String url){assertNull(ExpeditionPack.endpoint(url,false,false));}

    @Test void statusIsBoundToTheOfferedConnection(){
        var sessions=new ExpeditionPack.Sessions<String>();
        var a=new String("player");var reconnect=new String("player");
        assertFalse(sessions.accept(a,SUCCESSFULLY_LOADED));
        assertTrue(sessions.begin(a));
        assertFalse(sessions.begin(a));
        assertFalse(sessions.accept(reconnect,SUCCESSFULLY_LOADED));
        var loaded=new RoyalUi.Packs<String>();
        for(var status:java.util.List.of(ACCEPTED,DOWNLOADED,SUCCESSFULLY_LOADED,DISCARDED)){
            assertTrue(sessions.accept(a,status));
            loaded.update(a,RoyalUi.REGALIA_PACK,status,true);
            assertEquals(status==SUCCESSFULLY_LOADED,loaded.regalia(a));
        }
        assertFalse(sessions.accept(a,SUCCESSFULLY_LOADED));
        assertTrue(sessions.begin(reconnect));
        sessions.remove(reconnect);
        assertFalse(sessions.accept(reconnect,SUCCESSFULLY_LOADED));
    }
    @Test void rejectLateSuccessAfterDeclineOrError(){
        var sessions=new ExpeditionPack.Sessions<Object>();
        var a=new Object();
        for(var failure:java.util.List.of(DECLINED,FAILED_DOWNLOAD,FAILED_RELOAD,INVALID_URL,DISCARDED)){
            assertTrue(sessions.begin(a));
            assertTrue(sessions.accept(a,failure));
            assertFalse(sessions.accept(a,SUCCESSFULLY_LOADED));
        }
        sessions.begin(a);
        sessions.clear();
        assertFalse(sessions.accept(a,SUCCESSFULLY_LOADED));
    }
}
