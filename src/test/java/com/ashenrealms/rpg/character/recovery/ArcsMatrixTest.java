package com.ashenrealms.rpg.character.recovery;

import org.junit.jupiter.api.Test;
import java.nio.file.Files;
import java.util.UUID;
import static com.ashenrealms.rpg.character.recovery.RecoveryFormat.Log;

class ArcsMatrixTest extends CompactionCases {
    ArcsMatrixTest() { super(Log.CHARACTER); }

    @Test void t34_a1_badHeaders() throws Exception {
        badHeaders();
    }

    @Test void t34_a2_allocationGate() throws Exception {
        allocationGate();
    }

    @Test void t34_a3_stageAbort() throws Exception {
        stageAbort();
    }

    @Test void t34_b1_restore() throws Exception {
        restore(1,false);
    }

    @Test void t34_b2_stageAmbiguous() throws Exception {
        stageAmbiguous();
    }

    @Test void t34_b3_phaseTwoAbort() throws Exception {
        phaseTwoAbort(true);
    }

    @Test void t34_c1_promoteNew() throws Exception {
        promoteNew();
    }

    @Test void t34_c2_rollbackBoundaries() throws Exception {
        rollbackBoundaries();
    }

    @Test void t34_c3a_published() throws Exception {
        published(true);
    }

    @Test void t34_c3b_published() throws Exception {
        published(false);
    }

    @Test void t34_d1_retention() throws Exception {
        retention();
    }

    @Test void t34_d2_terminalDamage() throws Exception {
        terminalDamage();
    }

    @Test void t34_d3a_quarantineCollision() throws Exception {
        quarantineCollision();
    }

    @Test void t34_d3b_quarantineDedup() throws Exception {
        quarantineDedup();
    }

    @Test void t34_e1_sameState() throws Exception {
        sameState();
    }

    @Test void t34_e2_previousFallback() throws Exception {
        previousFallback();
    }

    @Test void t34_e3_competingStates() throws Exception {
        competingStates();
    }

    @Test void t34_e4_previousIntegrity() throws Exception {
        previousIntegrity();
    }

    @Test void t34_f1_phaseTwoAbort() throws Exception {
        phaseTwoAbort(false);
    }

    @Test void t34_f2_restore() throws Exception {
        restore(2,false);
        restore(2,true);
    }

    @Test void t34_f3_staleBackup() throws Exception {
        staleBackup();
    }

    @Test void t34_f4_scenario() throws Exception {
        scenario(2,3);
        Files.write(files.backup,source);
        Files.write(files.main,file(log,3,UUID.randomUUID(),entry(log,2)));
        unprovable();
    }
}
