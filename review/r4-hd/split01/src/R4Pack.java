package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.race.Race;
import com.sun.net.httpserver.HttpServer;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import java.util.zip.*;

/** Local trial only. No filesystem serving and no player names/IDs in the pack. */
final class R4Pack implements AutoCloseable {
    record Revision(UUID id, String url, byte[] hash, byte[] zip) {}

    private final Map<String, byte[]> assets = new HashMap<>();
    private final HttpServer server;
    private final Map<UUID,Revision> active = new java.util.concurrent.ConcurrentHashMap<>();
    void forget(UUID viewer) { active.remove(viewer); }

    R4Pack(int port) throws IOException {
        for (Race race : Race.values()) {
            for (var gender : R4Roster.Gender.values()) {
                for (boolean slim : new boolean[]{false, true}) {
                    String key = new R4Roster.Look(race, gender).asset(slim);
                    try (var in = R4Pack.class.getResourceAsStream(key)) {
                        if (in == null) throw new FileNotFoundException(key);
                        assets.put(key, in.readAllBytes());
                    }
                }
            }
        }
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", port), 8);
        server.createContext("/", request -> {
            try (request) {
                Revision r = null;
                for (var candidate : active.values()) {
                    if (request.getRequestURI().getRawPath().equals(URI.create(candidate.url).getPath())) {
                        r = candidate;
                        break;
                    }
                }
                if (r == null || !request.getRequestMethod().equals("GET")
                        || !request.getRequestURI().getRawPath().equals(URI.create(r.url).getPath())) {
                    request.sendResponseHeaders(404, -1);
                    return;
                }
                request.getResponseHeaders().set("Content-Type", "application/zip");
                request.sendResponseHeaders(200, r.zip.length);
                request.getResponseBody().write(r.zip);
            }
        });
        server.start();
    }

    private static void put(ZipOutputStream zip, String name, byte[] bytes) throws IOException {
        ZipEntry entry = new ZipEntry(name);
        entry.setTime(0);
        zip.putNextEntry(entry);
        zip.write(bytes);
        zip.closeEntry();
    }

    Revision publish(UUID viewer,R4Roster roster) throws IOException {
        if (roster.slots().isEmpty()) {
            forget(viewer);
            return null;
        }
        var buffer = new ByteArrayOutputStream();
        try (var zip = new ZipOutputStream(buffer)) {
            zip.setLevel(Deflater.NO_COMPRESSION);
            put(zip, "pack.mcmeta", """
                    {"pack":{"pack_format":46,"description":"ASHEN REALMS • R4 HD"}}
                    """.getBytes(StandardCharsets.UTF_8));
            for (var entry : roster.slots().entrySet()) {
                int slot = entry.getKey();
                put(zip, R4Roster.path(slot), assets.get(entry.getValue().asset(R4Roster.slim(slot))));
            }
        }
        byte[] data = buffer.toByteArray();
        byte[] hash;
        try {
            hash = MessageDigest.getInstance("SHA-1").digest(data);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
        String url = "http://127.0.0.1:" + server.getAddress().getPort() + "/" + HexFormat.of().formatHex(hash) + ".zip";
        Revision result = new Revision(UUID.randomUUID(), url, hash, data);
        active.put(viewer,result);
        return result;
    }

    public void close() {
        active.clear();
        server.stop(0);
    }
}
