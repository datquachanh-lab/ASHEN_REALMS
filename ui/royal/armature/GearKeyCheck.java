package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.race.Race;
import java.nio.file.Path;
import java.util.List;

public final class GearKeyCheck {
    public static void main(String[] args) throws Exception {
        if (!Path.of(WeaponArt.class.getProtectionDomain().getCodeSource().getLocation().toURI())
                .toRealPath().equals(Path.of(args[0]).toRealPath())) throw new AssertionError("JAR");
        for (int i=1; i<args.length; i++) {
            for (var race:Race.values()) for (var role:PlayerClass.values()) {
                String prior=null;
                for (var tier:Tier.values()) {
                    String key=WeaponArt.key(race,role,args[i],tier);
                    if (key==null || !WeaponArt.replace(prior==null?List.of():List.of(prior),key)
                            || WeaponArt.replace(List.of(key),key) || WeaponArt.replace(List.of("other:skin"),key))
                        throw new AssertionError(args[i]);
                    System.out.println(args[i]+" "+race.getId()+" "+role.getId()+" "+tier.getValue()+" "+key);
                    prior=key;
                }
            }
        }
    }
}
