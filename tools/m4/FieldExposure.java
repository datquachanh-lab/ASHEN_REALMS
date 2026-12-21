package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.world.valthera.Valthera.Point;
import java.util.*;
import static com.ashenrealms.rpg.gui.RoadExposure.*;

public final class FieldExposure {
    public static void main(String[] args) throws Exception {
        Map<String,Integer> near=new TreeMap<>(), chase=new TreeMap<>();
        check=(src,dst,n,x,z,d)->{
            var site=first.atlas().waypoint(n-1).orElseThrow();
            var home=new Point(site.x()+.5,site.z()+.5);
            var road=new Point(x,z);
            if(first.zone(home)!=first.atlas().zones().get(n-1) || !first.sameRoamingField(home,home)
                    || first.sameRoamingField(home,road) || first.sameRoamingField(road,home))
                throw new AssertionError(src+"->"+dst+" at "+road);
            String key=src+"-"+dst+"@"+n;
            chase.merge(key,1,Integer::sum);
            if(d<=aggro[n-1]*aggro[n-1])near.merge(key,1,Integer::sum);
        };
        RoadExposure.main(args);
        if(!near.keySet().equals(Set.of("4-5@3","4-7@3","5-4@3","5-9@3","5-10@3","6-9@3")))
            throw new AssertionError(near);
        System.err.println("aggro="+near+" leash="+chase);
    }
}
