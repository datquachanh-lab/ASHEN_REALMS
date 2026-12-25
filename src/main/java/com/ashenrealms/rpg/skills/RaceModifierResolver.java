package com.ashenrealms.rpg.skills;

public final class RaceModifierResolver {
    private RaceModifierResolver() {}

    public static double fireBonus(String attacker, String element) {
        return "drakari".equals(attacker) && "FIRE".equals(element) ? .04 : 0;
    }
    public static double frostResistance(String target, String element) {
        return "drakari".equals(target) && "FROST".equals(element) ? -.03 : 0;
    }
    public static double critMultiplier(String race) { return "seraphim".equals(race) ? 1.47 : 1.50; }
    public static double dodgeCost(String race) { return "umbrakin".equals(race) ? 22.5 : 25; }
    public static double activeHeal(String race, double amount) { return "umbrakin".equals(race) ? amount * .97 : amount; }
    public static double critChance(double stat, boolean predator, double skillBonus) {
        return Math.clamp(stat + (predator ? 12 : 0) + skillBonus, 0, 100);
    }
}
