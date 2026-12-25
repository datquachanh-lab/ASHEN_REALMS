package com.ashenrealms.rpg.stats;

/** Damage before shield absorption and HP saturation. */
public record DamageResult(double finalDamage, boolean critical) {}
