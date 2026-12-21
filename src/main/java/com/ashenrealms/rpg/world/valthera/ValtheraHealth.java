package com.ashenrealms.rpg.world.valthera;

/** Paper stores float HP. Only convert back when a change came from outside Core. */
public record ValtheraHealth(double logicalMax, double bodyMax) {
    public ValtheraHealth {
        if (!Double.isFinite(logicalMax) || !Double.isFinite(bodyMax) || logicalMax<=0
                || bodyMax<1 || bodyMax>Float.MAX_VALUE) throw new IllegalArgumentException("Health scale");
    }

    public double display(double hp) {
        if (!Double.isFinite(hp) || hp<0 || hp>logicalMax) throw new IllegalArgumentException("Core HP");
        if (hp==0) return 0;
        float cap=(float)bodyMax;
        if (cap>bodyMax) cap=Math.nextDown(cap);
        return Math.max(Float.MIN_NORMAL,Math.min(cap,(float)(bodyMax*(hp/logicalMax))));
    }

    public double logical(double hp) {
        if (!Double.isFinite(hp) || hp<0 || hp>bodyMax) throw new IllegalArgumentException("Body HP");
        return hp==display(logicalMax) ? logicalMax : logicalMax*(hp/bodyMax);
    }
}
