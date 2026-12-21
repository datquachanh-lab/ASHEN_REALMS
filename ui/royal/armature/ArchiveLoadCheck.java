package com.ashenrealms.rpg.appearance;

import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.security.*;
import java.util.HexFormat;

/** From the startup file gate to the bytes of the optional localhost offer. */
public final class ArchiveLoadCheck {
    public static void main(String[] args) throws Exception {
        Path plugin = Path.of(args[0]).toRealPath();
        for (var cls : new Class<?>[]{R4Appearance.class,R4Pack.class}) {
            Path loaded = Path.of(cls.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
            if (!plugin.equals(loaded)) throw new AssertionError(loaded);
        }
        for (int i=1;i<args.length;i++) {
            Path file=Path.of(args[i]);
            var verified=R4Appearance.loadRegalia(file);
            try (var pack=new R4Pack(0,verified.bytes())) {
                var uri=URI.create(pack.regaliaUrl());
                if (!"127.0.0.1".equals(uri.getHost())) throw new AssertionError(uri);
                var http=(HttpURLConnection)uri.toURL().openConnection(Proxy.NO_PROXY);
                http.setInstanceFollowRedirects(false);
                http.setConnectTimeout(5000);
                http.setReadTimeout(15000);
                try {
                    if(http.getResponseCode()!=200 || http.getContentLengthLong()!=verified.bytes().length)
                        throw new AssertionError("HTTP length");
                    var digest=MessageDigest.getInstance("SHA-1");
                    try(var body=http.getInputStream();var disk=Files.newInputStream(file)) {
                        byte[] chunk=new byte[65536],expected=new byte[chunk.length];
                        int offset=0;
                        for(int n;(n=body.read(chunk))!=-1;){
                            if(disk.readNBytes(expected,0,n)!=n ||
                               !java.util.Arrays.equals(chunk,0,n,expected,0,n))throw new AssertionError(offset);
                            digest.update(chunk,0,n);
                            offset+=n;
                        }
                        if(offset!=verified.bytes().length || disk.read()!=-1)throw new AssertionError(offset);
                    }
                    String sha=HexFormat.of().formatHex(digest.digest());
                    if(!sha.equals(verified.sha1()))throw new AssertionError(sha);
                    System.out.println("OK "+file+" bytes="+verified.bytes().length+" SHA1="+sha);
                } finally {http.disconnect();}
            }
        }
    }
}
