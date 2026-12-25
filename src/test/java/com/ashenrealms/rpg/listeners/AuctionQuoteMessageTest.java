package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.character.AuctionManager.*;
import java.util.UUID;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import static com.ashenrealms.rpg.listeners.PaperAuction.Intent.*;
import static com.ashenrealms.rpg.character.AuctionManager.QuoteState.*;
import static org.junit.jupiter.api.Assertions.*;

class AuctionQuoteMessageTest {
    final Lot lot=new Lot(UUID.randomUUID(),UUID.randomUUID(),1,"stone_t3",3,120,1);
    String text(PaperAuction.Intent kind,Quote quote){
        var codec=GsonComponentSerializer.gson();
        var json=codec.serialize(PaperAuction.estimate(kind,lot,quote));
        assertFalse(json.contains("run_command"));
        return PlainTextComponentSerializer.plainText().serialize(codec.deserialize(json));
    }
    @Test void showPersonalBalancesOnly(){
        var buy=text(BUY,new Quote(READY,150,0));
        assertTrue(buy.contains("150 → 30") && buy.contains("stone_t3 0 → 3"));
        var post=text(POST,new Quote(READY,0,10));
        assertTrue(post.contains("10 → 7") && post.contains("khi bán được"));
        var withdraw=text(RETURN,new Quote(READY,0,7));
        assertTrue(withdraw.contains("7 → 10") && withdraw.contains("Vàng giữ nguyên"));
    }
    @Test void shortagesAreExact(){
        assertTrue(text(BUY,new Quote(SHORT_GOLD,110,0)).contains("Thiếu 10 vàng"));
        assertTrue(text(POST,new Quote(SHORT_STOCK,0,2)).contains("Thiếu 1 stone_t3"));
        for(var state:QuoteState.values())if(state!=READY)
            assertFalse(text(BUY,new Quote(state,0,0)).contains("→"));
    }
}
