package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class CouncilVisitTest {
    private final SkillLives lives=new SkillLives();
    private final SessionKey session=new SessionKey(UUID.randomUUID(),15);
    private final UUID world=UUID.randomUUID();
    private final Altar choice=new Altar(null,Ending.MORTAL_FREEDOM);

    @Test void sameWorldAndConnectionAfterRoundTripDoNotRestoreOffer(){
        var first=lives.begin(session,world);
        var offer=new ValtheraGivers.Offer(choice,7,first,100);
        lives.retire(first,true);
        var hub=lives.begin(session,UUID.randomUUID());
        assertFalse(offer.accepts(choice,7,hub,101));
        lives.retire(hub,true);
        var back=lives.begin(session,world);
        assertEquals(first.session(),back.session());
        assertEquals(first.world(),back.world());
        assertNotEquals(first,back);
        assertFalse(offer.accepts(choice,7,back,110));
        assertTrue(new ValtheraGivers.Offer(choice,7,back,111).accepts(choice,7,back,112));
    }

    @Test void deathReconnectAndDifferentAltarInvalidateFactionConfirmation(){
        var visit=lives.begin(session,world);
        var oath=new Altar(Faction.VEILED_ORDER,null);
        var offer=new ValtheraGivers.Offer(oath,7,visit,100);
        assertFalse(offer.accepts(choice,7,visit,101));
        assertFalse(offer.accepts(new Altar(Faction.DRAGON_THRONE,null),7,visit,101));
        assertFalse(offer.accepts(oath,8,visit,101));
        lives.retire(visit);
        assertFalse(offer.accepts(oath,7,lives.begin(session,world),103));
        assertFalse(offer.accepts(oath,7,lives.begin(new SessionKey(session.uuid(),16),world),104));
        assertFalse(offer.accepts(oath,7,null,104));
    }

    @Test void deadlineStillHoldsAcrossTickWrap(){
        var visit=lives.begin(session,world);
        int start=Integer.MAX_VALUE-3;
        var offer=new ValtheraGivers.Offer(choice,9,visit,start);
        assertTrue(offer.accepts(choice,9,visit,start+200));
        assertFalse(offer.accepts(choice,9,visit,start+201));
        assertFalse(offer.accepts(choice,9,visit,start-1));
    }
}
