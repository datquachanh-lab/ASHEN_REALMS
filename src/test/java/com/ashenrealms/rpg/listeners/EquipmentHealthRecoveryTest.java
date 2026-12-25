package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.CharacterData;
import com.ashenrealms.rpg.character.SessionRegistry;
import com.ashenrealms.rpg.combat.*;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.stats.*;
import com.ashenrealms.rpg.utils.MessageUtils;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.resources.ResourceType.HP;
import static org.junit.jupiter.api.Assertions.*;

class EquipmentHealthRecoveryTest {
    private final UUID id = UUID.randomUUID();
    private final SessionRegistry sessions = new SessionRegistry();
    private final SessionKey key = sessions.beginSession(id);
    private final ResourceManager resources = new ResourceManager(ResourceMaxChangePolicy.CLAMP_CURRENT);
    private final StatManager stats = new StatManager(null, null, null);
    private final CombatLife life = new CombatLife(sessions, resources, CombatClock.system());
    private final CharacterData data = new CharacterData(id,"A",null,null,1,0,1,0,null,true,1,1)
            .withIdentity(1,null);
    private final AtomicInteger changes = new AtomicInteger();

    EquipmentHealthRecoveryTest() {
        assertTrue(life.enter(key));
        // Reproduce the measured caps independently of the Paper listener and YAML loader.
        stats.addCustomResourceModifier(id, new ResourceModifier("base-hp",StatModifierSource.BASE,
                HP, ModifierOperation.FLAT,245.95));
        resources.loadOrInitializeAsync(id, gear(true),true,1).join();
        resources.registerListener(new ResourceChangeListener() {
            public void onResourceMaxUpdated(UUID owner, ResourceType type, double max, double value) {
                if (type == HP) changes.incrementAndGet();
            }
        });
        assertEquals(389.5925,resources.getMax(id,HP),1e-8);
    }

    private CharacterStats gear(boolean equipped) {
        if (equipped) stats.addCustomResourceModifier(id,new ResourceModifier("weapon",
                StatModifierSource.EQUIPMENT, HP, ModifierOperation.FLAT,43.6425));
        else stats.removeCustomResourceModifier(id,"weapon");
        return stats.recalculate(data,key.sessionEpoch());
    }

    private boolean reconcile() {
        return DeathPenaltyListener.syncBeforeRecovery(life,key,1,stats,resources);
    }

    @Test void retiredSkillLifeNeedsNoMailboxToRecoverAtUnequippedCap() {
        resources.applyLossUpToCurrent(id,HP,Double.MAX_VALUE);
        assertTrue(life.claim(key)>0);
        gear(false);
        assertTrue(reconcile());
        assertEquals(0,resources.getCurrent(id,HP));
        assertEquals(345.95,resources.getMax(id,HP),1e-8);
        var calls = new AtomicInteger();
        assertTrue(life.recover(key,calls::incrementAndGet));
        assertEquals(345.95,resources.getCurrent(id,HP),1e-8);
        assertFalse(life.recover(key,calls::incrementAndGet));
        assertEquals(1,calls.get());
        assertTrue(resources.syncEquipmentMax(id,1,gear(true),"pickup"));
        assertEquals(345.95,resources.getCurrent(id,HP),1e-8);
        assertEquals(389.5925,resources.getMax(id,HP),1e-8);
    }

    @Test void revokeClampsOnceAndLateNotificationDoesNotStack() {
        var plain = gear(false);
        assertTrue(resources.syncEquipmentMax(id,1,plain,"death"));
        assertTrue(reconcile());
        resources.syncMaxResources(id,plain);
        assertEquals(1,changes.get());
        assertEquals(345.95,resources.getCurrent(id,HP),1e-8);
        assertTrue(resources.isDirty(id));
        assertTrue(resources.syncEquipmentMax(id,1,gear(true),"pickup"));
        assertEquals(2,changes.get());
        assertEquals(345.95,resources.getCurrent(id,HP),1e-8);
    }

    @Test void injuredPlayerNeverGainsHpOnUnequipOrEquip() {
        resources.consume(id,HP,100);
        var before = resources.getSnapshot(id).orElseThrow();
        assertTrue(resources.syncEquipmentMax(id,1,gear(false),"unequip"));
        assertTrue(resources.syncEquipmentMax(id,1,gear(true),"equip"));
        for (var type : ResourceType.values())
            assertEquals(before.getCurrent(type),resources.getCurrent(id,type));
    }

    @Test void foreignOrMissingResourceEntryIsNeverRecreated() {
        var plain=gear(false);
        assertFalse(resources.syncEquipmentMax(id,2,plain,"stale"));
        assertFalse(resources.syncEquipmentMax(id,1,stats.recalculateUnassigned(UUID.randomUUID()),"foreign"));
        assertEquals(389.5925,resources.getCurrent(id,HP),1e-8);
        resources.remove(id);
        assertFalse(reconcile());
        assertFalse(resources.hasActiveEntry(id));
    }

    @Test void staleEpochCannotApplyNewStatsToOldSession() {
        gear(false);
        assertTrue(sessions.endSession(id,key.sessionEpoch()));
        var next=sessions.beginSession(id);
        assertFalse(reconcile());
        assertTrue(life.enter(next));
        assertFalse(DeathPenaltyListener.syncBeforeRecovery(life,next,1,stats,resources));
        assertEquals(0,changes.get());
    }

    @Test void profileNeverCombinesTwoDifferentCaps() {
        var plain=gear(false);
        var profile=MessageUtils.buildProfileLines(data,plain,resources.getSnapshot(id).orElseThrow());
        assertTrue(profile.stream().anyMatch(l->l.contains("HP 390/390") && l.contains("đang đồng bộ")));
        assertTrue(reconcile());
        assertTrue(MessageUtils.buildProfileLines(data,plain,resources.getSnapshot(id).orElseThrow())
                .stream().anyMatch(l->l.contains("HP 346/346") && !l.contains("đang đồng bộ")));
        assertTrue(MessageUtils.buildProfileLines(data,plain,null).stream().anyMatch(l->l.contains("HP ?/?")));
    }
}
