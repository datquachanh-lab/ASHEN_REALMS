package com.ashenrealms.rpg.skills;

public interface SkillEventObserver {
    void onHit(HitReport hit);
    void onShield(ShieldGrantEvent grant);
}
