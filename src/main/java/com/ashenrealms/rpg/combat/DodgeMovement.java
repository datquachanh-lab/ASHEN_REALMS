package com.ashenrealms.rpg.combat;

/** Movement port preserves fall accumulation even if a server velocity setter changes it. */
public final class DodgeMovement {
    public interface Body {
        double yaw();
        double vertical();
        boolean grounded();
        float fallDistance();
        void setVelocity(CombatLife.Motion motion);
        void setFallDistance(float distance);
    }

    private DodgeMovement() {}

    public static boolean apply(CombatLife life, SessionKey key, boolean umbrakin, double agility, Body body) {
        if (!life.dodge(key, umbrakin, agility)) return false;
        float fall = body.fallDistance();
        var motion = life.motion(key, body.yaw(), body.vertical(), body.grounded());
        body.setVelocity(motion);
        body.setFallDistance(fall);
        return true;
    }
}
