package com.ashenrealms.rpg.character.recovery;

import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.character.recovery.RecoveryFormat.Log;

class ArlsMatrixTest extends CompactionCases {
    ArlsMatrixTest() { super(Log.LEDGER); }

    @Test void t38_a1_badHeaders() throws Exception {
        badHeaders();
    }

    @Test void t38_a2_allocationGate() throws Exception {
        allocationGate();
    }

    @Test void t38_a3_stageAbort() throws Exception {
        stageAbort();
        staleBackup();
        stageAmbiguous();
    }

    @Test void t38_b1_phaseTwoAbort() throws Exception {
        phaseTwoAbort(false);
        phaseTwoAbort(true);
    }

    @Test void t38_b2_restore() throws Exception {
        restore(1,false);
        restore(2,false);
    }

    @Test void t38_b3_restore() throws Exception {
        restore(2,true);
    }

    @Test void t38_c1_promoteNew() throws Exception {
        promoteNew();
    }

    @Test void t38_c2_rollbackBoundaries() throws Exception {
        rollbackBoundaries();
    }

    @Test void t38_c3a_published() throws Exception {
        published(true);
    }

    @Test void t38_c3b_published() throws Exception {
        published(false);
    }

    @Test void t38_d1_retention() throws Exception {
        retention();
    }

    @Test void t38_d2_terminalDamage() throws Exception {
        terminalDamage();
    }

    @Test void t38_d3a_quarantineCollision() throws Exception {
        quarantineCollision();
    }

    @Test void t38_d3b_quarantineDedup() throws Exception {
        quarantineDedup();
    }

    @Test void t38_e1_sameState() throws Exception {
        sameState();
    }

    @Test void t38_e2_previousFallback() throws Exception {
        previousFallback();
    }

    @Test void t38_e3_competingStates() throws Exception {
        competingStates();
    }

    @Test void t38_e4_previousIntegrity() throws Exception {
        previousIntegrity();
    }
}
