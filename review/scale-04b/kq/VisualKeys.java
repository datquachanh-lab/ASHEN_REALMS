package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.classes.PlayerClass;
import com.ashenrealms.rpg.items.Tier;
import com.ashenrealms.rpg.race.Race;
import java.nio.file.Path;
import java.util.List;

/** Load the packaged classes, never target/classes. No server or graphical client. */
public final class VisualKeys {
    public static void main(String[] args) throws Exception {
        for (Class<?> type : List.of(WeaponArt.class, ForgeIcon.class, RoyalUi.class,
                Race.class, PlayerClass.class, Tier.class)) {
            var binary=Path.of(type.getProtectionDomain().getCodeSource().getLocation().toURI());
            if (!binary.toRealPath().equals(Path.of(args[0]).toRealPath())) throw new IllegalStateException(type.getName());
        }
        var compact=RoyalUi.archive("compact",null,null,null,null);
        var old=RoyalUi.atelier("atelier",compact);
        var next=RoyalUi.sentinel("sentinel",old);
        if (RoyalUi.sentinel(null,old)!=old || RoyalUi.atelier("",compact)!=compact)
            throw new IllegalStateException("archive fallback");
        System.out.println(compact.sha1()+" "+old.sha1()+" "+next.sha1());
        for (int i=1;i<args.length;i++) {
            var template=args[i];
            if (ForgeIcon.model(false,template)!=null) throw new IllegalStateException("menu fallback");
            var icon=ForgeIcon.model(true,template);
            if (icon==null) throw new IllegalStateException(template);
            for (var race:Race.values()) for (var role:PlayerClass.values()) for (var tier:Tier.values()) {
                var key=WeaponArt.key(race,role,template,tier);
                if (key==null || !WeaponArt.replace(List.of(),key)
                        || WeaponArt.replace(List.of(key),key) || WeaponArt.replace(List.of("foreign:other"),key))
                    throw new IllegalStateException(template);
                System.out.printf("%s %s %s %s %s %s%n",template,race.name(),role.name(),tier.name(),icon,key);
            }
        }
    }
}
