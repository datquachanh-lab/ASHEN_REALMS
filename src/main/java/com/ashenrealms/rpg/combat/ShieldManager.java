package com.ashenrealms.rpg.combat;

import com.ashenrealms.rpg.skills.ShieldGrantEvent;
import java.util.*;
import java.util.function.Consumer;
import static com.ashenrealms.rpg.skills.ShieldGrantEvent.Kind.*;

/** Commit the layer mutation before dispatching callbacks. A combat transaction may defer the dispatch until HP/Poise commit. */
public final class ShieldManager {
    public record Notice(long grantId, ShieldGrantEvent event) {}
    private static final class Layer {
        final long sequence;
        final UUID correlation,caster;
        final String skill;
        final CombatClock.Deadline expiry;
        double amount;
        boolean touched;
        Layer(long sequence,UUID correlation,UUID caster,String skill,double amount,CombatClock.Deadline expiry) {
            this.sequence=sequence; this.correlation=correlation; this.caster=caster; this.skill=skill;
            this.amount=amount; this.expiry=expiry;
        }
    }
    private final Map<UUID,SessionKey> owners=new HashMap<>();
    private final Map<SessionKey,LinkedHashMap<String,Layer>> pools=new HashMap<>();
    private final List<Consumer<Notice>> observers=new ArrayList<>();
    private final ArrayDeque<Notice> events=new ArrayDeque<>();
    private long lastGrant;
    private int depth;
    private boolean publishing;

    public Runnable observe(Consumer<Notice> observer) {
        observers.add(Objects.requireNonNull(observer)); return () -> observers.remove(observer);
    }
    void begin() { depth++; }
    void end() {
        if (--depth!=0 || publishing) return;
        publishing=true;
        try {
            while (!events.isEmpty()) {
                Notice n=events.remove();
                for (var observer:List.copyOf(observers)) observer.accept(n);
            }
        } finally { publishing=false; }
    }
    private void event(SessionKey key,Layer layer,ShieldGrantEvent.Kind kind,double amount,boolean melee) {
        if (!observers.isEmpty()) events.add(new Notice(layer.sequence,new ShieldGrantEvent(UUID.randomUUID(),
                layer.correlation,layer.skill,layer.caster,key.uuid(),kind,amount,layer.touched,melee)));
    }
    private boolean admit(SessionKey key) {
        SessionKey old=owners.get(key.uuid());
        if (old!=null && old.sessionEpoch()>key.sessionEpoch()) return false;
        if (old!=null && !old.equals(key)) clearSession(old);
        owners.put(key.uuid(),key);
        return true;
    }
    public double grant(SessionKey key,ShieldGrant grant,double maxHp,long now) {
        return grant(key,grant,maxHp,now,null,key.uuid(),grant.sourceId());
    }
    public double grant(SessionKey key,ShieldGrant grant,double maxHp,long now,UUID correlation,UUID caster,String skill) {
        if (!Double.isFinite(maxHp) || maxHp<=0) throw new IllegalArgumentException("Invalid maximum HP");
        begin();
        try {
            if (!admit(key)) return 0;
            expire(key,now);
            var layers=pools.computeIfAbsent(key,k -> new LinkedHashMap<>());
            Layer old=layers.get(grant.sourceId());
            double previous=old==null?0:old.amount;
            double others=layers.entrySet().stream().filter(e -> !e.getKey().equals(grant.sourceId()))
                    .mapToDouble(e -> e.getValue().amount).sum();
            double amount=Math.min(Math.max(previous,grant.amount()),Math.max(0,.45*maxHp-others));
            if (old!=null) event(key,old,REPLACED,0,false);
            if (amount>0) {
                lastGrant=Math.incrementExact(lastGrant);
                layers.put(grant.sourceId(),new Layer(lastGrant,correlation==null?new UUID(0,lastGrant):correlation,
                        caster,skill,amount,new CombatClock.Deadline(now,grant.durationNanos())));
            } else layers.remove(grant.sourceId());
            if (layers.isEmpty()) pools.remove(key);
            return Math.max(0,amount-previous);
        } finally { end(); }
    }
    public Absorption absorb(SessionKey key,double damage,long now) { return absorb(key,damage,now,false); }
    public Absorption absorb(SessionKey key,double damage,long now,boolean melee) {
        if (!Double.isFinite(damage) || damage<0) throw new IllegalArgumentException("Invalid damage");
        begin();
        try {
            if (!admit(key)) return new Absorption(0,damage,false);
            expire(key,now);
            var layers=pools.get(key);
            if (layers==null) return new Absorption(0,damage,false);
            var entries=new ArrayList<>(layers.entrySet());
            entries.sort(Comparator.<Map.Entry<String,Layer>>comparingLong(e ->
                    e.getValue().expiry.durationNanos()-(now-e.getValue().expiry.startedAt())).thenComparingLong(e->e.getValue().sequence));
            double remaining=damage, absorbed=0; boolean broke=false;
            for (var entry:entries) {
                if (remaining==0) break;
                Layer l=entry.getValue(); double spent=Math.min(l.amount,remaining);
                remaining-=spent; absorbed+=spent; l.amount-=spent; l.touched=true;
                event(key,l,ABSORBED,spent,melee);
                if (l.amount==0) { layers.remove(entry.getKey()); event(key,l,BROKEN,0,melee); broke=true; }
            }
            if (layers.isEmpty()) pools.remove(key);
            return new Absorption(absorbed,remaining,broke);
        } finally { end(); }
    }
    private void expire(SessionKey key,long now) {
        var layers=pools.get(key); if (layers==null) return;
        layers.values().removeIf(l -> {
            if (l.expiry.isActiveAt(now)) return false;
            event(key,l,EXPIRED,0,false); return true;
        });
        if (layers.isEmpty()) pools.remove(key);
    }
    public void sweepExpired(long now) {
        begin(); try { for (var key:List.copyOf(pools.keySet())) expire(key,now); } finally { end(); }
    }
    public double totalShield(SessionKey key,long now) {
        begin(); try {
            if (!admit(key)) return 0;
            expire(key,now); var layers=pools.get(key);
            return layers==null?0:layers.values().stream().mapToDouble(l->l.amount).sum();
        } finally { end(); }
    }
    public void clearSession(SessionKey key) {
        begin(); try {
            owners.remove(key.uuid(),key); var layers=pools.remove(key);
            if (layers!=null) layers.values().forEach(l -> event(key,l,CLEARED,0,false));
        } finally { end(); }
    }
    public int activeSessionCount() { return pools.size(); }

    public double peekTotalShield(SessionKey key, long now) {
        var layers = pools.get(key);
        if (layers == null) return 0;
        double total = 0;
        for (Layer layer : layers.values()) {
            if (layer.expiry.isActiveAt(now)) total += layer.amount;
        }
        return total;
    }
}
