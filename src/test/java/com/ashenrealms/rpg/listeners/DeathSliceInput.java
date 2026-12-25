package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DeathDurability.*;
import com.ashenrealms.rpg.items.WeaponCustody;
import com.ashenrealms.rpg.items.ItemInstance;
import java.util.*;
import com.ashenrealms.rpg.crafting.TransactionCoordinator.Operation;
import static org.junit.jupiter.api.Assertions.*;

/** Access the real event window and CAS with the existing map-backed test PDC. No Bukkit calls. */
public final class DeathSliceInput {
    private final DeathWindow events = new DeathWindow();
    private final WeaponMetadataTest stack = new WeaponMetadataTest();
    private final UUID world = UUID.randomUUID();
    private final Thread fixtureThread = Thread.currentThread();
    private int writes;

    public DeathSliceInput() { stack.setup(); }
    public UUID owner() { return stack.owner; }
    public UUID instance() { return stack.id; }
    public int revision() { return (int) stack.tags.get("item_revision"); }
    public int writes() { return writes; }
    public WeaponCustody live(SessionKey key, int slot) {
        return new WeaponCustody(UUID.fromString((String)stack.tags.get("item_owner")),
                (Long)stack.tags.get("character_generation"),key.sessionEpoch(),slot,
                UUID.fromString((String)stack.tags.get("item_instance_id")),
                (String)stack.tags.get("item_template_id"),revision());
    }

    public Snapshot confirmed(SessionKey key, boolean routed, boolean keep, State state,
                              WeaponCustody held, int durability) {
        var s = new Snapshot(owner(),1,key.sessionEpoch(),UUID.randomUUID(),world,
                routed ? "ENTITY_ATTACK" : "FALL",routed,keep,state,held,durability);
        events.captureAtDeathClaim(s);
        assertEquals(s,events.confirm(key,world,true,false,keep));
        events.captureAtDeathClaim(s);
        assertNull(events.confirm(key,world,true,false,keep));
        return s;
    }

    private final Map<UUID,PaperWeapons.Pending> pending = new HashMap<>();

    public void beginUpgrade(Operation op, WeaponCustody.Change change) {
        assertSame(fixtureThread,Thread.currentThread());
        assertNull(pending.put(owner(),new PaperWeapons.Pending(op,change)));
    }

    public Snapshot interrupted(SessionKey key, ItemInstance original, boolean keep) {
        var capture = new Snapshot(owner(),1,key.sessionEpoch(),UUID.randomUUID(),world,
                "FALL",false,false,State.MUTATION_PENDING,null,-1).captureUpgrade(pending.get(owner()).change(),original);
        events.captureAtDeathClaim(capture);
        var confirmed = events.confirm(key,world,true,false,keep);
        assertNotNull(confirmed);
        assertEquals(keep,confirmed.keepInventory());
        assertEquals(pending.remove(owner()).change(),confirmed.upgrade().change());
        return confirmed;
    }

    public void lateNotification(Operation op) {
        assertSame(fixtureThread,Thread.currentThread());
        assertNull(PaperWeapons.takePending(pending,op,op.generation(),op.epoch()));
    }

    public void retire(SessionKey key) { events.retire(key); }
    public boolean retained(WeaponCustody proof, SessionKey key, int slot) {
        return DeathWindow.sameCustody(proof, live(key,slot),key.uuid(),1,key.sessionEpoch(),1);
    }
    public void apply(Plan plan) {
        assertSame(fixtureThread,Thread.currentThread());
        var expected = new HashMap<>(stack.tags);
        if (plan.advance()) {
            PaperAssetResolver.compareAndSet(stack.pdc,plan.before(),plan.after().revision());
            expected.put("item_revision",plan.after().revision());
            writes++;
        }
        assertEquals(expected,stack.tags);
    }
}
