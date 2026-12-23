package com.ashenrealms.rpg.gui;

import java.net.URI;
import java.util.*;
import org.bukkit.event.player.PlayerResourcePackStatusEvent.Status;

/** One optional, immutable Regalia + BetterModel pack per client connection. */
public final class ExpeditionPack {
    public static final String SHA1="29463d93ac30f42ebf909b0dc4be39e5506e6100";
    private ExpeditionPack(){}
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
