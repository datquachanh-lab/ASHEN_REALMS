package com.ashenrealms.rpg.combat;

/** Synchronizes vanilla health changes made outside the skill pipeline without resetting combat control state. */
public final class MobEntityHealth {
    private MobEntityHealth() {}
    public static void observed(NonPlayerCombatRegistry registry,CombatTarget.NonPlayerTarget target,double health) {
        if(!Double.isFinite(health) || health<0)throw new IllegalArgumentException("Invalid entity health");
        var pool=registry.pool(target);
        if(pool!=null && pool.raid==null && pool.hp>0){
            if(health<pool.hp)pool.pursuit.interrupt();
            pool.hp=Math.min(pool.maxHp,health);
        }
    }

    /** Called only after the host AI has ruled out a target. Never heal raid-owned HP. */
    public static boolean idle(NonPlayerCombatRegistry registry,CombatTarget.NonPlayerTarget target,int tick,int cadence){
        var pool=registry.pool(target);
        if(pool==null || pool.raid!=null || pool.hp<=0 || pool.hp>=pool.maxHp)return false;
        if(pool.casting || pool.breaks.stagger!=null){
            pool.pursuit.interrupt();
            return false;
        }
        if(!pool.pursuit.due(tick,cadence))return false;
        pool.hp=Math.min(pool.maxHp,pool.hp+pool.maxHp/10.0);
        if(pool.hp==pool.maxHp)pool.pursuit.interrupt();
        return true;
    }
}
