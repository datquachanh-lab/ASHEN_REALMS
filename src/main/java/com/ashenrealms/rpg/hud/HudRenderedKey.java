package com.ashenrealms.rpg.hud;

import java.util.Objects;

/** Equality is exactly the equality of visible ASCII text, before Paper serialization. */
public record HudRenderedKey(String text) {
    public HudRenderedKey { Objects.requireNonNull(text); }
}
