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
    private volatile Revision current;

    private final String regaliaUrl;
    String regaliaUrl() { return regaliaUrl; }

    R4Pack(int port) throws IOException { this(port,null); }

    static byte[] badge(byte[] base, String race, String role) throws IOException {
        var skin=javax.imageio.ImageIO.read(new ByteArrayInputStream(base));
        try (var in=R4Pack.class.getResourceAsStream("/r4_badges/"+race+"_"+role+".png")) {
            if (in==null || skin==null || skin.getWidth()!=512 || skin.getHeight()!=512)
                throw new IOException("Invalid skin or badge");
            var patch=javax.imageio.ImageIO.read(in);
            if (patch==null || patch.getWidth()!=64 || patch.getHeight()!=40) throw new IOException("Invalid badge");
            // Jacket front UV. Do not change the face, hair, cape or arm layout.
            var paint=skin.createGraphics();
            try { paint.drawImage(patch,160,292,null); } finally { paint.dispose(); }
        }
        var out=new ByteArrayOutputStream();
        javax.imageio.ImageIO.write(skin,"png",out);
        return out.toByteArray();
    }

    R4Pack(int port,byte[] regalia) throws IOException {
        for (Race race : Race.values()) {
            for (var gender : R4Roster.Gender.values()) {
                for (boolean slim : new boolean[]{false, true}) {
                    String key = new R4Roster.Look(race, gender).asset(slim);
                    try (var in = R4Pack.class.getResourceAsStream(key)) {
                        if (in == null) throw new FileNotFoundException(key);
                        byte[] original=in.readAllBytes();
                        assets.put(key,original);
                        for (var role:com.ashenrealms.rpg.classes.PlayerClass.values())
                            assets.put(key+"#"+role.getId(),badge(original,race.getId(),role.getId()));
                    }
                }
            }
        }
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", port), 8);
        regaliaUrl=regalia==null?null:"http://127.0.0.1:"+server.getAddress().getPort()+"/regalia.zip";
        if (regalia!=null) server.createContext("/regalia.zip",request -> {
            try(request) {
                if (!"GET".equals(request.getRequestMethod()) || !"/regalia.zip".equals(request.getRequestURI().getRawPath())) {
                    request.sendResponseHeaders(404,-1);
                    return;
                }
                request.getResponseHeaders().set("Content-Type","application/zip");
                request.sendResponseHeaders(200,regalia.length);
                request.getResponseBody().write(regalia);
            }
        });
        server.createContext("/", request -> {
            try (request) {
                Revision r = current;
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

    Revision publish(R4Roster roster) throws IOException {
        if (roster.slots().isEmpty()) {
            current = null;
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
                put(zip, R4Roster.path(slot), assets.get(entry.getValue().key(R4Roster.slim(slot))));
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
        current = new Revision(UUID.randomUUID(), url, hash, data);
        return current;
    }

    public void close() {
        current = null;
        server.stop(0);
    }
}
