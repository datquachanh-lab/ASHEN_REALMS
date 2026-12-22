package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.AuctionManager.Lot;
import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.combat.SessionKey;
import com.ashenrealms.rpg.skills.SkillPorts.Life;
import java.util.*;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.listeners.PaperAuction.Intent.*;
import static org.junit.jupiter.api.Assertions.*;

class AuctionVisitTest {
    final PaperAuction market=new PaperAuction(null,null);
    final Member a=new Member(new SessionKey(UUID.randomUUID(),3),1);
    final Life start=new Life(a.session(),1,UUID.randomUUID());
    final Lot mine=new Lot(UUID.randomUUID(),a.id(),1,"stone_t3",2,150,1);
    final Lot other=new Lot(UUID.randomUUID(),UUID.randomUUID(),1,"stone_t2",3,60,2);

    @Test void staleSelectionCannotDisplaceANewerPosting(){
        assertTrue(market.publishPage(a,start,start,List.of(other)));
        var t=market.posting(a,mine,11);
        assertEquals(POST,t.intent());
        assertNull(market.select(a,other.id().toString(),12));
        assertSame(t,market.confirm(a,t.key().toString(),410));
        assertNull(market.confirm(a,t.key().toString(),410));
    }

    @Test void oldPageButtonCannotReplaceBuyOrReturn(){
        for(var lot:List.of(mine,other)){
            assertTrue(market.publishPage(a,start,start,List.of(lot)));
            var t=market.select(a,lot.id().toString(),1);
            assertEquals(lot==mine?RETURN:BUY,t.intent());
            assertNull(market.select(a,UUID.randomUUID().toString(),2));
            assertSame(t,market.confirm(a,t.key().toString(),3));
        }
    }

    @Test void leavingNexusRetiresBothPageAndConfirmation(){
        for(var lot:List.of(mine,other)){
            assertTrue(market.publishPage(a,start,start,List.of(lot)));
            var t=market.select(a,lot.id().toString(),10);
            market.quit(a.session());
            assertNull(market.select(a,lot.id().toString(),11));
            assertNull(market.confirm(a,t.key().toString(),11));
        }
        var post=market.posting(a,mine,12);
        market.quit(a.session());
        assertNull(market.confirm(a,post.key().toString(),13));
    }

    @Test void aLateCatalogueCannotReappearAfterRoundTripOrReplaceFreshPage(){
        var back=new Life(a.session(),3,start.world());
        market.quit(a.session());
        assertTrue(market.publishPage(a,back,back,List.of(mine)));
        assertFalse(market.publishPage(a,start,back,List.of(other)));
        assertFalse(market.publishPage(a,null,null,List.of(other)));
        assertNull(market.select(a,other.id().toString(),23));
        assertEquals(RETURN,market.select(a,mine.id().toString(),24).intent());
    }

    @Test void oldEpochCannotClearOrPopulateNewSession(){
        var fresh=new Member(new SessionKey(a.id(),4),2);
        var visit=new Life(fresh.session(),1,start.world());
        assertTrue(market.publishPage(fresh,visit,visit,List.of(other)));
        var t=market.select(fresh,other.id().toString(),100);
        market.quit(a.session());
        assertFalse(market.publishPage(fresh,start,start,List.of(mine)));
        assertNull(market.confirm(a,t.key().toString(),101));
        assertSame(t,market.confirm(fresh,t.key().toString(),101));
        assertThrows(IllegalArgumentException.class,()->market.posting(fresh,mine,102));
    }
}
