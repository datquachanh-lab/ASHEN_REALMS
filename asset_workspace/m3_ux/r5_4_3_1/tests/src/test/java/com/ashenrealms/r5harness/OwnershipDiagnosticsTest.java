package com.ashenrealms.r5harness;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.TestFactory;
import org.junit.jupiter.api.DynamicTest;
import java.util.*;
import java.util.stream.Stream;
import static org.junit.jupiter.api.Assertions.*;

class OwnershipDiagnosticsTest {
    private final UUID owner = UUID.fromString("aaaaaaaa-0000-0000-0000-000000000001");
    private final UUID other = UUID.fromString("aaaaaaaa-0000-0000-0000-000000000002");
    private final OwnedResourceRegistry registry = new OwnedResourceRegistry();

    @Test void uniqueTagRegistration_RES04_T01() {
        var record = registry.registerNpc("Own_1",owner,"model",0);
        assertEquals("own_1",record.tag());
        assertEquals(owner,registry.getNpcUuid("OWN_1"));
        assertTrue(registry.isOwned(owner));
        assertEquals(Map.of("own_1",owner),registry.snapshotTags());
    }

    @TestFactory Stream<DynamicTest> rejectsIndexCollisions() {
        record Case(String id,String tag,UUID uuid) {}
        return Stream.of(new Case("RES04-T02","owned",other),new Case("RES04-T03","OWNED",other),
                new Case("RES04-T04","different",owner),new Case("RES04-T05","owned",owner),
                new Case("invalid tag", "two words",other),new Case("missing UUID","new",null))
                .map(c -> DynamicTest.dynamicTest(c.id(),() -> {
                    var reg = new OwnedResourceRegistry();
                    reg.registerNpc("owned",owner,"model",0);
                    assertThrows(IllegalArgumentException.class,() -> reg.registerNpc(c.tag(),c.uuid(),"m",1));
                    assertEquals(Map.of("owned",owner),reg.snapshotTags());
                    assertTrue(reg.isOwned(owner));
                    assertFalse(reg.isOwned(other));
                }));
    }

    @Test void cleanupFailureRetainsOnlyFailedEntity_RES04_T08_RES06_T09() {
        registry.registerNpc("a",owner,"model",0);
        registry.registerNpc("b",other,"model",0);
        var disposed = new HashSet<UUID>();
        assertThrows(IllegalStateException.class,() -> registry.clearOwnedOnly(r -> {
            if (r.uuid().equals(owner)) throw new IllegalStateException("fixture failure");
            disposed.add(r.uuid());
        }));
        assertEquals(Set.of(other),disposed);
        assertEquals(Map.of("a",owner),registry.snapshotTags());
        assertTrue(registry.isOwned(owner));
        assertFalse(registry.isOwned(other));
        assertTrue(registry.removeNpc("A",r -> disposed.add(r.uuid())));
        assertFalse(registry.removeNpc("a",r -> fail()));
        assertEquals(0,registry.clearOwnedOnly(r -> fail()));
        assertEquals(Set.of(owner,other),disposed);
        assertFalse(registry.isOwned(owner));
    }

    @Test void trackerCreationFailureRollsBackOnlyNewEntity_RES04_T06_T07() {
        registry.registerNpc("existing",owner,"model",0);
        var cleaned = new ArrayList<UUID>();
        assertThrows(IllegalStateException.class,() -> registry.initializeNpc("new",other,"model",0,
                () -> { throw new IllegalStateException("backend rejected"); },r -> cleaned.add(r.uuid()),() -> fail("Already registered")));
        assertEquals(List.of(other),cleaned);
        assertEquals(Map.of("existing",owner),registry.snapshotTags());
        assertFalse(registry.isOwned(other));
    }

    @Test void rejectedRegistrationAfterSpawnUsesOnlyFreshObject_RES04_T06() {
        registry.registerNpc("reserved",owner,"model",0);
        var freshRemoved = new boolean[1];
        assertThrows(IllegalArgumentException.class,() -> registry.initializeNpc("reserved",other,"model",1,
                () -> fail("Must reject before tracker creation"),r -> fail("Must never dispose existing owner"),
                () -> freshRemoved[0] = true));
        assertTrue(freshRemoved[0]);
        assertEquals(Map.of("reserved",owner),registry.snapshotTags());
        assertFalse(registry.isOwned(other));
    }

    @Test void rollbackFailureAfterTagCollisionRetainsBothUuidsAndBothErrors() {
        registry.registerNpc("reserved",owner,"model",0);
        var failure = assertThrows(IllegalArgumentException.class,() -> registry.initializeNpc("reserved",other,"model",1,
                () -> fail(),r -> fail(),() -> { throw new IllegalStateException("fresh removal failed"); }));
        assertEquals("fresh removal failed",failure.getSuppressed()[0].getMessage());
        assertEquals(owner,registry.getNpcUuid("reserved"));
        assertEquals(2,registry.ownedCount());
        assertTrue(registry.isOwned(other));
        var recovery = registry.snapshotTags().entrySet().stream().filter(e -> e.getValue().equals(other)).findFirst().orElseThrow();
        assertTrue(registry.removeNpc(recovery.getKey(),r -> assertEquals(other,r.uuid())));
        assertFalse(registry.isOwned(other));
        assertTrue(registry.isOwned(owner));
    }

    @Test void existingUuidCannotBeRemovedByFailedRegistration() {
        registry.registerNpc("original",owner,"model",0);
        assertThrows(IllegalArgumentException.class,() -> registry.initializeNpc("new",owner,"model",0,
                () -> fail(),r -> fail(),() -> fail("Existing resource must survive")));
        assertEquals(Map.of("original",owner),registry.snapshotTags());
    }

    @Test void emptyRegistryResponse_RES07_T08() {
        var result = AshenR5SandboxHarness.diagnosticEnvelope(owner);
        assertEquals(Map.of("entityUuid",owner,"trackers",List.of()),result);
    }

    @Test void unknownEntityResponse_RES07_T09() {
        var result = AshenR5SandboxHarness.diagnosticEnvelope(null);
        assertEquals(Map.of("error","UNKNOWN_TARGET","trackers",List.of()),result);
    }

    @Test void cleanupFailureDuringInitializationRetainsRecoveryIndexes() {
        var thrown = assertThrows(IllegalStateException.class,() -> registry.initializeNpc("retry",other,"model",0,
                () -> { throw new IllegalStateException("renderer failed"); },r -> { throw new IllegalStateException("remove failed"); },() -> fail("Already registered")));
        assertEquals(1,thrown.getSuppressed().length);
        assertEquals(Map.of("retry",other),registry.snapshotTags());
        assertTrue(registry.removeNpc("retry",r -> assertEquals(other,r.uuid())));
        assertFalse(registry.isOwned(other));
    }

    @Test void preflightRejectsBeforeSpawn_RES04_T11() {
        registry.registerNpc("old",owner,"model",0);
        assertFalse(registry.canRegister("OLD"));
        assertFalse(registry.canRegister(""));
        assertFalse(registry.canRegister(null));
        assertTrue(registry.canRegister("new"));
    }

    private Map<String,Object> report(int identity, String category, boolean closed,
                                      AnimationController.ManagedTrackerState state,String clip) {
        return AshenR5SandboxHarness.diagnostic(owner,identity,"model",category,closed,state,
                List.of(),false,null,"NOT_OBSERVED",bone -> {
                    if (closed) fail("Closed backend was sampled");
                    return !"chest".equals(bone) || clip == null ? null : Map.of("clip",clip,"iterator","PLAY_ONCE");
                });
    }
    @SuppressWarnings("unchecked")
    private String value(Map<String,Object> record,String bone,String key) {
        var bones = (Map<String, Map<String,Object>>) record.get("bones");
        return (String) bones.get(bone).get(key);
    }

    @Test void failedAdoptionAttemptsExactCloseAndPreservesCleanupFailure() {
        var events = new ArrayList<String>();
        var failure = assertThrows(IllegalStateException.class, () -> AshenR5SandboxHarness.initializeOrClose(
                () -> { events.add("hook"); throw new IllegalStateException("visibility rejected"); },
                () -> { events.add("close fresh tracker"); throw new IllegalStateException("close rejected"); }));
        assertEquals(List.of("hook","close fresh tracker"),events);
        assertEquals("close rejected",failure.getSuppressed()[0].getMessage());
    }

    @Test void nullAdoptionRollsBackAndNeverReportsSuccessfulPlayback() {
        var closes = new ArrayList<String>();
        assertNull(AshenR5SandboxHarness.initializeOrClose(() -> null,() -> closes.add("scoped")));
        assertEquals(List.of("scoped"),closes);
    }

    @Test void crossWorldAndDeathTransferOnlyRemoveAndRememberOwnedIdentities() {
        var sameNameForeign = new Object();
        var owned = new Object();
        var closed = new ArrayList<Object>();
        var pending = new LinkedHashSet<String>();
        AshenR5SandboxHarness.detachForTransfer(List.of(sameNameForeign,owned),tr -> tr == owned,
                tr -> "human_male_r542",closed::add,pending);
        assertEquals(List.of(owned),closed);
        assertEquals(Set.of("human_male_r542"),pending);
        assertThrows(IllegalStateException.class,() -> AshenR5SandboxHarness.detachForTransfer(List.of(owned),
                tr -> true,tr -> "failed",tr -> { throw new IllegalStateException("close rejected"); },pending));
        assertFalse(pending.contains("failed"));
    }

    @Test void failedPlayerCloseStillRunsOtherTrackersNpcCleanupAndPersistence() {
        var operations = new ArrayList<String>();
        var failure = assertThrows(IllegalStateException.class,() -> AshenR5SandboxHarness.runCleanup(List.of(
                () -> { operations.add("tracker1"); throw new IllegalStateException("close"); },
                () -> operations.add("tracker2"),
                () -> { operations.add("NPCs"); throw new IllegalStateException("npc"); },
                () -> operations.add("persist"))));
        assertEquals(List.of("tracker1","tracker2","NPCs","persist"),operations);
        assertEquals(2,failure.getSuppressed().length);
    }

    @Test void borrowedTrackerCannotInheritEquipmentAndDebugVisibility() {
        var intent = List.of("helmet_t7");
        var submitted = new AshenR5SandboxHarness.SubmittedVisibility(Set.of("helmet_t1"),false);
        for (String category : List.of("OWNED_TRACKER","BORROWED_OR_OBSERVED_TRACKER","ADVERSARIAL_TEST_FIXTURE")) {
            var row = AshenR5SandboxHarness.diagnostic(owner,7,"human",category,false,null,intent,true,submitted,false,b -> null);
            assertEquals(intent,row.get("entityRequestedEquipment"));
            assertEquals(true,row.get("entityRequestedHideHead"));
            assertEquals("OWNED_TRACKER".equals(category) ? Set.of("helmet_t1") : "UNKNOWN",row.get("equipped"));
            assertEquals("OWNED_TRACKER".equals(category) ? false : "UNKNOWN",row.get("hideHead"));
        }
    }

    @TestFactory Stream<DynamicTest> trackerRecords() {
        record Case(String id, String clip, boolean closed, boolean managed, String category) {}
        return Stream.of(new Case("RES07-T01 valid running","rpg_skill",false,true,"OWNED_TRACKER"),
                new Case("RES07-T02 second has no animation",null,false,true,"OWNED_TRACKER"),
                new Case("RES07-T03 two clips","dash",false,true,"OWNED_TRACKER"),
                new Case("RES07-T04 missing arm","defeat",false,true,"OWNED_TRACKER"),
                new Case("RES07-T05 missing state",null,false,false,"BORROWED_OR_OBSERVED_TRACKER"),
                new Case("RES07-T06 closed","dash",true,false,"OWNED_TRACKER"),
                new Case("RES07-T07 fixture","walk",false,false,"ADVERSARIAL_TEST_FIXTURE"),
                new Case("RES07-T10 after replacement","walk",false,true,"OWNED_TRACKER"))
                .map(c -> DynamicTest.dynamicTest(c.id(),() -> {
                    var controller = new AnimationController();
                    Object original = new Object();
                    var previous = controller.registerOrGet(original,owner,null);
                    previous.overrideClip = "turn";
                    var first = report(1,"OWNED_TRACKER",false,previous,"turn");
                    controller.onTrackerClosed(original);
                    var next = c.managed() ? controller.registerOrGet(new Object(),owner,null) : null;
                    var second = report(2,c.category(),c.closed(),next,c.clip());
                    assertEquals("turn",value(first,"chest","clip"));
                    assertEquals(c.closed() || c.clip()==null ? "NOT_OBSERVED" : c.clip(),value(second,"chest","clip"));
                    assertEquals("NOT_OBSERVED",value(second,"arm_r","clip"));
                    assertEquals(c.category(),second.get("ownership"));
                    assertEquals(c.managed()?"NONE":"UNKNOWN",second.get("override"));
                    assertNotEquals(first.get("trackerIdentity"),second.get("trackerIdentity"));
                    assertNotEquals(first.get("trackerGeneration"),second.get("trackerGeneration"));
                }));
    }
}
