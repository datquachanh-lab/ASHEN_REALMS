package com.ashenrealms.rpg.resources;

import java.nio.file.Path;
import java.util.UUID;
import java.util.logging.Logger;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

class GenerationResourceTest {
    @Test void originalGenerationSurvivesRecoveryAndLegacyStaysUnbound(@TempDir Path dir) throws Exception {
        var log=new ResourceRecoveryLog(dir.resolve("test.log"),Logger.getAnonymousLogger());
        var old=new StoredResources(UUID.randomUUID(),1,2,3,4,567);
        assertTrue(log.recordFailure("SHUTDOWN_FAILURE",old,1,1,1,"legacy"));
        assertTrue(log.recordFailure("SHUTDOWN_FAILURE",old.forGeneration(7),2,1,1,"test"));
        var rows=log.shutdownSnapshots();
        assertEquals(0,rows.get(0).generation());
        assertEquals(7,rows.get(1).generation());
        assertThrows(IllegalArgumentException.class,()->rows.get(1).forGeneration(8));
    }
}
