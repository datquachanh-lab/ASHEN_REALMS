package com.ashenrealms.rpg.appearance;

import com.ashenrealms.rpg.race.Race;
import java.util.*;

/** Java 1.21.4 DefaultSkinHelper order. A slot belongs to a UUID, not to a gender. */
public record R4Roster(Map<Integer, Look> slots, Set<Integer> conflicts) {
    public enum Gender {
        MALE("Nam", 11), FEMALE("Nữ", 15);

        public final String label;
        public final int slot;

        Gender(String label, int slot) {
            this.label = label;
            this.slot = slot;
        }

        public static Optional<Gender> stored(String value, long createdAt) {
            return Arrays.stream(values()).filter(g -> g.encode(createdAt).equals(value)).findFirst();
        }

        public String encode(long createdAt) {
            return createdAt + "/" + name();
        }
    }

    public record Look(Race race, Gender gender, com.ashenrealms.rpg.classes.PlayerClass role) {
        public Look(Race race, Gender gender) { this(race,gender,null); }
        String key(boolean slim) { return asset(slim)+(role==null?"":"#"+role.getId()); }

        public Look {
            Objects.requireNonNull(race);
            Objects.requireNonNull(gender);
        }

        public String asset(boolean slim) {
            return "/r4/" + race.getId() + "/" + gender.name().toLowerCase(Locale.ROOT)
                    + "/" + (slim ? "Slim" : "Classic") + ".png";
        }
    }

    private static final List<String> NAMES = List.of(
            "alex", "ari", "efe", "kai", "makena", "noor", "steve", "sunny", "zuri");

    public static int slot(UUID uuid) {
        return Math.floorMod(uuid.hashCode(), 2 * NAMES.size());
    }

    static boolean slim(int slot) {
        return slot < NAMES.size();
    }

    static String path(int slot) {
        if (slot < 0 || slot >= 2 * NAMES.size()) throw new IllegalArgumentException("Invalid skin slot");
        return "assets/minecraft/textures/entity/player/" + (slim(slot) ? "slim/" : "wide/")
                + NAMES.get(slot % NAMES.size()) + ".png";
    }

    public R4Roster {
        slots = Collections.unmodifiableMap(new TreeMap<>(slots));
        conflicts = Set.copyOf(conflicts);
    }

    /** Keep the existing ZIP only when every occupied slot, including unresolved slots,
     * already renders correctly. Empty slots are discarded on the next real publication. */
    boolean canReuse(Map<Integer,Look> published,Set<UUID> online) {
        if (online.isEmpty()) return published.isEmpty();
        for (UUID player:online) {
            int index=slot(player);
            if (!Objects.equals(slots.get(index),published.get(index))) return false;
        }
        return true;
    }

    /** Include unselected and still-loading players. A shared slot must never use last-writer wins. */
    public static R4Roster resolve(Map<UUID, Optional<Look>> online) {
        Map<Integer, Optional<Look>> seen = new HashMap<>();
        Set<Integer> conflicts = new HashSet<>();
        online.forEach((uuid, look) -> {
            int index = slot(uuid);
            var prior = seen.putIfAbsent(index, look);
            if (prior != null && !prior.equals(look)) conflicts.add(index);
        });
        Map<Integer, Look> visible = new TreeMap<>();
        seen.forEach((index, look) -> {
            if (!conflicts.contains(index)) look.ifPresent(value -> visible.put(index, value));
        });
        return new R4Roster(visible, conflicts);
    }
}
