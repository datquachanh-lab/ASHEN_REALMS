package com.ashenrealms.rpg.gui;

import java.net.URI;
import java.util.*;
import org.bukkit.event.player.PlayerResourcePackStatusEvent.Status;

/** One optional, immutable Regalia + BetterModel pack per client connection. */
public final class ExpeditionPack {
    public static final String SHA1="29463d93ac30f42ebf909b0dc4be39e5506e6100";
    private static final String MAPFIX_SHA1="89e39b50fb91e93fd8afc38ca8d3dc456c5db297";
    private ExpeditionPack(){}

    /** Only the explicitly named, pinned NDC archive opts in. Preserve existing custom URLs. */
    public static String clientHash(String url){
        if(url==null || !url.equals(endpoint(url,false,false)))
            throw new IllegalArgumentException("Expected a validated Expedition endpoint");
        return URI.create(url).getRawPath().endsWith("/AshenExpedition132_mapfix.zip")?MAPFIX_SHA1:SHA1;
    }
    public static String endpoint(String value,boolean serverPack,boolean dynamicR4){
        if(serverPack || dynamicR4 || value==null || value.isBlank())return null;
        try{
            URI uri=URI.create(value);
            if(!"https".equalsIgnoreCase(uri.getScheme()) || uri.getHost()==null ||
                 uri.getRawQuery()!=null || uri.getRawFragment()!=null || uri.getRawUserInfo()!=null ||
                 uri.getPort()>65535 || uri.getPort()==0 || uri.getRawPath().length()<2 ||
                 uri.getHost().equalsIgnoreCase("localhost") || uri.getHost().startsWith("127.") ||
                 uri.getHost().contains(":"))return null;
            return uri.toASCIIString();
        }catch(IllegalArgumentException invalid){return null;}
    }

    /** A server.properties pack owns its own UUID. Associate only pinned content with Royal UI. */
    public record ServerPack(UUID id,String hash){
        public boolean recognized(){
            return id!=null && (MAPFIX_SHA1.equalsIgnoreCase(hash) || SHA1.equalsIgnoreCase(hash)
                    || RoyalUi.NDC_SHA1.equalsIgnoreCase(hash) || RoyalUi.HUNT_SHA1.equalsIgnoreCase(hash));
        }
        public boolean matches(UUID received){return recognized() && id.equals(received);}
    }

    static final class Sessions<P>{
        private final Set<P> offers=Collections.newSetFromMap(new IdentityHashMap<>());
        boolean begin(P p){return offers.add(p);}
        boolean accept(P p,Status status){
            if(!offers.contains(p))return false;
            switch(status){
                case ACCEPTED,DOWNLOADED,SUCCESSFULLY_LOADED -> {}
                default -> offers.remove(p);
            }
            return true;
        }
        void clear(){offers.clear();}
        void remove(P p){offers.remove(p);}
    }
}
