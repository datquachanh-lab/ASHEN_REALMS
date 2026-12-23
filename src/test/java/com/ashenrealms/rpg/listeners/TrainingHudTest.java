package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import org.bukkit.boss.BarColor;
import org.junit.jupiter.api.Test;
import java.util.UUID;
import static com.ashenrealms.rpg.listeners.ValtheraTraining.Progress.*;
import static com.ashenrealms.rpg.listeners.ValtheraTraining.Step.*;
import static org.junit.jupiter.api.Assertions.*;

class TrainingHudTest {
    private final Life life = new Life(new SessionKey(UUID.randomUUID(),1),1,UUID.randomUUID());
    private final ValtheraTraining training = new ValtheraTraining();

    @Test void safeStartDoesNotConsumeIntroOrAlterTask() {
        var frame=TrainingHud.frame(training.progress(life,1),true,true);
        assertTrue(frame.title().contains("/ashen hunt"));
        assertEquals(0,frame.progress());
        assertEquals(ValtheraTraining.Result.STARTED,training.advance(life,1,INTRO));
        assertTrue(TrainingHud.frame(START,false,false).title().contains("túi"));
        assertEquals(START,training.progress(life,1));
    }

    @Test void bothOrdersAndFailedSaveStayDistinct() {
        for(var first : new ValtheraTraining.Step[]{BLADE,DODGE}){
            training.advance(life,1,first);
            var state=training.progress(life,1);
            assertEquals(first==BLADE?NEED_DODGE:NEED_BLADE,state);
            assertEquals(.5,TrainingHud.frame(state,false,true).progress());
            assertTrue(TrainingHud.frame(state,false,true).title().contains(first==BLADE?"né":"Nhấp trái"));
            training.advance(life,1,first==BLADE?DODGE:BLADE);
            assertEquals(VERIFYING,training.progress(life,1));
            assertEquals(1,TrainingHud.frame(VERIFYING,true,false).progress());
            training.unconfirmed(life,2);
            assertEquals(VERIFYING,training.progress(life,1));
            training.unconfirmed(life,1);
            assertEquals(UNCONFIRMED,training.progress(life,1));
            assertEquals(BarColor.RED,TrainingHud.frame(UNCONFIRMED,false,false).color());
            assertEquals(ValtheraTraining.Result.NONE,training.advance(life,1,first));
            training.retire(life);
        }
    }

    @Test void lateNoticeCannotRestoreOldProgress() {
        training.advance(life,1,BLADE);
        assertNull(TrainingHud.frame(training.progress(life,2),true,true));
        assertNull(training.progress(life,0));
        assertEquals(START,training.progress(new Life(life.session(),2,life.world()),1));
        training.retire(life);
        training.unconfirmed(life,1);
        assertEquals(START,training.progress(life,1));
    }
}
