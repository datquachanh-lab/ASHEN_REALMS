package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.database.DeadJoinFixture;
import com.ashenrealms.rpg.resources.*;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.io.TempDir;
import java.nio.file.Path;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import static com.ashenrealms.rpg.resources.ResourceType.*;
import static com.ashenrealms.rpg.resources.PassiveRecovery.Event.*;
import static org.junit.jupiter.api.Assertions.*;

class RecoveryPulsesTest {
    DeadJoinFixture fixture;
    ResourceManager resources;
    RecoveryPulses pulses;
    Life life;
    boolean ready = true;

    @BeforeEach void setup(@TempDir Path dir) throws Exception {
        fixture = new DeadJoinFixture(dir, 40);
        resources = fixture.resources;
        life = new Life(new SessionKey(fixture.id, 14), 2, UUID.randomUUID());
        pulses = new RecoveryPulses(resources);
        var gate = resources.beginCustody(fixture.id, 1, 14);
        tick(0);
        assertFalse(resources.hasActiveEntry(fixture.id));
        assertTrue(resources.completeCustody(fixture.read(gate),14,fixture.stats));
        tick(5000);
        assertEquals(40, value(HP));
    }
    @AfterEach void close() { if (fixture != null) fixture.close(); }

    double value(ResourceType type) { return resources.getCurrent(fixture.id,type); }
    double max(ResourceType type) { return resources.getMax(fixture.id,type); }
    void tick(long ms) {
        pulses.pulse(life,1,ms*1_000_000,false,false,()->ready,t->false);
    }

    void seal(long ms,boolean tagged){
        pulses.pulse(life,1,ms*1_000_000,false,tagged,()->ready,t->false,true);
    }
    void rest(long ms,boolean tagged,boolean seal){
        pulses.pulse(life,1,ms*1_000_000,false,tagged,()->ready,t->false,seal,true);
    }
    @Test void safeBonusOnlyForWholeIntervalsAndOnlyHp(){
        double base=max(HP)*.03;
        rest(6000,false,false);
        assertEquals(40+base,value(HP),1e-8);
        rest(7000,false,false);
        assertEquals(40+base*3,value(HP),1e-8);
        tick(8000);
        assertEquals(40+base*4,value(HP),1e-8);
        assertEquals(20+max(MP)*.18,value(MP),1e-8);
    }
    @Test void restingCannotBypassDamageOrTagAndSealCannotOverheal(){
        pulses.note(life,TOOK_HIT);
        rest(6000,false,true);
        rest(12000,false,true);
        rest(13000,true,true);
        assertEquals(40,value(HP));
        rest(14000,false,true);
        assertEquals(40+max(HP)*.066,value(HP),1e-8);
        rest(90000,false,true);
        assertEquals(max(HP),value(HP));
    }
    @Test void onlyWholeOutOfCombatIntervalsGainSealAndNeverExceedCap(){
        double base=max(HP)*.03;
        seal(6000,false);
        assertEquals(40+base,value(HP),1e-8);
        seal(7000,false);
        assertEquals(40+base*2.1,value(HP),1e-8);
        assertEquals(20+max(MP)*.12,value(MP),1e-8);
        seal(8000,true);
        assertEquals(40+base*2.1,value(HP),1e-8);
        tick(9000);
        assertEquals(40+base*3.1,value(HP),1e-8);
        seal(10000,false);
        seal(90000,false);
        assertEquals(max(HP),value(HP),1e-8);
    }
    @Test void sealRespectsDamageAndAdmission(){
        seal(6000,false);
        double before=value(HP);
        pulses.note(life,TOOK_HIT);
        seal(7000,false);
        seal(8000,false);
        assertEquals(before,value(HP));
        ready=false;
        seal(18000,false);
        assertEquals(before,value(HP));
    }
    @Test void defenseIsProjectedForPositiveDefenseOnly(){
        assertEquals(105,PaperCombat.incomingDefense(100,true),1e-8);
        assertEquals(100,PaperCombat.incomingDefense(100,false));
        assertEquals(-5,PaperCombat.incomingDefense(-5,true));
        assertEquals(0,PaperCombat.incomingDefense(0,true));
    }
    @Test void combatAndDodgeSettleAgainstRealPools() {
        pulses.note(life,DEALT_DAMAGE);
        pulses.note(life,DODGED);
        tick(5050);
        tick(6250);
        assertEquals(20,value(STA));
        tick(7250);
        assertEquals(20+8+.025*max(STA),value(STA),1e-8);
        assertEquals(40,value(HP));
        tick(12050);
        assertEquals(40+.03*max(HP),value(HP),1e-8);
    }

    @Test void holdingQuoteDoesNotRefillOrAccrueCredit() {
        pulses.pulse(life,1,8_000_000_000L,false,false,()->true,t->t==MP);
        assertEquals(20,value(MP));
        assertTrue(value(STA)>20);
        pulses.note(life,SPENT_MP);
        tick(8050);
        tick(10550);
        assertEquals(20,value(MP));
        tick(11550);
        assertEquals(20+.06*max(MP),value(MP),1e-8);
    }

    @Test void noOfflineOrPendingCatchup() {
        ready=false;
        tick(6050);
        ready=true;
        tick(90000);
        assertEquals(40,value(HP));
        resources.openingSession(fixture.id,15);
        tick(92000);
        assertTrue(resources.finishOpening(fixture.id,15));
        tick(97000);
        assertEquals(40,value(HP));
    }

    @Test void notificationCanRetireLifeBeforeOtherCredits() {
        AtomicInteger calls=new AtomicInteger();
        resources.registerListener(new ResourceChangeListener() {
            public void onResourceRestored(UUID id,ResourceType t,double delta,double after) {
                calls.incrementAndGet();
                pulses.retire(life);
            }
        });
        tick(6000);
        assertEquals(1,calls.get());
        tick(7000);
        assertEquals(1,calls.get());
    }

    @Test void staleEntryGenerationAndSnapshotCannotRestore() {
        var entry=resources.getResources(fixture.id).orElseThrow();
        var basis=entry.snapshot();
        assertFalse(resources.restorePassive(entry,2,basis,HP,1));
        assertFalse(resources.restorePassive(entry,1,basis,HP,100000));
        assertTrue(resources.restorePassive(entry,1,basis,HP,2));
        assertFalse(resources.restorePassive(entry,1,basis,HP,2));
        var beforeQuit=entry.snapshot();
        resources.unloadAndSaveAsync(fixture.id).join();
        var gate=resources.beginCustody(fixture.id,1,15);
        assertTrue(resources.completeCustody(fixture.read(gate),15,fixture.stats));
        assertEquals(42,value(HP));
        assertFalse(resources.restorePassive(entry,1,beforeQuit,HP,2));
        assertEquals(42,value(HP));
    }

    @Test void fullPoolsNoNotifications() {
        tick(120000);
        var calls=new AtomicInteger();
        resources.registerListener(new ResourceChangeListener() {
            public void onResourceRestored(UUID id, ResourceType t,double delta,double after) { calls.incrementAndGet(); }
        });
        tick(130000);
        assertEquals(0,calls.get());
    }

    @Test void raisingMaxDoesNotRetroactivelyHealDuringSlowTick() {
        double original = max(HP);
        assertTrue(resources.setMax(fixture.id, HP, original + 100).isSuccess());
        tick(8000);
        assertEquals(40, value(HP), 1e-8);
        assertTrue(value(MP) > 20);
        tick(9000);
        assertEquals(40 + .03 * max(HP), value(HP), 1e-8);
    }

    @Test void lowerMaxDoesNotEraseCombatOrManaDelay() {
        pulses.note(life, COMBAT_CAST);
        pulses.note(life, SPENT_MP);
        tick(5100);
        assertTrue(resources.setMax(fixture.id, MP, max(MP) - 1).isSuccess());
        tick(6500);
        tick(7600);
        assertEquals(20, value(MP));
        tick(8600);
        assertEquals(20 + 1.5 + .005 * max(MP), value(MP), 1e-8);
        assertEquals(40, value(HP));
    }

    @Test void staleEpochCannotAttachToReconnectedPoolsEvenWithPositiveGate() {
        pulses.retire(life);
        resources.unloadAndSaveAsync(fixture.id).join();
        var gate = resources.beginCustody(fixture.id, 1, 15);
        assertTrue(resources.completeCustody(fixture.read(gate),15,fixture.stats));
        tick(6100);
        tick(7100);
        assertEquals(40, value(HP));
        life = new Life(new SessionKey(fixture.id,15), 2, life.world());
        tick(7200);
        assertEquals(40, value(HP));
        tick(8200);
        assertEquals(40 + .03 * max(HP), value(HP), 1e-8);
    }

    @Test void reconnectDoesNotCreditTimeAwayOrReplayPreviousLifeEvents() {
        var old = life;
        pulses.note(old, TOOK_HIT);
        pulses.retire(old);
        resources.unloadAndSaveAsync(fixture.id).join();
        var gate = resources.beginCustody(fixture.id, 1, 15);
        life = new Life(new SessionKey(fixture.id,15), 2, old.world());
        tick(6000);
        assertTrue(resources.completeCustody(fixture.read(gate),15,fixture.stats));
        tick(96000);
        assertEquals(40, value(HP));
        assertEquals(20, value(STA));
        pulses.note(old, DODGED);
        pulses.retire(old);
        tick(96500);
        assertEquals(40 + .015 * max(HP), value(HP), 1e-8);
        assertEquals(20 + .5 * (25 + .10 * max(STA)), value(STA), 1e-8);
    }

    private void reconnect(long epoch, long ms) {
        resources.unloadAndSaveAsync(fixture.id).join();
        var gate = resources.beginCustody(fixture.id, 1, epoch);
        life = new Life(new SessionKey(fixture.id,epoch), 2, life.world());
        tick(ms - 10);
        assertTrue(resources.completeCustody(fixture.read(gate),epoch,fixture.stats));
        tick(ms);
    }

    @Test void hitThenTwoReconnectsRetainOnlyOriginalDeadlines() {
        pulses.note(life, TOOK_HIT);
        tick(5100);
        pulses.suspend(life, 5_400_000_000L);
        reconnect(15, 6400);
        tick(6550);
        assertEquals(40, value(HP));
        assertEquals(20, value(POISE));
        pulses.suspend(life, 6_700_000_000L);
        reconnect(16, 8100);
        tick(9100);
        assertEquals(20, value(POISE));
        tick(9600);
        assertEquals(20 + .06 * max(POISE), value(POISE), 1e-8);
        tick(11100);
        assertEquals(40, value(HP));
        tick(11600);
        assertEquals(40 + .015 * max(HP), value(HP), 1e-8);
    }

    @Test void pendingEventsSurviveDisconnectBeforePulse() {
        pulses.note(life, COMBAT_CAST);
        pulses.note(life, SPENT_MP);
        pulses.note(life, DODGED);
        pulses.suspend(life, 5_100_000_000L);
        reconnect(15, 5600);
        tick(6300);
        assertEquals(20, value(STA));
        tick(7600);
        assertEquals(20, value(MP));
        assertTrue(value(STA) > 20);
        tick(8100);
        assertEquals(20 + .5 * (1.5 + .005 * max(MP)), value(MP), 1e-8);
        assertEquals(40, value(HP));
    }

    @Test void worldChangeCannotRestartOrRemoveTimer() {
        pulses.note(life, DEALT_DAMAGE);
        tick(5100);
        pulses.suspend(life, 5_200_000_000L);
        life = new Life(life.session(), 3, UUID.randomUUID());
        tick(6000);
        tick(11100);
        assertEquals(40, value(HP));
        tick(12100);
        assertEquals(40 + .03 * max(HP), value(HP), 1e-8);
    }

    @Test void deathClearsPausedTimersBeforeRespawn() {
        pulses.note(life, TOOK_HIT);
        pulses.suspend(life, 5_100_000_000L);
        pulses.died(life);
        life = new Life(life.session(), 3, life.world());
        tick(5200);
        tick(6200);
        assertEquals(40 + .03 * max(HP), value(HP), 1e-8);
    }

    @Test void expiredPauseDoesNotCreditOfflineTime() {
        pulses.note(life, TOOK_HIT);
        pulses.suspend(life, 5_100_000_000L);
        pulses.prune(11_100_000_000L);
        reconnect(15, 20000);
        assertEquals(40, value(HP));
        assertEquals(20, value(POISE));
        tick(21000);
        assertEquals(40 + .03 * max(HP), value(HP), 1e-8);
    }
}
