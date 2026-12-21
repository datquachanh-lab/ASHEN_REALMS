package com.ashenrealms.rpg.world.valthera;

import java.util.List;
import com.ashenrealms.rpg.world.valthera.ValtheraLairs.Viewer;

/** Count elapsed server ticks from the first observed absence, never from the prior occupied pulse. */
public final class ValtheraPresence {
    private boolean vacant;
    private int since;

    public boolean expired(int now, Valthera rules, Valthera.Point mob, List<Viewer> viewers) {
        for (var v:viewers) {
            if (v.admitted() && v.point().distance(mob)<=rules.maxDistance()) {
                vacant=false;
                return false;
            }
        }
        if (!vacant) {
            vacant=true;
            since=now;
        }
        return now-since>=rules.idleTicks();
    }
}
