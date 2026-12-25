package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatTarget.NonPlayerTarget;
import java.util.*;
import java.util.function.*;

/** Main thread only. One first strike per continuously observed Evoker warmup. */
final class SummonWindow {
    private record Claim(int tick, Runnable reward) {
        boolean valid(int now) { return Integer.compareUnsigned(now-tick,20)<=0; }
    }
    private record Release(int tick, Runnable reward, BooleanSupplier cancelled) {}
    private final Map<NonPlayerTarget,Claim> pending=new HashMap<>();
    private final List<Release> released=new ArrayList<>();

    void arm(NonPlayerTarget mob,int tick,Runnable reward) {
        pending.putIfAbsent(mob,new Claim(tick,reward));
    }
    boolean waiting(NonPlayerTarget mob) { return pending.containsKey(mob); }
    void retire(NonPlayerTarget mob) { pending.remove(mob); }

    boolean release(NonPlayerTarget mob,int tick,BooleanSupplier cancelled) {
        Claim first=pending.remove(mob);
        if (first==null || !first.valid(tick) || cancelled.getAsBoolean()) return false;
        released.add(new Release(tick,first.reward,cancelled));
        return true;
    }

    void finish(int tick,Predicate<NonPlayerTarget> warming) {
        // Check the final event result after other listeners. Never retain events across ticks.
        var check=List.copyOf(released);
        released.clear();
        pending.entrySet().removeIf(e -> !e.getValue().valid(tick) || !warming.test(e.getKey()));
        for (Release r:check) if (r.tick==tick && r.cancelled.getAsBoolean()) r.reward.run();
    }
    void clear() { pending.clear(); released.clear(); }
}
