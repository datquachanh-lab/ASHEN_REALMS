package com.ashenrealms.rpg.skills;

import java.util.Locale;
import java.util.Set;

/** Stable binding between catalog IDs and the handlers reserved for the kit stage. */
public enum SkillBehaviorId {
    BASIC_VANGUARD("vanguard", 1, "secondary-multiplier", "secondary-targets"),
    BASIC_ARCANIST("arcanist", 1),
    BASIC_RANGER("ranger", 1),
    BASIC_WARDEN("warden", 1, "mp-on-hit", "icd-sec"),
    SHIELD_BASH("vanguard", 2, "stun-sec"),
    HEAVY_STRIKE("vanguard", 3, "windup-poise-dr", "stunned-bonus", "def-reduction"),
    IRON_WALL("vanguard", 4, "dr"),
    COUNTER_STANCE("vanguard", 5, "parry-reduction", "refund-sta", "stagger-sec"),
    UNBREAKABLE("vanguard", 7, "dr", "shield-cap", "shield-hp-ratio"),
    ARCANE_BOLT("arcanist", 2, "mark-sec", "detonation-base-ratio", "refund-mp", "burn-refund-mp", "icd-sec", "flight-speed"),
    FLAME_BURST("arcanist", 3, "burn-ratio", "ticks", "chill-bonus"),
    FROST_NOVA("arcanist", 4, "root-sec", "slow", "boss-slow"),
    ARCANE_SHIELD("arcanist", 5, "shield-base", "int-factor", "wis-factor", "shield-cap", "pulse-growth", "poise-dr"),
    METEOR_FALL("arcanist", 7, "descent-sec", "tick-base", "tick-multiplier", "ticks", "stun-sec", "stun-radius"),
    PRECISE_SHOT("ranger", 2, "crit-points", "trapped-bonus", "flight-speed"),
    RAPID_VOLLEY("ranger", 3),
    HUNTER_TRAP("ranger", 4, "arm-sec", "lifetime-sec", "root-sec", "exposed-crit-ratio"),
    SHADOW_STEP("ranger", 5, "speed-bonus", "iframe-sec", "post-dodge-lock-sec", "max-vertical"),
    RAIN_OF_ARROWS("ranger", 7, "wave-sec", "descent-sec", "slow"),
    HEALING_LIGHT("warden", 2, "heal-growth", "self-splash"),
    SACRED_SHIELD("warden", 3, "shield-cap", "solo-pulse-base", "solo-pulse-multiplier", "solo-pulse-radius", "solo-pulse-icd-sec", "res-bonus"),
    PURIFYING_WAVE("warden", 4, "heal-base", "heal-multiplier", "heal-growth", "knockback", "cleanse-count", "immunity-sec"),
    GUARDIAN_BOND("warden", 5, "redirect-ratio", "solo-def-res", "solo-poise-dr", "hp-per-sec", "ticks"),
    DIVINE_SANCTUARY("warden", 7, "heal-base", "heal-multiplier", "heal-growth", "tick-sec", "slow", "dr"),
    HUMAN_RESOLVE("human", 6, "outgoing-bonus"),
    ELVEN_FOCUS("high_elf", 6, "cdr", "ultimate-shave-sec", "total-cdr-cap", "skill-floor-sec", "action-floor-sec"),
    MOUNTAIN_STANCE("dwarf", 6, "dr"),
    DRAGON_ROAR("drakari", 6, "slow"),
    PREDATOR_INSTINCT("beastfolk", 6, "crit-points"),
    VEIL_OF_SHADOW("umbrakin", 6, "lost-sight-sec", "trail-sec"),
    CELESTIAL_BLESSING("seraphim", 6, "shield-cap", "hp-ratio", "wis-factor", "ally-ratio", "ally-count", "lockout-sec");

    final String owner;
    final int slot;
    final Set<String> parameterKeys;

    SkillBehaviorId(String owner, int slot, String... parameterKeys) {
        this.parameterKeys = Set.of(parameterKeys);
        this.owner = owner;
        this.slot = slot;
    }

    public String id() {
        return name().toLowerCase(Locale.ROOT);
    }

    public boolean microGcd() {
        return this == COUNTER_STANCE || this == ARCANE_SHIELD || this == ELVEN_FOCUS || this == VEIL_OF_SHADOW;
    }
}
