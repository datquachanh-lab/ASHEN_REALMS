package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.appearance.R4Roster.Gender;
import com.ashenrealms.rpg.appearance.R4Roster.Look;
import com.ashenrealms.rpg.race.Race;
import org.junit.jupiter.api.Test;
import java.io.*;
import java.net.*;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.ZipInputStream;
import static org.junit.jupiter.api.Assertions.*;

class R4RosterTest {
    private final UUID a = offline("AshenTester1"), b = offline("AshenTester2");
    private final Look human = new Look(Race.HUMAN, Gender.MALE);
    private final Look dwarf = new Look(Race.DWARF, Gender.FEMALE);

    private static UUID offline(String name) {
        return UUID.nameUUIDFromBytes(("OfflinePlayer:" + name).getBytes(StandardCharsets.UTF_8));
    }

    @Test void runtimeAnchorsAndNegativeHashes() {
        assertTrue(R4Roster.path(R4Roster.slot(a)).endsWith("/wide/noor.png"));
        assertTrue(R4Roster.path(R4Roster.slot(b)).endsWith("/slim/alex.png"));
        assertEquals(17, R4Roster.slot(new UUID(0, 0xffffffffL)));
    }

    @Test void genderCannotLeakAcrossRecreatedCharacters() {
        for (Gender gender : Gender.values()) {
            assertEquals(gender, Gender.stored(gender.encode(123), 123).orElseThrow());
            assertTrue(Gender.stored(gender.encode(123), 124).isEmpty());
        }
        assertTrue(Gender.stored("123/other", 123).isEmpty());
        assertTrue(Gender.stored(null, 123).isEmpty());
    }

    @Test void collisionNeverPicksAWinner() {
        var users = new HashMap<UUID, Optional<Look>>();
        users.put(a, Optional.of(human));
        users.put(b, Optional.of(dwarf));
        UUID c = new UUID(0, R4Roster.slot(a));
        assertNotEquals(a, c);
        users.put(c, Optional.empty());
        assertEquals(Map.of(0, dwarf), R4Roster.resolve(users).slots());
        users.put(c, Optional.of(dwarf));
        assertEquals(Set.of(14), R4Roster.resolve(users).conflicts());
        assertEquals(Map.of(0, dwarf), R4Roster.resolve(users).slots());
        users.put(c, Optional.of(human));
        assertTrue(R4Roster.resolve(users).conflicts().isEmpty());
        users.remove(c);
        assertEquals(Map.of(0, dwarf, 14, human), R4Roster.resolve(users).slots());
    }

    @Test void everyCombinationUsesCorrectBytesForBothArmTypes() throws Exception {
        try (var pack = new R4Pack(0)) {
            var assets = new HashSet<String>();
            for (Race race : Race.values()) for (Gender gender : Gender.values()) {
                var look = new Look(race, gender);
                var revision = pack.publish(R4Roster.resolve(Map.of(a, Optional.of(look), b, Optional.of(look))));
                var entries = new HashMap<String,byte[]>();
                try (var zip = new ZipInputStream(new ByteArrayInputStream(revision.zip()))) {
                    for (var item = zip.getNextEntry(); item != null; item = zip.getNextEntry())
                        entries.put(item.getName(), zip.readAllBytes());
                }
                assertEquals(3, entries.size());
                for (int slot : List.of(0,14)) {
                    String texture = look.asset(slot == 0);
                    try (var in = getClass().getResourceAsStream(texture)) {
                        byte[] result = entries.get(R4Roster.path(slot));
                        assertArrayEquals(in.readAllBytes(), result);
                        assets.add(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(result)));
                    }
                }
            }
            assertEquals(28, assets.size());
        }
    }

    @Test void staleUrlsAreRevokedAndHashMatchesDownload() throws Exception {
        try (var pack = new R4Pack(0)) {
            var roster = R4Roster.resolve(Map.of(a, Optional.of(human), b, Optional.of(dwarf)));
            var revision = pack.publish(roster);
            var req = HttpRequest.newBuilder(URI.create(revision.url())).GET().build();
            try (var http = HttpClient.newHttpClient()) {
                var result = http.send(req, HttpResponse.BodyHandlers.ofByteArray());
                assertEquals(200, result.statusCode());
                assertArrayEquals(revision.hash(), MessageDigest.getInstance("SHA-1").digest(result.body()));
                assertArrayEquals(revision.hash(), pack.publish(roster).hash());
                pack.publish(R4Roster.resolve(Map.of()));
                assertEquals(404, http.send(req, HttpResponse.BodyHandlers.discarding()).statusCode());
            }
        }
    }
}
