package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.database.ItemTransactionLedger.TxRecord;
import com.ashenrealms.rpg.database.ItemTransactionLedger.TxState;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class PendingCraftHintTest {
    final UUID owner=UUID.randomUUID(), craft=UUID.randomUUID(), other=UUID.randomUUID();

    TxRecord row(UUID id, String action, TxState state, String claim) throws Exception {
        String json="{\"templateId\":\"armor_ashen_helmet\"}";
        String hash=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                .digest(json.getBytes(StandardCharsets.UTF_8)));
        return new TxRecord(id,owner,action,json,hash,state,1,1,2,"recipe",claim);
    }

    @Test void onlyVerifiedAndAcknowledgedCraftsForSameOwnerAndLife() throws Exception {
        var rows=List.of(row(craft,"CRAFT_T1",TxState.COMMITTED_PENDING_DELIVERY,"claim"));
        var ids=List.of(craft);
        assertEquals(List.of("armor_ashen_helmet"),BlacksmithGui.confirmedCrafts(owner,2,rows,ids));
        assertTrue(BlacksmithGui.confirmedCrafts(owner,2,rows,List.of(other)).isEmpty());
        assertTrue(BlacksmithGui.confirmedCrafts(owner,3,rows,ids).isEmpty());
        assertTrue(BlacksmithGui.confirmedCrafts(other,2,rows,ids).isEmpty());
        assertTrue(BlacksmithGui.confirmedCrafts(owner,2,List.of(),ids).isEmpty());
    }

    @Test void noReplayUnclaimedOrNonCraftMessages() throws Exception {
        var rows=List.of(row(craft,"CRAFT_T1",TxState.DELIVERED,"claim"),
                row(craft,"CRAFT_T1",TxState.COMMITTED_PENDING_DELIVERY,null),
                row(other,"TIER_UPGRADE",TxState.COMMITTED_PENDING_DELIVERY,"claim"));
        assertTrue(BlacksmithGui.confirmedCrafts(owner,2,rows,List.of(craft,other)).isEmpty());
    }

    @Test void repeatedTemplateOnlyNeedsOneHint() throws Exception {
        var rows=List.of(row(craft,"CRAFT_T1",TxState.COMMITTED_PENDING_DELIVERY,"a"),
                row(other,"CRAFT_T1",TxState.COMMITTED_PENDING_DELIVERY,"b"));
        assertEquals(List.of("armor_ashen_helmet"),BlacksmithGui.confirmedCrafts(owner,2,rows,List.of(craft,other)));
    }
}
