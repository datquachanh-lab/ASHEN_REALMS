package com.ashenrealms.rpg.listeners;

import java.nio.file.Path;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;

/** Read the displayed lines from the packaged publisher without starting Paper. */
public final class HudLineCheck {
    public static void main(String[] args) throws Exception {
        var origin = ActionBarPublisher.class.getProtectionDomain().getCodeSource().getLocation();
        if (!Path.of(origin.toURI()).toRealPath().equals(Path.of(args[0]).toRealPath()))
            throw new AssertionError(origin);
        for (int i=1; i<args.length; i++) {
            var component = ActionBarPublisher.palette(args[i], true);
            System.out.println(PlainTextComponentSerializer.plainText().serialize(component));
        }
    }
}
