package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.gui.SkillArt;
import org.bukkit.Color;
import org.bukkit.FluidCollisionMode;
import org.bukkit.Location;
import org.bukkit.Particle;
import org.bukkit.Sound;
import org.bukkit.World;
import org.bukkit.entity.Player;
import org.bukkit.util.Vector;
import java.util.*;
import static java.lang.Math.*;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

/**
 * Full-duration, multi-wave, targeted world-space pixelfx VFX & SFX engine.
 * - Initial crisp BlockDisplay hero silhouette via SpellDisplays (0.2–0.5s).
 * - Continuous channel choreography matching real skills.yml durations (1.5s–8.0s).
 * - Visible to the caster and eligible same-world allies within 36 blocks.
 */
final class CastCue {
    private final SpellDisplays displays;
    private final PaperSkills skills;
    CastCue(org.bukkit.plugin.Plugin plugin, PaperSkills skills) {
        displays = new SpellDisplays(plugin);
        this.skills = skills;
    }
    private static boolean warned;
    record Point(double side, double up, double forward) {}

    static Point point(SkillArt.Shape shape, int i) {
        double t = i / 11.0, a = PI * i / 6, x = cos(a), y = sin(a);
        return switch (shape) {
            case ARC -> new Point(1.4 * t - .7, 1.05 + .42 * t, 1.1 + .5 * sin(t * PI));
            case RING -> new Point(.85 * x, .18, .85 * y);
            case RAY -> new Point(.15, 1.16 + .25 * t, .9 + 1.45 * t);
            case STAR -> {
                double r = i % 3 == 0 ? .48 : .18;
                yield new Point(x * r, 1 + y * r, 1.45);
            }
            case GUARD -> new Point(.53 * x, 1 + .56 * y, 1.15 + .15 * y);
            case VOLLEY -> new Point((i % 3 - 1) * (.1 + .28 * t), 1 + .3 * t, 1 + i / 3 * .35);
            case SPIRE -> new Point(.68 * x, .2 + 1.42 * t, .68 * y);
            case WAVE -> new Point(.85 * x, .56 + .2 * y, 1.35 + .35 * y);
        };
    }

    // Hero BlockDisplay pulse (short, crisp cast release).
    private final Map<UUID, Pulse> active = new HashMap<>();
    private record Pulse(Life life, String id, int start, int length,
                         double x, double y, double z, double yaw) {}

    // Full-duration continuous world-space / aura channels (multiple waves, ground zones, orbiting shields).
    private final List<Channel> channels = new ArrayList<>();
    private record Channel(Life life, String id, UUID worldId, int start, int duration,
                           double tx, double ty, double tz,
                           double ox, double oy, double oz,
                           double dirX, double dirY, double dirZ,
                           double yaw, int seed) {}

    static Point frame(String id, int i, double t) {
        double u = i / 11., a = i * PI / 6, x = cos(a), y = sin(a);
        double r = .25 + .8 * t, s = sin(a + 4 * t), c = cos(a + 4 * t);
        double blade = .68 * sin(u * PI), fan = (i % 3 - 1) * (.1 + .6 * t);
        return switch (id) {
            case "basic_vanguard" -> new Point(u * 1.6 - .8, .78 + .62 * u, .8 + blade + .25 * t);
            case "heavy_strike" -> new Point((u - .5) * .65, 1.95 - u * 1.65, .7 + blade + .8 * t);
            case "shield_bash" -> new Point(.55 * x, 1 + .58 * y, .85 + .86 * t);
            case "counter_stance" -> new Point(.51 * c, 1 + .55 * s, 1.2 + .16 * cos(a * 2));
            case "iron_wall" -> new Point((i % 4 - 1.5) * .45, .12 + i / 4 * .38 + t * .6, 1.25 + .2 * abs(x));
            case "unbreakable" -> new Point(.78 * x, .15 + t * (i % 3 == 0 ? 1.9 : 1.25), .78 * y);
            case "basic_arcanist" -> new Point(.15 * c, 1.14 + .15 * s, .7 + u + t);
            case "arcane_bolt" -> new Point(.21 * cos(2 * a - 6 * t), 1.18 + .21 * sin(2 * a - 6 * t), .9 + u * 1.3 + t);
            case "flame_burst" -> new Point(x * r, .23 + u + t * .8, 1.55 + .5 * y);
            case "frost_nova" -> new Point(r * x * 1.5, .12 + (i % 2) * t * .35, r * y * 1.5);
            case "arcane_shield" -> new Point(c * (i % 2 == 0 ? .67 : .39), 1 + s * (i % 2 == 0 ? .67 : .39), 1.3);
            case "meteor_fall" -> new Point(.45 * c, 2.55 - 1.75 * t + .4 * y, 1.8 + .4 * s);
            case "basic_ranger" -> new Point(.1, 1.25 + .16 * u, .9 + u * 1.6 + t);
            case "precise_shot" -> new Point((1 - t) * x * .44, 1.36 + (1 - t) * y * .44, 1.2 + t * 1.1);
            case "rapid_volley" -> new Point(fan, .98 + .44 * u, 1 + i / 3 * .35 + t);
            case "hunter_trap" -> new Point(x * .67, .1 + (1 - t) * .45 * (i % 2), 1.5 + .67 * y);
            case "shadow_step" -> new Point(.55 * x, 1.6 - u * 1.4, .3 - t * 1.8 + u);
            case "rain_of_arrows" -> new Point((i % 4 - 1.5) * .5, 2.45 - 2 * t + i / 4 * .23, 1.6 + i / 4 * .5);
            case "basic_warden" -> new Point(.08 * x, .97 + .45 * u, .9 + u + t);
            case "healing_light" -> new Point(i % 2 == 0 ? 0 : x * .46, 1 + (i % 2 == 0 ? y * .6 : 0) + t * .4, 1.3);
            case "sacred_shield" -> new Point(.53 * x * (1 + y * .4), 1 + y * .65, 1.2 + .12 * t);
            case "purifying_wave" -> new Point(1.15 * x, .54 + .33 * s, 1 + t * 1.5 + .3 * y);
            case "guardian_bond" -> new Point(.85 * s, 1 + .28 * s * c, 1.4 + .35 * c);
            case "divine_sanctuary" -> new Point(r * c, .14 + t * (i % 2 == 0 ? 1.5 : .4), r * s);
            case "human_resolve" -> new Point(x * r, 1 + y * r, 1.3);
            case "elven_focus" -> new Point(.28 * s, .8 + .76 * u, .85 + t + .23 * c);
            case "mountain_stance" -> new Point(x * .76, .1 + .65 * t * abs(x), .68 * y);
            case "dragon_roar" -> new Point(x * r, 1 + r * y, .95 + 1.45 * t);
            case "predator_instinct" -> new Point((u - .5) + .2 * (i % 3), 1.75 - u, 1 + .3 * t);
            case "veil_of_shadow" -> new Point(.75 * c, .12 + 1.65 * u, .75 * s);
            case "celestial_blessing" -> new Point((i % 2 == 0 ? -1 : 1) * (.25 + u * .86), .65 + u * .8 + t * .42, .65 + .3 * x);
            default -> point(SkillArt.of(id).shape(), i);
        };
    }

    /** Real skill durations in ticks (20 ticks = 1.0s), matched to skills.yml. */
    private static int channelDuration(String id) {
        return switch (id) {
            case "rain_of_arrows" -> 70;    // 3.5s continuous arrow storm
            case "meteor_fall" -> 80;       // 4.0s drop -> crater explosion -> burning floor
            case "flame_burst" -> 60;       // 3.0s fire vortex
            case "frost_nova" -> 60;        // 3.0s 3-ring wave + lingering frost mist
            case "hunter_trap" -> 80;       // 4.0s armed ground trap ring
            case "rapid_volley" -> 14;      // 3 distinct arrow waves (t=0, 4, 8)
            case "precise_shot" -> 16;      // rail beam flash + fading gold trail
            case "shadow_step" -> 20;       // 1.0s departure ink + dash trail
            case "iron_wall" -> 90;         // 4.5s orbiting ice fortress aura
            case "unbreakable" -> 120;      // 6.0s golden bastion aura
            case "counter_stance" -> 30;    // 1.5s spinning guard sigils
            case "arcane_shield" -> 100;    // 5.0s orbiting arcane barrier
            case "sacred_shield" -> 100;    // 5.0s radiant golden ward
            case "purifying_wave" -> 30;    // 1.5s expanding cleansing wave (0.5 -> 6.0 blocks)
            case "guardian_bond" -> 160;    // 8.0s pulsing twin-helix bond aura
            case "divine_sanctuary" -> 120; // 6.0s cathedral light dome
            case "arcane_bolt" -> 14;       // flying spiraling bolt trail
            case "healing_light" -> 24;     // rising healing lotus + sparkles
            case "shield_bash" -> 12;       // shockwave punch forward
            case "heavy_strike" -> 16;      // molten ground crack + sparks
            default -> 0;
        };
    }

    private static double aimRange(String id) {
        return switch (id) {
            case "rain_of_arrows" -> 22.0;
            case "meteor_fall" -> 20.0;
            case "flame_burst" -> 16.0;
            case "hunter_trap" -> 8.0;
            case "divine_sanctuary" -> 10.0;
            default -> 0.0;
        };
    }

    void start(Player p, Cast cast, int tick) {
        String id = cast.skill().id();
        if (SkillArt.of(id) == null) return;
        try {
            var at = p.getLocation();
            var eye = p.getEyeLocation();
            Vector dir = eye.getDirection().normalize();
            double yaw = toRadians(at.getYaw());

            // 1. Short crisp BlockDisplay cast silhouette at player
            Pulse pulse = new Pulse(cast.life(), id, tick, id.startsWith("basic_") ? 4 : 10,
                    at.getX(), at.getY(), at.getZ(), yaw);
            active.put(p.getUniqueId(), pulse);
            displays.end(p.getUniqueId());
            drawCastDots(p, pulse, 0);
            burstOnCast(p, pulse);
            try { displays.begin(p, at, id, pulse.yaw, skills); }
            catch (RuntimeException e) { displays.end(p.getUniqueId()); warn(e); }

            // 2. Full-duration multi-wave channel (matches real skills.yml durations!)
            int dur = channelDuration(id);
            if (dur > 0) {
                // Replace same (player, skill) channel if recast; cap total channels safely at 48.
                channels.removeIf(c -> c.life.id().equals(p.getUniqueId()) && c.id.equals(id));
                if (channels.size() >= 48) channels.removeFirst();

                double rng = aimRange(id);
                Location target = at;
                if (rng > 0) {
                    var hit = p.getWorld().rayTrace(eye, dir, rng, FluidCollisionMode.NEVER, true, 1.35,
                            e -> e != p && e instanceof org.bukkit.entity.LivingEntity && !(e instanceof org.bukkit.entity.ArmorStand));
                    if (hit != null && hit.getHitPosition() != null) {
                        target = hit.getHitPosition().toLocation(p.getWorld());
                    } else {
                        target = eye.clone().add(dir.clone().multiply(rng));
                        // Snap down to nearby ground so AoE rings hug the floor cleanly
                        var down = p.getWorld().rayTraceBlocks(target, new Vector(0, -1, 0), 16, FluidCollisionMode.NEVER, true);
                        if (down != null && down.getHitPosition() != null) {
                            target = down.getHitPosition().toLocation(p.getWorld());
                        } else {
                            target.setY(at.getY());
                        }
                    }
                }
                Channel ch = new Channel(cast.life(), id, p.getWorld().getUID(), tick, dur,
                        target.getX(), target.getY() + 0.12, target.getZ(),
                        at.getX(), at.getY(), at.getZ(),
                        dir.getX(), dir.getY(), dir.getZ(),
                        yaw, Objects.hash(tick, id, p.getUniqueId()));
                channels.add(ch);
                renderChannel(p, ch, 0);
            }
        } catch (RuntimeException e) { warn(e); }
    }

    void tick(int now, java.util.function.Function<Life, Player> online) {
        active.values().removeIf(pulse -> {
            int age = now - pulse.start;
            if (age == 0) return false;
            var key = pulse.life.id();
            if (age > pulse.length || age < 0) { displays.end(key); return true; }
            try {
                Player p = online.apply(pulse.life);
                if (p == null) { displays.end(key); return true; }
                displays.restrict(p, skills);
                if (age % 2 == 0) drawCastDots(p, pulse, age);
                else displays.advance(key, pulse.id, pulse.yaw, age, pulse.length);
            } catch (RuntimeException e) { displays.end(key); warn(e); return age >= pulse.length; }
            if (age == pulse.length) displays.end(key);
            return age == pulse.length;
        });

        channels.removeIf(ch -> {
            int age = now - ch.start;
            if (age == 0) return false;
            if (age < 0 || age > ch.duration) return true;
            try {
                Player caster = online.apply(ch.life);
                if (caster == null || !caster.getWorld().getUID().equals(ch.worldId)) return true;
                renderChannel(caster, ch, age);
            } catch (RuntimeException e) { warn(e); return true; }
            return age >= ch.duration;
        });
    }

    void clear() { displays.clear(); active.clear(); channels.clear(); }

    /** Collect caster + same-world allies within 36 blocks so teammates see skill zones too. */
    private List<Player> viewersFor(Player caster, Location center) {
        List<Player> out = new ArrayList<>();
        out.add(caster);
        Life life = skills.admittedLife(caster);
        if (life == null) return out;
        for (var v : skills.trailViewers(life)) {
            Player to = org.bukkit.Bukkit.getPlayer(v.id());
            if (to != null && to.isOnline() && to != caster && to.getWorld() == caster.getWorld()
                    && to.getLocation().distanceSquared(center) <= 36 * 36) {
                out.add(to);
            }
        }
        return out;
    }

    private static void dust(List<Player> viewers, double x, double y, double z, int rgb, float size) {
        var opt = new Particle.DustOptions(Color.fromRGB(rgb), size);
        for (Player v : viewers) v.spawnParticle(Particle.DUST, x, y, z, 1, 0, 0, 0, 0, opt);
    }

    private static void fx(List<Player> viewers, Particle p, double x, double y, double z,
                           int count, double ox, double oy, double oz, double speed) {
        for (Player v : viewers) v.spawnParticle(p, x, y, z, count, ox, oy, oz, speed);
    }

    private static void sfx(List<Player> viewers, Location loc, Sound s, float vol, float pitch) {
        for (Player v : viewers) v.playSound(loc, s, vol, pitch);
    }

    private static void ring(List<Player> viewers, double cx, double cy, double cz,
                             double r, int pts, double spin, int rgb, float size) {
        for (int i = 0; i < pts; i++) {
            double a = spin + i * (2 * PI / pts);
            dust(viewers, cx + cos(a) * r, cy, cz + sin(a) * r, rgb, size);
        }
    }

    /** Continuous world-space / aura choreography driven by real skills.yml durations. */
    private void renderChannel(Player caster, Channel ch, int age) {
        World w = caster.getWorld();
        Location zone = new Location(w, ch.tx, ch.ty, ch.tz);
        Location pLoc = caster.getLocation();
        List<Player> viewers = viewersFor(caster, zone);
        double p = (double) age / ch.duration;
        Random rng = new Random(ch.seed + age * 9973L);

        switch (ch.id) {
            case "rain_of_arrows" -> {
                double rad = 5.5;
                // Rotating AoE boundary ring on ground
                if (age % 3 == 0) {
                    ring(viewers, ch.tx, ch.ty + 0.08, ch.tz, rad, 18, age * 0.06, 0x3ddc84, 1.05f);
                    ring(viewers, ch.tx, ch.ty + 0.14, ch.tz, rad * 0.55, 10, -age * 0.09, 0xffe066, 0.8f);
                }
                // Continuous rain of streaking arrows every 2 ticks for the FULL 3.5 seconds!
                if (age % 2 == 0) {
                    for (int k = 0; k < 6; k++) {
                        double ang = rng.nextDouble() * 2 * PI;
                        double dist = sqrt(rng.nextDouble()) * rad;
                        double ax = ch.tx + cos(ang) * dist;
                        double az = ch.tz + sin(ang) * dist;
                        // Vertical falling arrow streak (top -> ground)
                        for (int h = 0; h < 5; h++) {
                            double ay = ch.ty + 0.4 + h * 1.45 + rng.nextDouble() * 0.6;
                            dust(viewers, ax, ay, az, h == 0 ? 0xfff6d1 : 0x56f09e, h == 0 ? 0.9f : 0.7f);
                        }
                        fx(viewers, Particle.CRIT, ax, ch.ty + 0.25, az, 2, 0.08, 0.15, 0.08, 0.12);
                        if (k % 2 == 0) fx(viewers, Particle.ELECTRIC_SPARK, ax, ch.ty + 0.2, az, 1, 0.06, 0.08, 0.06, 0.04);
                    }
                }
                // Rhythmic arrow rain audio every 6 ticks
                if (age % 6 == 0) {
                    sfx(viewers, zone, Sound.ENTITY_ARROW_SHOOT, 0.48f, 0.95f + rng.nextFloat() * 0.25f);
                    sfx(viewers, zone, Sound.ENTITY_ARROW_HIT, 0.35f, 1.1f + rng.nextFloat() * 0.3f);
                }
            }
            case "meteor_fall" -> {
                double rad = 5.5;
                int impactTick = 18;
                if (age < impactTick) {
                    // Phase 1: telegraph ring shrinking + blazing meteor plunging down diagonally!
                    double q = (double) age / impactTick;
                    if (age % 2 == 0) {
                        ring(viewers, ch.tx, ch.ty + 0.1, ch.tz, rad * (1.0 - 0.15 * q), 16, age * 0.14, 0xff5e1a, 1.2f);
                        double mx = ch.tx + (1 - q) * 4.5;
                        double my = ch.ty + (1 - q) * 14.0;
                        double mz = ch.tz + (1 - q) * 2.5;
                        fx(viewers, Particle.FLAME, mx, my, mz, 8, 0.45, 0.45, 0.45, 0.06);
                        fx(viewers, Particle.LAVA, mx, my, mz, 3, 0.3, 0.3, 0.3, 0);
                        dust(viewers, mx, my, mz, 0xfff8d6, 1.8f);
                    }
                    if (age == 0) sfx(viewers, zone, Sound.ENTITY_BLAZE_SHOOT, 0.7f, 0.55f);
                } else if (age == impactTick) {
                    // Phase 2: HERO IMPACT EXPLOSION!
                    fx(viewers, Particle.EXPLOSION_EMITTER, ch.tx, ch.ty + 0.6, ch.tz, 1, 0, 0, 0, 0);
                    fx(viewers, Particle.FLAME, ch.tx, ch.ty + 0.8, ch.tz, 45, 2.2, 0.8, 2.2, 0.25);
                    fx(viewers, Particle.LAVA, ch.tx, ch.ty + 0.5, ch.tz, 18, 2.0, 0.5, 2.0, 0);
                    ring(viewers, ch.tx, ch.ty + 0.2, ch.tz, rad, 24, 0, 0xffe27a, 1.5f);
                    sfx(viewers, zone, Sound.ENTITY_GENERIC_EXPLODE, 0.9f, 0.75f);
                } else if (age % 3 == 0) {
                    // Phase 3: lingering burning crater
                    ring(viewers, ch.tx, ch.ty + 0.1, ch.tz, rad, 14, age * 0.04, 0xcc3a1a, 1.0f);
                    for (int k = 0; k < 5; k++) {
                        double a = rng.nextDouble() * 2 * PI;
                        double d = sqrt(rng.nextDouble()) * rad * 0.9;
                        fx(viewers, Particle.FLAME, ch.tx + cos(a) * d, ch.ty + 0.2, ch.tz + sin(a) * d, 1, 0.1, 0.35, 0.1, 0.03);
                    }
                    if (age % 9 == 0) fx(viewers, Particle.LAVA, ch.tx, ch.ty + 0.2, ch.tz, 3, 2.0, 0.2, 2.0, 0);
                }
            }
            case "frost_nova" -> {
                double maxRad = 5.0;
                if (age <= 12) {
                    double q = 1 - pow(1 - age / 12.0, 3);
                    double r = 0.6 + maxRad * q;
                    ring(viewers, ch.ox, ch.oy + 0.18, ch.oz, r, 18, age * 0.12, 0x62c8f4, 1.25f);
                    ring(viewers, ch.ox, ch.oy + 0.45, ch.oz, r * 0.85, 10, -age * 0.15, 0xffffff, 0.95f);
                    fx(viewers, Particle.SNOWFLAKE, ch.ox, ch.oy + 0.4, ch.oz, 10, r * 0.5, 0.25, r * 0.5, 0.05);
                } else if (age % 4 == 0) {
                    double fade = 1.0 - (age - 12.0) / (ch.duration - 12.0);
                    ring(viewers, ch.ox, ch.oy + 0.12, ch.oz, maxRad * (0.9 + 0.08 * fade), 14, age * 0.03, 0xa6ecff, 0.85f);
                    for (int k = 0; k < 5; k++) {
                        double a = rng.nextDouble() * 2 * PI;
                        double d = sqrt(rng.nextDouble()) * maxRad;
                        fx(viewers, Particle.SNOWFLAKE, ch.ox + cos(a) * d, ch.oy + 0.2 + rng.nextDouble() * 1.4,
                                ch.oz + sin(a) * d, 1, 0.08, 0.1, 0.08, 0.02);
                    }
                }
            }
            case "flame_burst" -> {
                double rad = 3.5;
                if (age % 2 == 0) {
                    ring(viewers, ch.tx, ch.ty + 0.1, ch.tz, rad, 14, age * 0.1, 0xf2701f, 1.05f);
                    for (int k = 0; k < 5; k++) {
                        double a = age * 0.35 + k * (2 * PI / 5);
                        double r = rad * (0.25 + 0.65 * (1 - p));
                        fx(viewers, Particle.FLAME, ch.tx + cos(a) * r, ch.ty + 0.25 + p * 2.2, ch.tz + sin(a) * r, 1, 0.05, 0.15, 0.05, 0.03);
                    }
                }
                if (age % 12 == 0) sfx(viewers, zone, Sound.ITEM_FIRECHARGE_USE, 0.4f, 0.9f);
            }
            case "hunter_trap" -> {
                if (age % 4 == 0) {
                    double rad = 1.8;
                    int col = (age / 4) % 2 == 0 ? 0xffd84a : 0x3ddc84;
                    ring(viewers, ch.tx, ch.ty + 0.08, ch.tz, rad, 12, age * 0.05, col, 0.95f);
                    ring(viewers, ch.tx, ch.ty + 0.12, ch.tz, 0.55, 6, -age * 0.08, 0xff5a50, 0.8f);
                }
            }
            case "rapid_volley" -> {
                // 3 distinct staggered arrow waves at t = 0, 4, 8!
                if (age == 0 || age == 4 || age == 8) {
                    double base = 1.2 + (age / 4) * 0.2;
                    for (int lane = -1; lane <= 1; lane++) {
                        double sx = -ch.dirZ * lane * 0.42;
                        double sz = ch.dirX * lane * 0.42;
                        for (int step = 0; step < 6; step++) {
                            double dist = base + step * 1.45;
                            double ax = pLoc.getX() + sx + ch.dirX * dist;
                            double ay = pLoc.getY() + 1.25 + ch.dirY * dist;
                            double az = pLoc.getZ() + sz + ch.dirZ * dist;
                            dust(viewers, ax, ay, az, step == 5 ? 0xfff6d1 : 0x56f09e, step == 5 ? 1.0f : 0.78f);
                        }
                    }
                    fx(viewers, Particle.CRIT, pLoc.getX() + ch.dirX * 2.0, pLoc.getY() + 1.2, pLoc.getZ() + ch.dirZ * 2.0, 6, 0.3, 0.15, 0.3, 0.18);
                    sfx(viewers, pLoc, Sound.ITEM_CROSSBOW_SHOOT, 0.6f, 1.15f + (age / 4) * 0.12f);
                }
            }
            case "precise_shot" -> {
                if (age == 0 || age == 2 || age == 4) {
                    int rgb = age == 0 ? 0xffffff : (age == 2 ? 0xffe066 : 0xc48412);
                    for (int step = 1; step <= 18; step++) {
                        double dist = step * 1.05;
                        dust(viewers, ch.ox + ch.dirX * dist, ch.oy + 1.35 + ch.dirY * dist, ch.oz + ch.dirZ * dist,
                                rgb, age == 0 ? 1.1f : 0.75f);
                    }
                    if (age == 0) fx(viewers, Particle.ELECTRIC_SPARK, ch.ox + ch.dirX * 1.6, ch.oy + 1.35, ch.oz + ch.dirZ * 1.6, 10, 0.15, 0.15, 0.15, 0.12);
                }
            }
            case "shadow_step" -> {
                if (age % 2 == 0) {
                    fx(viewers, Particle.PORTAL, ch.ox, ch.oy + 1.0, ch.oz, 4, 0.35, 0.55, 0.35, 0.25);
                    fx(viewers, Particle.SQUID_INK, pLoc.getX(), pLoc.getY() + 0.9, pLoc.getZ(), 2, 0.25, 0.45, 0.25, 0.02);
                }
            }
            case "purifying_wave" -> {
                double r = 0.6 + 5.6 * (1 - pow(1 - p, 2));
                if (age % 2 == 0) {
                    ring(viewers, ch.ox, ch.oy + 0.35, ch.oz, r, 20, age * 0.08, 0x7ee88a, 1.15f);
                    ring(viewers, ch.ox, ch.oy + 0.85, ch.oz, r * 0.92, 12, -age * 0.1, 0xc8ffc4, 0.85f);
                    fx(viewers, Particle.GLOW, ch.ox, ch.oy + 0.5, ch.oz, 6, r * 0.4, 0.3, r * 0.4, 0.03);
                }
            }
            case "divine_sanctuary" -> {
                double rad = 6.5;
                if (age % 4 == 0) {
                    ring(viewers, ch.tx, ch.ty + 0.12, ch.tz, rad, 22, age * 0.03, 0xffe066, 1.15f);
                    ring(viewers, ch.tx, ch.ty + 0.18, ch.tz, rad * 0.48, 12, -age * 0.05, 0x7ee88a, 0.9f);
                    for (int k = 0; k < 4; k++) {
                        double a = age * 0.04 + k * (PI / 2);
                        double px = ch.tx + cos(a) * rad;
                        double pz = ch.tz + sin(a) * rad;
                        fx(viewers, Particle.END_ROD, px, ch.ty + 0.5 + (age % 20) * 0.1, pz, 1, 0.05, 0.25, 0.05, 0.01);
                    }
                    fx(viewers, Particle.HAPPY_VILLAGER, ch.tx, ch.ty + 0.8, ch.tz, 3, rad * 0.55, 0.4, rad * 0.55, 0);
                }
                if (age % 24 == 0) sfx(viewers, zone, Sound.BLOCK_BELL_RESONATE, 0.35f, 1.25f);
            }
            case "iron_wall", "unbreakable", "arcane_shield", "sacred_shield", "counter_stance", "guardian_bond" -> {
                // Orbiting aura / shield following the player for the full buff duration!
                if (age % 3 == 0) {
                    int rgb = switch (ch.id) {
                        case "iron_wall" -> 0x9bdcff;
                        case "unbreakable", "counter_stance" -> 0xffd84a;
                        case "arcane_shield" -> 0xc684ff;
                        case "sacred_shield" -> 0xffe066;
                        default -> 0x7ee88a;
                    };
                    double rad = ch.id.equals("unbreakable") ? 1.25 : 0.95;
                    for (int k = 0; k < 4; k++) {
                        double a = age * 0.18 + k * (PI / 2);
                        double py = pLoc.getY() + 0.9 + 0.35 * sin(age * 0.15 + k);
                        dust(viewers, pLoc.getX() + cos(a) * rad, py, pLoc.getZ() + sin(a) * rad, rgb, 1.0f);
                    }
                    if (age % 12 == 0) {
                        Particle spark = ch.id.equals("arcane_shield") ? Particle.ENCHANT : Particle.END_ROD;
                        fx(viewers, spark, pLoc.getX(), pLoc.getY() + 1.0, pLoc.getZ(), 3, 0.5, 0.5, 0.5, 0.04);
                    }
                    // First-person peripheral shield arc (caster only, keeps center crosshair clear).
                    if (caster.isOnline()) {
                        Location eye = caster.getEyeLocation();
                        double yawRad = Math.toRadians(eye.getYaw());
                        double fwdX = -sin(yawRad), fwdZ = cos(yawRad);
                        double rightX = -fwdZ, rightZ = fwdX;
                        double dist = 0.92;
                        double breath = 0.03 * sin(age * 0.22);
                        double sideW = 0.58 + breath;
                        var fpOpt = new Particle.DustOptions(Color.fromRGB(rgb), age <= 6 ? 1.05f : 0.72f);
                        // Left & right peripheral shield edges
                        double[] ys = {-0.26, 0.0, 0.24};
                        for (double dy : ys) {
                            double lx = eye.getX() + fwdX * dist - rightX * sideW;
                            double lz = eye.getZ() + fwdZ * dist - rightZ * sideW;
                            double rx = eye.getX() + fwdX * dist + rightX * sideW;
                            double rz = eye.getZ() + fwdZ * dist + rightZ * sideW;
                            caster.spawnParticle(Particle.DUST, lx, eye.getY() + dy, lz, 1, 0, 0, 0, 0, fpOpt);
                            caster.spawnParticle(Particle.DUST, rx, eye.getY() + dy, rz, 1, 0, 0, 0, 0, fpOpt);
                        }
                        // Bottom curved crest
                        double[] bs = {-0.34, 0.0, 0.34};
                        for (double s : bs) {
                            double bx = eye.getX() + fwdX * (dist + 0.04) + rightX * s;
                            double bz = eye.getZ() + fwdZ * (dist + 0.04) + rightZ * s;
                            double by = eye.getY() - (s == 0.0 ? 0.36 : 0.31);
                            caster.spawnParticle(Particle.DUST, bx, by, bz, 1, 0, 0, 0, 0, fpOpt);
                        }
                        if (age % 9 == 0) {
                            double sideSign = (age / 9) % 2 == 0 ? 1.0 : -1.0;
                            double gx = eye.getX() + fwdX * dist + rightX * (sideSign * sideW);
                            double gz = eye.getZ() + fwdZ * dist + rightZ * (sideSign * sideW);
                            Particle glint = ch.id.equals("arcane_shield") ? Particle.ENCHANT : Particle.END_ROD;
                            caster.spawnParticle(glint, gx, eye.getY() + 0.05, gz, 1, 0.04, 0.14, 0.04, 0.01);
                        }
                    }
                }
            }
            case "healing_light" -> {
                if (age % 3 == 0) {
                    double y = pLoc.getY() + 0.4 + p * 1.8;
                    ring(viewers, pLoc.getX(), y, pLoc.getZ(), 0.75 + 0.25 * p, 8, age * 0.15, 0x7ee88a, 0.95f);
                    fx(viewers, Particle.END_ROD, pLoc.getX(), y, pLoc.getZ(), 2, 0.3, 0.1, 0.3, 0.02);
                }
            }
            case "arcane_bolt" -> {
                if (age % 2 == 0) {
                    double dist = 1.4 + age * 1.5;
                    double bx = ch.ox + ch.dirX * dist;
                    double by = ch.oy + 1.3 + ch.dirY * dist;
                    double bz = ch.oz + ch.dirZ * dist;
                    dust(viewers, bx, by, bz, 0xc684ff, 1.15f);
                    fx(viewers, Particle.WITCH, bx, by, bz, 2, 0.12, 0.12, 0.12, 0.03);
                }
            }
            case "shield_bash", "heavy_strike" -> {
                if (age % 2 == 0) {
                    double dist = 1.0 + p * 2.2;
                    double bx = ch.ox + ch.dirX * dist;
                    double bz = ch.oz + ch.dirZ * dist;
                    fx(viewers, ch.id.equals("heavy_strike") ? Particle.FLAME : Particle.CRIT,
                            bx, ch.oy + 0.65, bz, 3, 0.25, 0.15, 0.25, 0.08);
                }
            }
            default -> {}
        }
    }

    private void drawCastDots(Player p, Pulse b, int age) {
        double sin = sin(b.yaw), cos = cos(b.yaw);
        int rgb = SkillArt.of(b.id).color();
        var body = new Particle.DustOptions(Color.fromRGB(rgb), .96f);
        var core = new Particle.DustOptions(Color.fromRGB(0xfff6d1), .56f);
        Particle secondary = secondaryParticle(b.id);
        double progress = (double) age / b.length;
        for (int i = (age / 2) % 2; i < 12; i += 2) {
            Point q = frame(b.id, i, progress);
            double wx = b.x + cos * q.side - sin * q.forward;
            double wy = b.y + q.up;
            double wz = b.z + sin * q.side + cos * q.forward;
            p.spawnParticle(Particle.DUST, wx, wy, wz, 1, 0, 0, 0, 0, i % 4 == 0 ? core : body);
            if (secondary != null && i % 4 == 2) {
                p.spawnParticle(secondary, wx, wy, wz, 1, .06, .06, .06, .02);
            }
        }
    }

    private void burstOnCast(Player p, Pulse b) {
        double sin = sin(b.yaw), cos = cos(b.yaw);
        double fx = b.x - sin * 1.45, fy = b.y + 1.15, fz = b.z + cos * 1.45;
        switch (b.id) {
            case "basic_vanguard" -> {
                p.spawnParticle(Particle.SWEEP_ATTACK, fx, fy, fz, 1, 0, 0, 0, 0);
                p.playSound(p.getLocation(), Sound.ENTITY_PLAYER_ATTACK_SWEEP, .6f, 1.0f);
            }
            case "heavy_strike" -> {
                p.spawnParticle(Particle.SWEEP_ATTACK, fx, fy, fz, 2, .25, .15, .25, 0);
                p.spawnParticle(Particle.CRIT, fx, fy, fz, 10, .35, .25, .35, .16);
                p.spawnParticle(Particle.FLAME, fx, fy - .2, fz, 6, .25, .15, .25, .05);
                p.playSound(p.getLocation(), Sound.ENTITY_PLAYER_ATTACK_STRONG, .8f, .72f);
                p.playSound(p.getLocation(), Sound.ITEM_MACE_SMASH_GROUND, .5f, 1.15f);
            }
            case "shield_bash" -> {
                p.spawnParticle(Particle.CRIT, fx, fy, fz, 12, .28, .28, .28, .18);
                p.spawnParticle(Particle.ELECTRIC_SPARK, fx, fy, fz, 8, .22, .22, .22, .08);
                p.playSound(p.getLocation(), Sound.ITEM_SHIELD_BLOCK, .85f, .85f);
            }
            case "counter_stance", "iron_wall" -> {
                p.spawnParticle(Particle.ENCHANTED_HIT, fx, fy, fz, 10, .38, .35, .38, .08);
                p.playSound(p.getLocation(), Sound.BLOCK_ANVIL_PLACE, .42f, 1.35f);
            }
            case "unbreakable" -> {
                p.spawnParticle(Particle.TOTEM_OF_UNDYING, b.x, b.y + 1.0, b.z, 16, .55, .65, .55, .12);
                p.playSound(p.getLocation(), Sound.ITEM_TOTEM_USE, .35f, 1.25f);
                p.playSound(p.getLocation(), Sound.BLOCK_BEACON_ACTIVATE, .55f, 1.1f);
            }
            case "basic_arcanist" -> {
                p.spawnParticle(Particle.WITCH, fx, fy, fz, 5, .15, .15, .15, .04);
                p.playSound(p.getLocation(), Sound.BLOCK_AMETHYST_BLOCK_CHIME, .5f, 1.45f);
            }
            case "arcane_bolt" -> {
                p.spawnParticle(Particle.WITCH, fx, fy, fz, 10, .2, .2, .2, .08);
                p.spawnParticle(Particle.ENCHANT, fx, fy, fz, 12, .35, .3, .35, .25);
                p.playSound(p.getLocation(), Sound.ENTITY_EVOKER_CAST_SPELL, .55f, 1.3f);
            }
            case "flame_burst" -> {
                p.spawnParticle(Particle.FLAME, fx, fy - .3, fz, 16, .55, .35, .55, .08);
                p.playSound(p.getLocation(), Sound.ENTITY_BLAZE_SHOOT, .75f, .9f);
            }
            case "frost_nova" -> {
                p.spawnParticle(Particle.SNOWFLAKE, b.x, b.y + .45, b.z, 22, 1.0, .25, 1.0, .06);
                p.spawnParticle(Particle.END_ROD, b.x, b.y + .35, b.z, 8, .75, .2, .75, .04);
                p.playSound(p.getLocation(), Sound.BLOCK_GLASS_BREAK, .7f, 1.4f);
                p.playSound(p.getLocation(), Sound.ENTITY_PLAYER_HURT_FREEZE, .65f, 1.15f);
            }
            case "arcane_shield" -> {
                p.spawnParticle(Particle.ENCHANT, b.x, b.y + 1.1, b.z, 16, .55, .55, .55, .2);
                p.playSound(p.getLocation(), Sound.BLOCK_AMETHYST_CLUSTER_HIT, .7f, 1.25f);
            }
            case "basic_ranger" -> {
                p.spawnParticle(Particle.CRIT, fx, fy, fz, 4, .12, .12, .12, .08);
                p.playSound(p.getLocation(), Sound.ENTITY_ARROW_SHOOT, .5f, 1.2f);
            }
            case "precise_shot" -> {
                p.spawnParticle(Particle.ELECTRIC_SPARK, fx, fy, fz, 8, .15, .15, .15, .12);
                p.playSound(p.getLocation(), Sound.ENTITY_ARROW_SHOOT, .75f, 1.45f);
            }
            case "hunter_trap" -> p.playSound(p.getLocation(), Sound.BLOCK_IRON_TRAPDOOR_CLOSE, .7f, .9f);
            case "shadow_step" -> {
                p.spawnParticle(Particle.SQUID_INK, b.x, b.y + 1.0, b.z, 14, .4, .65, .4, .05);
                p.playSound(p.getLocation(), Sound.ENTITY_ENDERMAN_TELEPORT, .6f, 1.35f);
            }
            case "basic_warden" -> {
                p.spawnParticle(Particle.END_ROD, fx, fy, fz, 4, .12, .12, .12, .03);
                p.playSound(p.getLocation(), Sound.BLOCK_AMETHYST_BLOCK_CHIME, .45f, 1.15f);
            }
            case "healing_light" -> {
                p.spawnParticle(Particle.HEART, b.x, b.y + 1.5, b.z, 5, .45, .35, .45, .02);
                p.playSound(p.getLocation(), Sound.ENTITY_PLAYER_LEVELUP, .4f, 1.6f);
            }
            case "sacred_shield", "guardian_bond" -> p.playSound(p.getLocation(), Sound.BLOCK_BELL_USE, .45f, 1.35f);
            case "purifying_wave" -> {
                p.spawnParticle(Particle.SPLASH, fx, fy - .3, fz, 12, .65, .2, .65, .08);
                p.playSound(p.getLocation(), Sound.BLOCK_BEACON_POWER_SELECT, .6f, 1.25f);
            }
            case "divine_sanctuary" -> {
                p.spawnParticle(Particle.TOTEM_OF_UNDYING, b.x, b.y + 1.2, b.z, 14, .85, .55, .85, .1);
                p.playSound(p.getLocation(), Sound.BLOCK_BELL_RESONATE, .75f, 1.15f);
            }
            default -> {}
        }
    }

    private static Particle secondaryParticle(String id) {
        return switch (id) {
            case "flame_burst", "meteor_fall", "dragon_roar" -> Particle.FLAME;
            case "frost_nova" -> Particle.SNOWFLAKE;
            case "arcane_bolt", "arcane_shield", "basic_arcanist" -> Particle.WITCH;
            case "shadow_step", "veil_of_shadow" -> Particle.PORTAL;
            case "healing_light", "sacred_shield", "divine_sanctuary", "guardian_bond", "celestial_blessing" -> Particle.END_ROD;
            case "heavy_strike", "shield_bash", "unbreakable" -> Particle.CRIT;
            case "precise_shot", "rapid_volley", "rain_of_arrows" -> Particle.ELECTRIC_SPARK;
            default -> null;
        };
    }

    void impact(Cast cast, UUID target, java.util.function.Function<Life, Player> online) {
        try {
            String id = cast.skill().id();
            if (SkillArt.of(id) == null) return;
            Player p = online.apply(cast.life());
            if (p == null) return;
            var victim = p.getWorld().getEntity(target);
            if (!(victim instanceof org.bukkit.entity.LivingEntity v) || !p.canSee(v) || v.isInvisible()
                    || v.getLocation().distanceSquared(p.getLocation()) > 32 * 32 || !p.hasLineOfSight(v)) return;
            var hitLoc = v.getLocation().add(0, v.getHeight() * .55, 0);
            p.spawnParticle(Particle.ELECTRIC_SPARK, hitLoc, 8, .18, .22, .18, .08);
            p.spawnParticle(Particle.CRIT, hitLoc, 6, .22, .22, .22, .14);
            Particle elem = secondaryParticle(id);
            if (elem != null && elem != Particle.CRIT && elem != Particle.ELECTRIC_SPARK) {
                p.spawnParticle(elem, hitLoc, 6, .25, .28, .25, .05);
            }
        } catch (RuntimeException e) { warn(e); }
    }

    private static void warn(RuntimeException e) {
        if (!warned) {
            warned = true;
            org.bukkit.Bukkit.getLogger().warning("Ashen cast particles unavailable: " + e.getClass().getSimpleName());
        }
    }
}
