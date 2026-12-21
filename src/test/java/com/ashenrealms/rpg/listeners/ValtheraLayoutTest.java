package com.ashenrealms.rpg.listeners;

import java.nio.file.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;
import com.ashenrealms.rpg.world.valthera.*;
import com.ashenrealms.rpg.world.valthera.Valthera.Point;

class ValtheraLayoutTest {
    @TempDir Path dir;
    Path file(String yaml)throws Exception{return Files.writeString(dir.resolve("valthera-layout.yml"),yaml);}
    String msg(Valthera v,int done){
        return ValtheraGivers.guide(v,new ValtheraJournal.Visit(done,null,Map.of(),0,0,5,8,false));
    }
    static final String LAYOUT="""
            guardian: [610, 81, 610]
            npcs:
              npc_world_01_quest: [75, 65, 169]
              npc_world_01_gatekeeper: [87, 66, 215]
              npc_world_01_blacksmith: [103, 67, 171]
            lairs:
              valthera_gilded_warhound: [-411, 71, 254]
            hunts:
              - [200, -120, 330, 11]
              - [350, -120, 480, 11]
              - [500, -120, 630, 11]
              - [650, -120, 780, 11]
              - [200, 50, 330, 180]
              - [350, 50, 480, 180]
            first_hunt: [260, -53]
            """;
    @Test void relocationChangesGameplayAndDialogueTogether()throws Exception{
        var v=Valthera.load(file(LAYOUT));
        assertTrue(msg(v,0).contains("75, 65, 169"));
        assertTrue(msg(v,1).contains("X 260, Z -53"));
        assertTrue(msg(v,2).contains("103, 67, 171"));
        assertTrue(msg(v,3).contains("-411, 71, 254"));
        assertTrue(msg(v,3).contains("87, 66, 215"));
        assertTrue(msg(v,4).contains("610, 81, 610"));
        assertEquals(Warhound.ID,v.territory(new Point(-411,254)).mob());
        assertNull(v.territory(new Point(-340,260)));
        assertTrue(v.inArena(new Point(610,610)));
        assertFalse(v.inArena(new Point(480,480)));
        assertNull(v.zone(new Point(-10,10)));
        assertEquals(Valthera.Hunt.COAST,v.hunt(new Point(330,11)));
        assertNull(v.zone(new Point(331,11)));
        assertEquals(Valthera.Hunt.GRAVEYARD,v.hunt(new Point(501,0)));
        assertEquals(Valthera.Hunt.HIGHLANDS,v.hunt(new Point(250,100)));
        assertEquals(Valthera.load().registry(),v.registry());
    }
    @Test void gateFollowsWaystoneAndStaysInsideCity() throws Exception {
        var v=Valthera.load(file("npcs: {npc_world_01_waystone: [68, 78, 175]}"));
        assertEquals(new Valthera.Waystone(68,78,175),v.waystone());
        var edge=file("npcs: {npc_world_01_waystone: [215, 66, 175]}");
        assertThrows(IllegalArgumentException.class,()->Valthera.load(edge));
    }

    @Test void absentFilePreservesDefault() throws Exception {
        var v=Valthera.load(dir.resolve("missing.yml"));
        assertEquals(Valthera.load().givers(),v.givers());
        assertEquals(new Point(-10,10),v.firstHunt());
    }
    @Test void protectOtherSettings() throws Exception {
        for(var bad:List.of("loot: 1","guardian: [0.5,66,10]","guardian: [0, 330, 0]",
                "lairs: {unknown: [12, 60, 40]}","npcs: {npc_world_01_quest: [-999,66,999]}",
                "npcs: {npc_world_01_quest: [95,66,175]}","guardian: [95,74,174]",
                "guardian: [260,72,320]","first_hunt: [95,175]","hunts: []",
                LAYOUT.replace("[350, -120, 480, 11]","[210, -120, 390, 11]"),
                LAYOUT.replace("330, 11","290, 11"),
                LAYOUT.replace("350, 50, 480, 180","40, 130, 150, 235"))){
            var path=file(bad);
            assertThrows(IllegalArgumentException.class,()->Valthera.load(path),bad);
        }
    }
    @Test void duplicateKeysFailClosed() throws Exception {
        var path=file("first_hunt: [-10, 10]\nfirst_hunt: [-12, 10]");
        assertThrows(org.yaml.snakeyaml.error.YAMLException.class,()->Valthera.load(path));
    }
}
