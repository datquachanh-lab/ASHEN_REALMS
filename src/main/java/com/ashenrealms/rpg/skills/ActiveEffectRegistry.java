package com.ashenrealms.rpg.skills;

import com.ashenrealms.rpg.combat.CombatClock;
import java.util.*;
import java.util.function.IntConsumer;
import static com.ashenrealms.rpg.skills.SkillPorts.*;

/** Single-threaded register. A new grant of the same key replaces the old generation. */
public final class ActiveEffectRegistry {
    public enum Kind { DOT, GROUND_ZONE, PROJECTILE, TRAP, MARK, TEMP_BUFF }
    public record Key(Life source, UUID target, Kind kind, String name) {}
    private final CombatClock clock;
    private final WorldPort world;
    private final Map<Key,Entry> entries = new LinkedHashMap<>();
    private static final class Entry {
        Life recipientLife;
        long nonPlayerGeneration;
        double value;
        long next, period, ends;
        int ordinal, count;
        boolean cleanseable;
        Runnable onCleanse;
        boolean recipientOwned;
        IntConsumer action;
    }
    public ActiveEffectRegistry(CombatClock clock, WorldPort world) { this.clock = clock; this.world = world; }
    public static long nanos(double seconds) { return Math.round(seconds * 1e9); }
    public static Key key(Cast c, UUID target, Kind kind, String name) { return new Key(c.life(), target, kind, name); }

    public void buff(Key key, double amount, double seconds, boolean cleanseable) {
        putBuff(key, amount, clock.monotonicNanos() + nanos(seconds), cleanseable);
    }

    void putBuff(Key key, double amount, long ends, boolean cleanseable) {
        if (cleanseable && strongest(key.target(), "cleanse-immunity") > 0) return;
        Entry entry = new Entry();
        entry.recipientLife = world.lifeOf(key.target());
        entry.nonPlayerGeneration = world.nonPlayerGeneration(key.target());
        // A landed player movement lock follows the target's accepted DR duration. Keep the
        // source in the key to distinguish concurrent marks, never to run a callback.
        if (key.kind() == Kind.MARK && playerControl(key.name()) && entry.recipientLife != null) {
            if (!world.current(key.source()) || !targetCurrent(key, entry)) return;
            entry.recipientOwned = true;
        }
        entry.value = amount;
        entry.ends = ends;
        entry.cleanseable = cleanseable;
        entries.remove(key);
        entries.put(key, entry);
    }

    static boolean playerControl(String name) {
        return "control-STUN".equals(name) || "control-STAGGER".equals(name) || "control-ROOT".equals(name);
    }

    CombatClock.Deadline remainingStun(Life target) {
        return remainingControl(target, false);
    }

    CombatClock.Deadline remainingRoot(Life target) {
        return remainingControl(target, true);
    }

    // STAGGER is a hard control on the HUD, not a Poise break or a STUN mark.
    private CombatClock.Deadline remainingControl(Life target, boolean root) {
        long now = clock.monotonicNanos();
        long left = 0;
        for (var item : entries.entrySet()) {
            Entry e = item.getValue();
            if (e.recipientOwned && target.equals(e.recipientLife)
                    && root == "control-ROOT".equals(item.getKey().name())) {
                left = Math.max(left, e.ends - now);
            }
        }
        return left > 0 ? new CombatClock.Deadline(now, left) : null;
    }

    public double value(Key key) {
        Entry entry = entries.get(key);
        if (entry == null) return 0;
        if (clock.monotonicNanos() - entry.ends >= 0 || !valid(key, entry)) {
            entries.remove(key);
            return 0;
        }
        return entry.value;
    }

    public double strongest(UUID target, String name) {
        double strongest = 0;
        for (Key key : List.copyOf(entries.keySet())) {
            if (target.equals(key.target()) && name.equals(key.name())) strongest = Math.max(strongest, value(key));
        }
        return strongest;
    }

    public void remove(Key key) { entries.remove(key); }

    /** Encounter marks have no player caster. The recipient life owns their entire lifetime. */
    public boolean encounterCastLocked(Life receiver) {
        return value(new Key(receiver,receiver.id(),Kind.MARK,"control-STUN"))>0
                || value(new Key(receiver,receiver.id(),Kind.MARK,"control-STAGGER"))>0;
    }

    void extendMark(Key key,CombatClock.Deadline accepted) {
        Entry old=entries.get(key);
        long until=accepted.startedAt()+accepted.durationNanos();
        if (old==null || until-old.ends>0) putBuff(key,1,until,true);
    }
    public void remove(UUID target, String name) {
        entries.keySet().removeIf(k -> target.equals(k.target()) && name.equals(k.name()));
    }
    public List<String> cleanse(UUID target, int limit) {
        List<String> removed = new ArrayList<>();
        List<Runnable> callbacks = new ArrayList<>();
        var iterator = entries.entrySet().iterator();
        long now = clock.monotonicNanos();
        while (iterator.hasNext() && removed.size() < limit) {
            var item = iterator.next();
            if (item.getValue().cleanseable && target.equals(item.getKey().target())) {
                if (now - item.getValue().ends < 0 && valid(item.getKey(), item.getValue())) {
                    removed.add(item.getKey().name());
                    if (item.getValue().onCleanse!=null) callbacks.add(item.getValue().onCleanse);
                }
                iterator.remove();
            }
        }
        callbacks.forEach(Runnable::run);
        return removed;
    }

    public void schedule(Key key, double delay, double interval, int count, boolean cleanseable, IntConsumer action) {
        schedule(key,delay,interval,count,cleanseable,action,null);
    }
    void schedule(Key key, double delay, double interval, int count, boolean cleanseable, IntConsumer action, Runnable onCleanse) {
        if (count < 1 || delay < 0 || interval <= 0) throw new IllegalArgumentException("Invalid phase schedule");
        if (cleanseable && strongest(key.target(), "cleanse-immunity") > 0) return;
        Entry entry = new Entry();
        entry.recipientLife = world.lifeOf(key.target());
        entry.nonPlayerGeneration = world.nonPlayerGeneration(key.target());
        entry.next = clock.monotonicNanos() + nanos(delay);
        entry.period = nanos(interval);
        entry.ends = entry.next + (count - 1L) * entry.period + 1;
        entry.count = count;
        entry.value = 1;
        entry.action = action;
        entry.onCleanse = onCleanse;
        entry.cleanseable = cleanseable;
        entries.remove(key);
        entries.put(key, entry);
    }

    public void advance() {
        long now = clock.monotonicNanos();
        for (var item : new ArrayList<>(entries.entrySet())) {
            Key key = item.getKey();
            Entry e = item.getValue();
            if (entries.get(key) != e) continue;
            if (!valid(key, e)) {
                entries.remove(key);
                continue;
            }
            if (e.action == null) {
                if (now - e.ends >= 0) entries.remove(key);
                continue;
            }
            if (now - e.next < 0) continue;
            long skipped = (now - e.next) / e.period;
            if (skipped >= e.count - e.ordinal) {
                entries.remove(key);
                continue;
            }
            e.ordinal += (int) skipped;
            int emitting = e.ordinal++;
            if (e.ordinal == e.count) entries.remove(key);
            else {
                e.next = now + e.period;
                e.ends = e.next + (e.count - e.ordinal - 1L) * e.period + 1;
            }
            e.action.accept(emitting);
        }
    }

    private boolean valid(Key key, Entry entry) {
        // A player movement lock follows the accepted life until expiry or retirement, just like CombatLife.
        // A missing entity view alone is not a new session and must not erase its cleanseable mark.
        if (entry.recipientOwned) return world.current(entry.recipientLife);
        return world.current(key.source()) && targetCurrent(key, entry);
    }

    private boolean targetCurrent(Key key,Entry entry) {
        return world.liveTarget(key.target(),key.source().world()) && (entry.recipientLife==null ? entry.nonPlayerGeneration==world.nonPlayerGeneration(key.target()) : world.current(entry.recipientLife));
    }
    public void clear() { entries.clear(); }

    public void clearSession(Life life) {
        entries.entrySet().removeIf(e -> life.equals(e.getValue().recipientLife)
                || (!e.getValue().recipientOwned && e.getKey().source().equals(life)));
    }

    public record Sample(double value, long remainingNanos) {}

    /** Inspect only existing entries for this player life. No world queries or registry maintenance. */
    public Map<String, Sample> peekEffects(Life recipient, long now) {
        Map<String, Sample> result = new HashMap<>();
        for (var item : entries.entrySet()) {
            Key key = item.getKey();
            Entry entry = item.getValue();
            if (!recipient.id().equals(key.target()) || !recipient.equals(entry.recipientLife)) continue;
            long remaining = entry.ends - now;
            if (remaining <= 0 || entry.action != null) continue;
            Sample old = result.get(key.name());
            if (old == null || entry.value > old.value()
                    || (entry.value == old.value() && remaining > old.remainingNanos())) {
                result.put(key.name(), new Sample(entry.value, remaining));
            }
        }
        return Map.copyOf(result);
    }
}
