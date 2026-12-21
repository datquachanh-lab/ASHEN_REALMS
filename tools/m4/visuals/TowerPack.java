package com.ashenrealms.valtheravisuals;

import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.file.*;
import java.security.*;
import java.util.HexFormat;

/** Sandbox only. A single immutable payload, no filesystem paths from requests. */
final class TowerPack implements AutoCloseable {
    static final String PIN="80e3f8b337088b83ce2f917fc9f5a026016a616394a73bda321df5f3465640de";
    static boolean permitted(boolean enabled,String bind,boolean online,int count){
        return enabled && "127.0.0.1".equals(bind) && !online && count==161;
    }
    private final HttpServer server;
    private final String url;
    private final byte[] hash;
    String url(){return url;}
    byte[] hash(){return hash.clone();}
    static byte[] read(Path file)throws IOException{
        if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||Files.size(file)!=6794569)
            throw new IOException("Missing or unexpected BetterModel build");
        return Files.readAllBytes(file);
    }
    TowerPack(byte[] bytes)throws IOException,GeneralSecurityException{
        byte[] payload=bytes.clone();
        if(!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(payload)).equals(PIN))
            throw new IOException("Unverified tower pack");
        hash=MessageDigest.getInstance("SHA-1").digest(payload);
        var path="/tower-"+PIN+".zip";
        server=HttpServer.create(new InetSocketAddress("127.0.0.1",0),8);
        url="http://127.0.0.1:"+server.getAddress().getPort()+path;
        server.createContext("/",request->{
            try(request){
                if(!"GET".equals(request.getRequestMethod())||!path.equals(request.getRequestURI().toString())){
                    request.sendResponseHeaders(404,-1);
                    return;
                }
                request.getResponseHeaders().set("Content-Type","application/zip");
                request.sendResponseHeaders(200,payload.length);
                request.getResponseBody().write(payload);
            }
        });
        server.start();
    }
    @Override public void close(){server.stop(0);}
}
