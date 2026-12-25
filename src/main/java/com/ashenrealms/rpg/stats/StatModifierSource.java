package com.ashenrealms.rpg.stats;

/**
 * Origin category for a stat or resource modifier, used for deduplication,
 * auditing, and future ASHEN GUARD / UI inspection.
 */
public enum StatModifierSource {
    BASE,
    RACE,
    CLASS,
    EQUIPMENT,
    BUFF,
    DEBUFF,
    ADMIN
}
