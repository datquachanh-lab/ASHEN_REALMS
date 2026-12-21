package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.race.Race;
import com.ashenrealms.rpg.items.Tier;
import java.nio.file.Path;

/** Offline: drive both overloads used by BlacksmithGui and PaperWeapons from the packaged plugin. */
public final class WeaponKeyCheck {
    public static void main(String[] args) throws Exception {
        var jar = Path.of(args[0]).toRealPath();
        for (var c : new Class<?>[]{Race.class,Tier.class,WeaponArt.class}) {
            if (!Path.of(c.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath().equals(jar))
                throw new AssertionError(c);
        }
        for (int i=1; i<args.length; i++) {
            for (var race: Race.values()) for (var tier: Tier.values()) {
                var key = WeaponArt.key(race,args[i],tier);
                if (key == null || !key.equals(WeaponArt.key(race,null,args[i],tier)))
                    throw new AssertionError(args[i]);
                System.out.println(args[i]+" "+race.name()+" "+tier.getValue()+" "+key);
            }
        }
    }
}
