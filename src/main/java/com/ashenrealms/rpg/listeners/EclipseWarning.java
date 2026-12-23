package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.EclipseLeap;
import com.ashenrealms.rpg.world.valthera.ValtheraBehaviour.Move;
import static com.ashenrealms.rpg.world.valthera.FallenGuardian.*;
import static java.lang.Math.*;

/** Local coordinates along the horizontal origin-to-landing axis. */
final class EclipseWarning {
    private EclipseWarning() {}
    @FunctionalInterface interface Point { void draw(double forward, double side); }

    static boolean sweep(Move move, double forward, double side) {
        // The last hit is conditional on landing. It never hits a strip along the flight.
        return covers(move, 0, forward, side) || covers(move, 1, forward, side);
    }

    static void outline(double distance, Point out) {
        double r = EclipseLeap.RADIUS, limit = EclipseLeap.RANGE;
        if (!Double.isFinite(distance) || distance < 0 || distance >= limit + r) return;
        if (distance <= limit - r) {
            arc(distance, r, 0, 2 * PI, 32, out);
            return;
        }
        // The two intersections share a forward coordinate. Split the particle budget by arc length.
        double x = (limit * limit - r * r + distance * distance) / (2 * distance);
        double a = acos(clamp((x - distance) / r, -1d, 1d));
        double b = acos(clamp(x / limit, -1d, 1d));
        double outer = b * limit, inner = (PI - a) * r;
        int n = clamp(round(32 * outer / (inner + outer)), 1, 31);
        arc(distance, r, a, 2 * (PI - a), 32 - n, out);
        arc(0, limit, -b, 2 * b, n, out);
    }

    private static void arc(double center, double radius, double start, double angle, int count, Point out) {
        for (int i = 0; i < count; i++) {
            double t = start + angle * i / count;
            out.draw(center + radius * cos(t), radius * sin(t));
        }
    }
}
