package com.ashenrealms.valtheravisuals;

import java.io.IOException;
import java.nio.file.*;
import java.net.*;
import java.security.*;
import java.util.*;

final class TowerPackCheck {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        check(!TowerPack.permitted(false,"127.0.0.1",false,161));
        check(!TowerPack.permitted(true,"0.0.0.0",false,161));
        check(!TowerPack.permitted(true,"127.0.0.1",true,161));
        check(!TowerPack.permitted(true,"127.0.0.1",false,160));
        check(TowerPack.permitted(true,"127.0.0.1",false,161));
        byte[] bytes=TowerPack.read(Path.of(args[0]));
        byte[] original=bytes.clone();
        bytes[123]^=1;
        try(var bad=new TowerPack(bytes)){throw new AssertionError("tampered content");}
        catch(IOException expected){check(expected.getMessage().startsWith("Unverified"));}
        bytes[123]^=1;
        String url;
        try(var t=new TowerPack(bytes)){
            url=t.url();
            check(url.startsWith("http://127.0.0.1:"));
            bytes[123]^=1;
            t.hash()[0]^=1;
            check(Arrays.equals(t.hash(),MessageDigest.getInstance("SHA-1").digest(original)));
            for(String suffix:List.of("","?path=other","/other","")){
                var c=(HttpURLConnection)URI.create(url+suffix).toURL().openConnection(Proxy.NO_PROXY);
                c.setConnectTimeout(2000);c.setReadTimeout(3000);
                if(suffix.isEmpty()){
                    check(c.getResponseCode()==200&&c.getContentLength()==original.length);
                    try(var in=c.getInputStream()){check(Arrays.equals(in.readAllBytes(),original));}
                }else check(c.getResponseCode()==404);
                c.disconnect();
            }
        }
        try(var in=URI.create(url).toURL().openConnection(Proxy.NO_PROXY).getInputStream()){
            throw new AssertionError("endpoint still accepting");
        }catch(ConnectException expected){}
        System.out.println("tower-pack-verified "+TowerPack.PIN);
    }
}
