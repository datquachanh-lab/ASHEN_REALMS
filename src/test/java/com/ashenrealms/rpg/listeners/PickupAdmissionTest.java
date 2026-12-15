package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.resources.ResourceManager;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class PickupAdmissionTest {
    private final UUID id=UUID.randomUUID();
    private final ResourceManager.Custody gate=new ResourceManager.Custody(id,1,3,42);
    private boolean valid=true;
    private final PaperWeapons.Join join=new PaperWeapons.Join(gate,()->valid,()->fail(),()->fail());

    @Test void onlyTheOriginalUnexpiredAdmissionCanResume() {
        assertTrue(join.canResume(join,id,1,3,false));
        assertFalse(join.canResume(join,id,1,3,true));
        assertFalse(join.canResume(null,id,1,3,false));
        assertFalse(join.canResume(new PaperWeapons.Join(gate,join.valid(),join.admit(),join.deny()),id,1,3,false));
        valid=false;
        assertFalse(join.canResume(join,id,1,3,false));
    }

    @Test void noForeignGenerationOrSession() {
        assertFalse(join.canResume(join,UUID.randomUUID(),1,3,false));
        assertFalse(join.canResume(join,id,2,3,false));
        assertFalse(join.canResume(join,id,1,4,false));
    }

    @Test void storageExcludesSkillsArmorAndOffhandEvenWhenFull() {
        assertEquals(9,PaperAssetResolver.emptyStorage(i->true));
        assertEquals(35,PaperAssetResolver.emptyStorage(i->i==35 || i==7));
        assertEquals(8,PaperAssetResolver.emptyStorage(i->i==8));
        assertEquals(-1,PaperAssetResolver.emptyStorage(i->i<7 || i>=36));
    }
}
