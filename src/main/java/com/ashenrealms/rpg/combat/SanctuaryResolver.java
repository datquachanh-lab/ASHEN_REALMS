package com.ashenrealms.rpg.combat;

import java.util.function.Consumer;
import java.util.function.IntFunction;
import java.util.function.Supplier;

public final class SanctuaryResolver<T> {
    private final IntFunction<T> floorSpawn;
    private final Supplier<T> nexus;
    private final Supplier<T> fallback;
    private final Consumer<String> warning;

    public SanctuaryResolver(IntFunction<T> floorSpawn, Supplier<T> nexus, Supplier<T> fallback, Consumer<String> warning) {
        this.floorSpawn = floorSpawn;
        this.nexus = nexus;
        this.fallback = fallback;
        this.warning = warning;
    }

    public T resolve(int floor) {
        T spawn = floorSpawn.apply(floor);
        if (spawn != null) return spawn;
        spawn = nexus.get();
        if (spawn != null) return spawn;
        warning.accept("No Sanctuary for floor " + floor + " and world_nexus unavailable; using server world spawn.");
        return fallback.get();
    }
}
