package com.ashenrealms.rpg.listeners;

import java.util.ArrayList;
import java.util.List;
import static java.lang.Math.*;
import static com.ashenrealms.rpg.listeners.SpellFrame.Hue.*;

/**
 * Cast-local coordinates in blocks. Visual intent only, never a damage volume.
 * Styled with pixelfx principles: fast-in/slow-out easing, hero flash core,
 * hue-shifted palette contrast, secondary sparks, and crisp silhouettes.
 */
final class SpellFrame {
    enum Hue { LIGHT, GOLD, FIRE, ICE, MINT, VOID, ROSE, COPPER, EMBER }
    record P(double x, double y, double z) {}
    record Stroke(P a, P b, double width, Hue hue) {}
    private final List<Stroke> lines = new ArrayList<>();
    private final double t, fade, flash, outFast;

    private SpellFrame(double progress) {
        t = progress;
        fade = envelope(t);
        flash = .26 + .74 * exp(-42 * pow(t - .37, 2));
        outFast = 1 - pow(1 - min(1, max(0, t)), 4);
    }

    // A short ignition, crisp peak hero frame, then graceful dissipate before removal.
    static double envelope(double t) {
        double ignition = 1 - pow(1 - min(1, t / .32), 3);
        double decay = max(0, (t - .38) / .62);
        return (.39 + .61 * ignition) * (1 - .94 * decay * decay);
    }

    static List<Stroke> of(String id, double progress) {
        var f = new SpellFrame(progress);
        f.paint(id);
        return f.lines;
    }

    private void line(P a, P b, double width, Hue hue) {
        lines.add(new Stroke(a, b, width * fade * (hue == LIGHT ? flash : 1), hue));
    }

    private void paint(String id) {
        switch (id) {
            // === VANGUARD: bold crimson/gold/iron arcs & fortress bastions ===
            case "basic_vanguard" -> slash(false);
            case "heavy_strike" -> slash(true);
            case "counter_stance" -> {
                seal(1.05, 1.38, .82, 4, t * 2.1, GOLD);
                seal(1.05, 1.38, .56, 4, -t * 2.4 + PI / 4, LIGHT);
                for (int i = 0; i < 4; i++) {
                    double a = i * PI / 2 + t * 1.1;
                    line(rim(a, 1.05, 1.38, .28), rim(a, 1.05, 1.38, .92 + .18 * outFast), .055, i % 2 == 0 ? COPPER : EMBER);
                }
            }
            case "shield_bash" -> {
                double z = 1.0 + 1.45 * outFast, r = .52 + .34 * outFast;
                seal(1.05, z, r, 8, .25 * t, GOLD);
                for (int i = 0; i < 4; i++) {
                    double a = i * PI / 2 + PI / 4;
                    line(rim(a, 1.05, z - .06, .16), rim(a, 1.05, z + .08, r + .26 * outFast), .068, i % 2 == 0 ? LIGHT : FIRE);
                }
            }
            case "iron_wall" -> {
                for (int i = -2; i <= 2; i++) {
                    double x = i * .49, y = 2.15 - .22 * abs(i), z = 1.62 - .12 * i * i;
                    double h = y * (.28 + .72 * outFast);
                    line(new P(x, .12, z), new P(x, h, z), .098, ICE);
                    line(new P(x - .22, h, z), new P(x + .22, h, z), .058, LIGHT);
                    line(new P(x - .20, .28 + .25 * outFast, z - .06), new P(x + .20, .28 + .25 * outFast, z - .06), .052, COPPER);
                }
            }
            case "unbreakable" -> pillars(0, 1.26, GOLD);

            // === ARCANIST: void/ice/fire sigils, snowflakes & plunging meteors ===
            case "basic_arcanist" -> {
                bolt(.08, VOID);
                helixBolt(0, 1.22, .22, 6, VOID, LIGHT);
            }
            case "arcane_bolt" -> {
                seal(1.18, 1.22, .48, 6, 2.8 * outFast, VOID);
                bolt(0, ICE);
                seal(1.18, 1.22 + 1.2 * outFast, .28 + .1 * sin(PI * t), 4, -3.2 * t, LIGHT);
            }
            case "arcane_shield" -> {
                seal(1.15, 1.68, .96, 8, 1.4 * t, VOID);
                seal(1.15, 1.68, .64, 6, -1.9 * t, ICE);
                for (int i = 0; i < 4; i++) {
                    double a = i * PI / 2 + t * 2.2;
                    P inner = rim(a, 1.15, 1.68, .64);
                    P outer = rim(a, 1.15, 1.68, 1.02 + .1 * sin(PI * t));
                    line(inner, outer, .052, LIGHT);
                }
            }
            case "flame_burst" -> pillars(2.18, 1.04, FIRE);
            case "meteor_fall" -> {
                double y = 3.55 - 3.22 * outFast;
                double z = 2.8;
                // Core diagonal fireball streaks (fast-in with hot white core)
                for (int i = -2; i <= 2; i++) {
                    double x = i * .18;
                    Hue h = i == 0 ? LIGHT : abs(i) == 1 ? GOLD : (i < 0 ? FIRE : EMBER);
                    line(new P(x, y + .14 * abs(i), z), new P(x + .55, y + 2.05 - .32 * abs(i), z + .72),
                            i == 0 ? .185 : .145, h);
                }
                // Expanding crater shockwave ring + inner molten ring
                ring(z, .32 + 1.55 * outFast, 8, FIRE);
                ring(z, .18 + .92 * outFast, 6, EMBER);
            }
            case "frost_nova" -> {
                double r = .58 + 1.92 * outFast;
                ring(0, r, 8, ICE);
                // 8 jagged tilted crystal spikes blooming outward from the feet
                for (int i = 0; i < 8; i++) {
                    double a = i * PI / 4 + .18 * t;
                    double h = (.25 + outFast * (i % 2 == 0 ? 1.15 : .68));
                    line(ground(a, r * .88, 0), new P((r + .28) * cos(a), h, (r + .28) * sin(a)), .095, LIGHT);
                }
                // Inner frost core ring
                ring(0, .28 + .78 * outFast, 6, LIGHT);
            }

            // === RANGER: mint/gold fletched volleys, snap traps & shadow dashes ===
            case "basic_ranger" -> {
                bolt(0, MINT);
                bolt(.14, LIGHT);
            }
            case "precise_shot" -> {
                seal(1.22, 1.62, .74 - .58 * outFast, 4, PI / 4 + .4 * t, GOLD);
                bolt(0, GOLD);
                for (int s : new int[]{-1, 1}) {
                    line(new P(s * (.58 - .32 * outFast), 1.22, 1.5),
                         new P(s * (.22 - .10 * outFast), 1.22, 2.25 + .6 * outFast), .048, LIGHT);
                }
            }
            case "rapid_volley" -> {
                bolt(-.28, MINT);
                bolt(0, GOLD);
                bolt(.28, MINT);
                for (int i = -1; i <= 1; i++) {
                    double z = 1.5 + 1.8 * outFast + abs(i) * .28;
                    line(new P(i * .35, 1.18 + .08 * i, z - .45), new P(i * .35, 1.24 + .08 * i, z + .25), .055, LIGHT);
                }
            }
            case "hunter_trap" -> {
                double open = .98 - .52 * outFast;
                ring(1.82, open, 6, GOLD);
                ring(1.82, .34 + .28 * outFast, 6, MINT);
                for (int i = 0; i < 4; i++) {
                    double a = i * PI / 2 + PI / 4;
                    line(ground(a, open, 1.82), new P(open * .7 * cos(a), .34 + .26 * sin(PI * t), 1.82 + open * .7 * sin(a)), .062, EMBER);
                }
            }
            case "shadow_step" -> {
                for (int i = 0; i < 6; i++) {
                    double x = (i % 2 == 0 ? -1 : 1) * (.68 + .16 * (i / 2)), y = .34 + .42 * (i / 2);
                    double z0 = 1.65 - 3.1 * outFast;
                    line(new P(x, y, z0), new P(x * .82, y + .22, z0 + 1.18), .068, i < 2 ? ROSE : VOID);
                }
                for (int s : new int[]{-1, 1}) {
                    line(new P(s * .55, 1.05, .75 - 1.2 * outFast), new P(0, 1.32, .35 - 1.2 * outFast), .072, LIGHT);
                }
            }
            case "rain_of_arrows" -> {
                for (int i = 0; i < 7; i++) {
                    double stagger = (i * 3 % 7) * .06;
                    double p = min(1, max(0, (t - stagger) / (1 - stagger)));
                    double x = (i - 3) * .52, y = .16 + 3.65 * (1 - p * p) + .18 * (i % 3), z = 1.9 + (i * 3 % 5) * .34;
                    P tip = new P(x, y, z);
                    line(tip, new P(x + .24, y + 1.48, z + .36), .052, MINT);
                    line(tip, new P(x + .05, y + .34, z + .08), .098, i % 2 == 0 ? LIGHT : GOLD);
                }
            }

            // === WARDEN: radiant gold/mint/ice sanctuary crosses & double-helix bonds ===
            case "basic_warden" -> {
                bolt(-.06, GOLD);
                star(1.22, 1.55 + .85 * outFast, .34, LIGHT);
            }
            case "healing_light" -> {
                double y = 1.0 + .82 * outFast;
                star(y, 1.66, .78, MINT);
                seal(y, 1.66, .52 + .24 * outFast, 6, t * 1.8, GOLD);
                for (int s : new int[]{-1, 1}) {
                    line(new P(s * .68, .22, 1.66), new P(s * .42, y + .35, 1.66), .052, LIGHT);
                }
            }
            case "sacred_shield" -> {
                seal(1.02, 1.48, .86, 6, PI / 2 + .35 * t, GOLD);
                star(1.02, 1.48, .50, LIGHT);
                seal(1.02, 1.48, .66, 6, -t * 1.2, MINT);
            }
            case "purifying_wave" -> {
                for (int i = 0; i < 10; i++) {
                    double x = (i - 5) * .40;
                    line(wave(x, 0), wave(x + .40, 0), .105, i % 2 == 0 ? MINT : ICE);
                }
                for (int i = 0; i < 8; i++) {
                    double x = (i - 4) * .44;
                    line(wave(x, .24), wave(x + .44, .24), .052, LIGHT);
                }
            }
            case "guardian_bond" -> {
                for (int i = 0; i < 14; i++) {
                    line(bond(i), bond(i + 1), .068, i < 7 ? GOLD : MINT);
                }
                star(1.05, 1.54, .32, LIGHT);
            }
            case "divine_sanctuary" -> {
                ring(0, 1.35 + .72 * outFast, 6, MINT);
                seal(2.5, 2.22, .94, 6, -1.4 * t, ICE);
                double r = .62 * (.62 + .38 * sin(PI * t));
                for (int i = 0; i < 4; i++) {
                    double a = i * PI / 2;
                    line(new P(0, 2.5, 2.22), new P(r * cos(a), 2.5 + r * sin(a), 2.22), .074, GOLD);
                }
                for (int i = 0; i < 4; i++) {
                    double a = i * PI / 2 + .4;
                    line(ground(a, 1.55, 0), new P(1.55 * cos(a), 2.15 * outFast + .25, 1.55 * sin(a)), .072, LIGHT);
                }
            }
            default -> { /* Racial skills keep their own particle signatures. */ }
        }
    }

    private P wave(double x, double lift) {
        return new P(x, .58 + lift + .30 * sin(3 * x - 5.2 * t), 1.2 + 2.15 * outFast - .17 * x * x);
    }

    private P bond(int i) {
        double a = PI * i / 7 + t * 1.4;
        return new P(1.12 * sin(a), .98 + .42 * sin(2 * a), 1.54 + .24 * cos(a));
    }

    private void bolt(double angle, Hue hue) {
        double z = 1.36 + 2.24 * (1 - pow(1 - t, 1.6));
        P tip = new P(angle * z, 1.24, z);
        line(new P(angle * (z - 1.05), 1.15, z - 1.05), tip, .058, hue);
        line(new P(angle * (z - .36), 1.21, z - .36), tip, .085, LIGHT);
        for (int sign : new int[]{-1, 1})
            line(new P(angle * (z - .28) + sign * .12, 1.21, z - .28), tip, .046, hue);
    }

    private void helixBolt(double x0, double y0, double r, int segs, Hue outer, Hue core) {
        double zBase = 1.1 + 1.8 * outFast;
        for (int i = 0; i < segs; i++) {
            double a = i * 2 * PI / segs + t * 4.2;
            P p0 = new P(x0 + r * cos(a), y0 + r * sin(a), zBase + i * .12);
            P p1 = new P(x0 + r * cos(a + .65), y0 + r * sin(a + .65), zBase + (i + 1) * .12);
            line(p0, p1, .048, i % 2 == 0 ? outer : core);
        }
    }

    private void star(double y, double z, double size, Hue hue) {
        double r = size * (.62 + .38 * sin(PI * t));
        for (int i = 0; i < 4; i++) {
            double a = i * PI / 2;
            line(new P(0, y, z), new P(r * cos(a), y + r * sin(a), z), .072, hue);
        }
        seal(y, z, .36 * r, 4, t * .8, LIGHT);
    }

    private P rim(double a, double y, double z, double r) {
        return new P(r * cos(a), y + r * sin(a), z);
    }

    private void seal(double y, double z, double r, int n, double spin, Hue hue) {
        for (int i = 0; i < n; i++)
            line(rim(spin + i * 2 * PI / n, y, z, r), rim(spin + (i + 1) * 2 * PI / n, y, z, r), .050, hue);
    }

    private P ground(double a, double r, double z) {
        return new P(r * cos(a), .115, z + r * sin(a));
    }

    private void ring(double z, double r, int n, Hue hue) {
        for (int i = 0; i < n; i++)
            line(ground(t + i * 2 * PI / n, r, z), ground(t + (i + 1) * 2 * PI / n, r, z), .056, hue);
    }

    private void pillars(double z, double r, Hue hue) {
        for (int i = 0; i < 5; i++) {
            double a = i * 2 * PI / 5 + .23, x = r * cos(a), f = z + r * sin(a);
            double phase = max(0, t - .047 * (i * 3 % 5));
            double h = (.26 + .74 * (1 - pow(1 - min(1, phase * 1.9), 3))) * (2.36 + .55 * cos(3 * a));
            P base = new P(x, .12, f);
            line(base, new P(x + .19 * cos(a), h, f + .19 * sin(a)), .154, hue);
            line(new P(x - .085, .14, f - .085), new P(x - .085, h * .78, f - .085), .084, hue == GOLD ? LIGHT : GOLD);
            line(new P(x + .12, .18, f), new P(x + .24, h * .53, f), .058, LIGHT);
            double tip = h + .17 + phase * (.38 + .14 * (i % 3));
            line(new P(x + .21 * cos(a), tip, f + .21 * sin(a)),
                    new P(x + .25 * cos(a), tip + .09 + .16 * phase, f + .25 * sin(a)), .068, hue == GOLD ? LIGHT : GOLD);
        }
    }

    private P edge(double u, boolean heavy, double offset) {
        double head = .13 + .87 * (1 - pow(1 - min(1, t / .68), 3));
        double tail = .86 * pow(max(0, (t - .3) / .7), 1.6);
        double a = (tail + (head - tail) * u - .5) * 2.66, r = (heavy ? 1.69 : 1.46) + offset;
        if (heavy) return new P(.52 * sin(a), 1.41 - 1.29 * sin(a), .67 + r * cos(a));
        return new P(r * sin(a), .92 + .44 * sin(a), .45 + r * cos(a));
    }

    private void slash(boolean heavy) {
        for (int i = 0; i < 9; i++) {
            double u = i / 9., v = (i + 1) / 9., w = sin(PI * (u + v) / 2);
            double weight = w * (.55 + .8 * v);
            line(edge(u, heavy, 0), edge(v, heavy, 0), .024 + .14 * weight, heavy ? FIRE : GOLD);
            line(edge(u, heavy, .08 * sin(PI * u)), edge(v, heavy, .08 * sin(PI * v)), .014 + .074 * weight, LIGHT);
        }
        for (int j = 0; j < 4; j++) {
            double u = .3 + .17 * j, offset = .18 + t * (.2 + .1 * j);
            line(edge(u, heavy, offset), edge(u + .064 + .045 * (j % 2), heavy, offset + .045), .033, heavy ? GOLD : FIRE);
        }
    }
}
