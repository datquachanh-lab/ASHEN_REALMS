package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.GuildManager.Member;
import com.ashenrealms.rpg.character.TradeManager.*;
import com.ashenrealms.rpg.combat.SessionKey;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class TradePreviewsTest {
    final Member seller=member(),buyer=member();
    final TradePreviews book=new TradePreviews();
    static Member member(){return new Member(new SessionKey(UUID.randomUUID(),1),1);}
    Agreement offer(int tick){
        return new Agreement(new Offer(UUID.randomUUID(),seller,buyer,new Leg("stone_t3",2),new Leg("gold",150),tick));
    }
    @Test void eitherVisitEndingVoidsBothSidesEvenWhenTheyReturnTogether(){
        for(var leaving:List.of(seller,buyer)){
            var a=offer(10);
            book.add(a);
            assertFalse(a.confirm(seller,a.offer().id(),11));
            assertSame(a,book.retire(leaving.session()));
            assertNull(book.get(buyer));assertNull(book.get(seller));
            assertNull(book.retire(leaving.session()));
            assertFalse(a.confirm(buyer,a.offer().id(),12));
            assertFalse(book.detach(a));
        }
    }
    @Test void lateQuitAndOldClicksDoNotCancelReplacement(){
        var first=offer(1);
        book.add(first);
        assertTrue(book.cancel(first));
        var next=offer(2);
        book.add(next);
        assertFalse(book.cancel(first));
        assertNull(book.retire(new SessionKey(seller.id(),2)));
        assertNull(book.get(new Member(seller.session(),2)));
        assertFalse(next.confirm(seller,first.offer().id(),3));
        assertFalse(next.confirm(buyer,next.offer().id(),4));
        assertTrue(next.confirm(seller,next.offer().id(),5));
    }
    @Test void expirationIsOncePerOfferAcrossTickWrap(){
        int now=Integer.MAX_VALUE-300;
        var a=offer(now);
        book.add(a);
        assertTrue(book.expire(now+599).isEmpty());
        assertEquals(List.of(a),book.expire(now+600));
        assertTrue(book.expire(now+601).isEmpty());
        assertNull(book.get(seller));assertNull(book.get(buyer));
    }
    @Test void submittedOfferIsBeyondPreviewCancellation(){
        var a=offer(10);
        book.add(a);
        assertFalse(a.confirm(seller,a.offer().id(),11));
        assertTrue(a.confirm(buyer,a.offer().id(),12));
        assertTrue(book.detach(a));
        assertFalse(book.detach(a));
        assertNull(book.retire(seller.session()));
        assertFalse(book.cancel(a));
        assertTrue(book.expire(610).isEmpty());
        assertTrue(a.confirm(buyer,a.offer().id(),12));
    }
    @Test void otherTradesSurviveAndBusyParticipantsCannotReplaceAnOffer(){
        var a=offer(10);
        var c=member();
        var d=member();
        var b=new Agreement(new Offer(UUID.randomUUID(),c,d,a.offer().give(),a.offer().receive(),100));
        book.add(a);book.add(b);
        assertThrows(IllegalStateException.class,()->book.add(offer(40)));
        assertEquals(List.of(a),book.expire(610));
        assertSame(b,book.get(c));assertSame(b,book.get(d));
    }
}
