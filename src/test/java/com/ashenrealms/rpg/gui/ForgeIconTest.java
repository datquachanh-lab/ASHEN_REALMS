package com.ashenrealms.rpg.gui;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.event.player.PlayerResourcePackStatusEvent.Status;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ForgeIconTest {
    private static final UUID HP=RoyalUi.PACK, HQ=RoyalUi.FORGE_PACK;
    private final RoyalUi.Packs<String> clients=new RoyalUi.Packs<>();

    @Test void resolvedModelsCoverEveryRecipeAndRuneOnlyAfterLoad() throws Exception {
        Set<String> ids=new HashSet<>(Set.of("coins"));
        for(String key:List.of("recipes","runes")){
            try(var stream=getClass().getResourceAsStream("/config/"+key+".yml")){
                var yaml=YamlConfiguration.loadConfiguration(new InputStreamReader(Objects.requireNonNull(stream),StandardCharsets.UTF_8));
                for(var row:yaml.getMapList(key))
                    assertTrue(ids.add((String)row.get(key.equals("recipes")?"template-id":"id")));
            }
        }
        assertEquals(25,ids.size());
        for(String id:ids){
            assertNull(ForgeIcon.model(false,id));
            assertEquals("ashen:smith/"+id,ForgeIcon.model(true,id).toString());
        }
        assertNull(ForgeIcon.model(true,null));
        assertNull(ForgeIcon.model(true,"future_template"));
    }

    @Test void noEarlyOptInOrForeignPack() {
        clients.update("p",UUID.randomUUID(),Status.SUCCESSFULLY_LOADED,true);
        assertFalse(clients.ready("p"));
        for(Status status:Status.values()){
            if(status==Status.SUCCESSFULLY_LOADED)continue;
            clients.update("p",HQ,status,true);
            assertFalse(clients.ready("p"));
            clients.update("p",HQ,Status.SUCCESSFULLY_LOADED,true);
            assertTrue(clients.forge("p"));
            assertTrue(clients.update("p",HQ,status,true));
            assertFalse(clients.ready("p"));
        }
    }

    @Test void baseAndExtendedCanBeRemovedIndependently() {
        clients.update("p",HP,Status.SUCCESSFULLY_LOADED,true);
        assertTrue(clients.ready("p"));
        assertFalse(clients.forge("p"));
        clients.update("p",HQ,Status.SUCCESSFULLY_LOADED,true);
        clients.update("p",HP,Status.DECLINED,true);
        assertTrue(clients.forge("p"));
        clients.update("p",HP,Status.SUCCESSFULLY_LOADED,true);
        clients.update("p",HQ,Status.FAILED_DOWNLOAD,true);
        assertTrue(clients.ready("p"));
        assertFalse(clients.forge("p"));
        clients.reset("p");
        assertFalse(clients.ready("p"));
    }

    @Test void sameIdentityDifferentConnectionAndLateStatus() {
        String first=new String("same"), second=new String("same");
        clients.update(first,HQ,Status.SUCCESSFULLY_LOADED,true);
        assertFalse(clients.ready(second));
        clients.reset(first);
        clients.update(second,HP,Status.SUCCESSFULLY_LOADED,true);
        clients.update(first,HQ,Status.SUCCESSFULLY_LOADED,false);
        assertFalse(clients.ready(first));
        assertTrue(clients.ready(second));
        assertFalse(clients.forge(second));
    }
}
