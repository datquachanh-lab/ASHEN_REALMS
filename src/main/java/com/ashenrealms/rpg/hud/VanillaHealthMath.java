package com.ashenrealms.rpg.hud;

import static com.ashenrealms.rpg.resources.ResourceType.HP;

public final class VanillaHealthMath {
    private VanillaHealthMath() {}

    public static VanillaHealthView compute(HudPlayerSnapshot snapshot) {
        if (snapshot == null) return VanillaHealthView.SKIP;
        var values = snapshot.resources().snapshot();
        return compute(values.getCurrent(HP), values.getMax(HP), snapshot.combat().shieldTotal(),
                snapshot.combat().alive(), snapshot.ready());
    }

    public static VanillaHealthView compute(double hp, double maxHp, double shield, boolean lifeAlive, boolean ready) {
        if (!ready || !lifeAlive || !Double.isFinite(hp) || !Double.isFinite(maxHp) || !Double.isFinite(shield)
                || hp <= 0 || maxHp <= 0 || shield < 0) return VanillaHealthView.SKIP;
        double health = Math.max(0.5, 20 * Math.clamp(hp / maxHp, 0, 1));
        return new VanillaHealthView(health, 20 * Math.clamp(shield / maxHp, 0, .45), true);
    }
}
