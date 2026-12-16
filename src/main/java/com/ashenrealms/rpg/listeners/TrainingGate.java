package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.Location;
import org.bukkit.Material;

import java.util.HashMap;
import java.util.Map;

/** Main thread only. A request never captures the Player or World across the database read. */
final class TrainingGate {
    private static final long TIMEOUT = 5_000_000_000L;
    record Request(Life life, long generation, long started) {}
    private final Map<Life, Request> pending = new HashMap<>();

    Request begin(Life life, long generation, long now) {
        if (life == null || generation <= 0) return null;
        Request prior = pending.get(life);
        if (prior != null && now - prior.started() < TIMEOUT) return null;
        Request next = new Request(life, generation, now);
        pending.put(life, next);
        return next;
    }

    boolean finish(Request request, long now) {
        if (request == null || pending.get(request.life()) != request) return false;
        pending.remove(request.life());
        return now - request.started() >= 0 && now - request.started() < TIMEOUT;
    }

    void retire(Life life) { pending.remove(life); }

    static boolean safeLanding(Location target) {
        if (target == null || !target.isWorldLoaded()) return false;
        var world = target.getWorld();
        int x = target.getBlockX(), y = target.getBlockY(), z = target.getBlockZ();
        if (world == null || !world.getName().equals("floor_01_valthera")
                || target.getX() != x + 0.5 || target.getZ() != z + 0.5 || target.getY() != y
                || y <= world.getMinHeight() || y >= world.getMaxHeight() - 1
                || !world.isChunkLoaded(x >> 4, z >> 4) || !world.getWorldBorder().isInside(target)) return false;
        return world.getBlockAt(x, y - 1, z).getType() == Material.LODESTONE
                && world.getBlockAt(x, y, z).getType() == Material.AIR
                && world.getBlockAt(x, y + 1, z).getType() == Material.AIR;
    }
}
