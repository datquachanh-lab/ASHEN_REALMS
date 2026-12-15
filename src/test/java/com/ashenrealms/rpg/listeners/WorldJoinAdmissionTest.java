package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.CombatMailbox;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.*;

final class WorldJoinAdmissionTest {
    private final SkillLives lives=new SkillLives();
    private final SessionKey connection=new SessionKey(UUID.randomUUID(),1);
    private final Life original=lives.startLoad(lives.begin(connection,UUID.randomUUID()));

    private Life change(Life source,UUID world) {
        lives.retire(source,true);
        assertFalse(lives.valid(source));
        assertNull(lives.loadTarget(original));
        return lives.begin(source.session(),world);
    }
    @Test void onlyConnectionLoadFollowsTheDestinationAcrossMultipleWorlds() {
        var queue=new CombatMailbox();
        lives.post(queue,original,()->fail("old skill callback"));
        Life next=change(original,UUID.randomUUID());
        assertTrue(lives.loading(next));
        assertSame(next,lives.loadTarget(original));
        assertFalse(lives.finishLoad(original,original));
        lives.post(queue,next,()->fail("intermediate callback"));
        Life back=change(next,original.world());
        queue.drain();
        assertNotEquals(original,back);
        assertFalse(lives.finishLoad(next,back));
        assertTrue(lives.finishLoad(original,back));
        assertFalse(lives.finishLoad(original,back));
        assertFalse(lives.loading(back));
        assertTrue(lives.valid(back));
    }
    @Test void quitAndRejoinRejectOldCompletionEvenAfterReturnToSameWorld() {
        Life away=change(original,UUID.randomUUID());
        lives.retire(away);
        SessionKey next=new SessionKey(connection.uuid(),2);
        Life fresh=lives.startLoad(lives.begin(next,original.world()));
        lives.retire(away);
        assertNull(lives.loadTarget(original));
        assertFalse(lives.finishLoad(original,fresh));
        assertTrue(lives.loading(fresh));
        assertTrue(lives.finishLoad(fresh,fresh));
    }
    @Test void sameConnectionDeathCannotTransferATicketToRespawn() {
        lives.retire(original);
        Life respawn=lives.begin(connection,UUID.randomUUID());
        assertFalse(lives.loading(respawn));
        assertNull(lives.loadTarget(original));
        assertFalse(lives.finishLoad(original,respawn));
    }
    @Test void onlyOriginalTicketCanCompleteLoad() {
        var copy=new Life(original.session(),original.generation(),original.world());
        assertEquals(original,copy);
        assertFalse(lives.finishLoad(copy,original));
        assertTrue(lives.finishLoad(original,original));
    }
    @ParameterizedTest @ValueSource(booleans={false,true})
    void loadLockSurvivesPublicationOfResourcesAndWorldChange(boolean custody) {
        Life live=change(original,UUID.randomUUID());
        assertFalse(SkillLives.canPublish(lives.loading(live),custody,true,true));
        assertFalse(SkillLives.canPublish(lives.loading(live),false,true,true));
        assertTrue(lives.finishLoad(original,live));
        assertFalse(SkillLives.canPublish(lives.loading(live),true,true,true));
        assertFalse(SkillLives.canPublish(lives.loading(live),false,false,true));
        assertFalse(SkillLives.canPublish(lives.loading(live),false,true,false));
        assertTrue(SkillLives.canPublish(lives.loading(live),false,true,true));
    }
    @Test void epochReplacementDuringTransferCannotAdoptLoad() {
        lives.retire(original,true);
        Life other=lives.begin(new SessionKey(connection.uuid(),2),original.world());
        assertNull(lives.loadTarget(original));
        assertFalse(lives.finishLoad(original,other));
    }
}
