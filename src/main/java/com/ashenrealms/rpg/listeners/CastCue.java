package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.gui.SkillArt;
import org.bukkit.Color;
import org.bukkit.Particle;
import org.bukkit.entity.Player;
import java.util.logging.Logger;

/** Local cast-start flourish only. No target lookup, broadcast, task or damage callback. */
final class CastCue {
    private static boolean warned;
    record Point(double side, double up, double forward) {}

    static Point point(SkillArt.Shape shape, int i) {
        double t = i / 11.0, a = Math.PI * i / 6, x = Math.cos(a), y = Math.sin(a);
        return switch (shape) {
            case ARC -> new Point(1.4*t-.7, 1.05+.42*t, 1.1+.5*Math.sin(t*Math.PI));
            case RING -> new Point(.85*x, .18, .85*y);
            case RAY -> new Point(.15, 1.16+.25*t, .9+1.45*t);
            case STAR -> {
                double r = i%3 == 0 ? .48 : .18;
                yield new Point(x*r, 1+y*r, 1.45);
            }
            case GUARD -> new Point(.53*x, 1+.56*y, 1.15+.15*y);
            case VOLLEY -> new Point((i%3-1)*(.1+.28*t), 1+.3*t, 1+i/3*.35);
            case SPIRE -> new Point(.68*x, .2+1.42*t, .68*y);
            case WAVE -> new Point(.85*x, .56+.2*y, 1.35+.35*y);
        };
    }

    static void show(Player p, String id, Logger log) {
        SkillArt art = SkillArt.of(id);
        if (art == null) return;
        try {
            var pos = p.getLocation();
            double yaw = Math.toRadians(pos.getYaw()), sin = Math.sin(yaw), cos = Math.cos(yaw);
            var dust = new Particle.DustOptions(Color.fromRGB(art.color()), .85f);
            int step = id.startsWith("basic_") ? 2 : 1;
            for (int i = 0; i < 12; i += step) {
                var q = point(art.shape(), i);
                p.spawnParticle(Particle.DUST, pos.getX()+cos*q.side()-sin*q.forward(),
                        pos.getY()+q.up(), pos.getZ()+sin*q.side()+cos*q.forward(),
                        1, 0, 0, 0, 0, dust);
            }
        } catch (RuntimeException ex) {
            if (!warned) {
                warned = true;
                log.warning("Skill particles unavailable: " + ex.getClass().getSimpleName());
            }
        }
    }
}
