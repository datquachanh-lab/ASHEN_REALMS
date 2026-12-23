package com.ashenrealms.rpg.combat;

/** Synchronizes vanilla health changes made outside the skill pipeline without resetting combat control state. */
public final class MobEntityHealth {
    private MobEntityHealth() {}
    public static void observed(NonPlayerCombatRegistry registry,CombatTarget.NonPlayerTarget target,double health) {
        if(!Double.isFinite(health) || health<0)throw new IllegalArgumentException("Invalid entity health");
        var pool=registry.pool(target);
        if(pool!=null && pool.raid==null && pool.hp>0)pool.hp=Math.min(pool.maxHp,health);
    }
}
