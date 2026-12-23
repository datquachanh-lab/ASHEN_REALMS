package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.database.CraftingBalances;
import org.junit.jupiter.api.Test;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.*;

class ForgeWindowsTest {
    private final UUID id = UUID.randomUUID();
    // Equal values deliberately model distinct CraftPlayer objects for one UUID.
    private record Peer(UUID id) {}
    private final Peer old = new Peer(id), current = new Peer(id);
    private final Object a = new String("forge"), b = new String("forge");
    private final ForgeWindows<Peer,Object> windows = new ForgeWindows<>();
    private final BlacksmithGui.SessionState first = new BlacksmithGui.SessionState();
    private final BlacksmithGui.SessionState second = new BlacksmithGui.SessionState();

    @Test void oldCloseAndFeedbackCannotReplaceNewWindow() {
        windows.opened(id,old,a,first);
        var action = UUID.randomUUID();
        first.beginAction(action);
        windows.opened(id,old,b,second);
        windows.close(id,old,a);
        assertNull(windows.visible(id,old,a));
        assertSame(second,windows.visible(id,old,b));
        assertFalse(first.acceptFeedback(windows.visible(id,old,b),action));
        windows.close(id,old,b);
        assertFalse(windows.active(id));
        assertNull(windows.visible(id,old,b));
    }

    @Test void reconnectSupersedesBothMenuAndCostWithoutTrustingUuidEquality() {
        assertEquals(current,old);
        windows.opened(id,old,a,first);
        Object expired = windows.requestCost(id,old);
        windows.opened(id,current,b,second);
        Object live = windows.requestCost(id,current);
        assertNotNull(live);
        windows.close(id,old,b);
        windows.quit(id,old);
        assertFalse(windows.finishCost(id,old,expired));
        assertFalse(windows.finishCost(id,current,expired));
        assertNull(windows.requestCost(id,current));
        assertTrue(windows.finishCost(id,current,live));
        assertFalse(windows.finishCost(id,current,live));
        assertNull(windows.visible(id,old,b));
        assertSame(second,windows.visible(id,current,b));
        Object pending = windows.requestCost(id,current);
        windows.quit(id,current);
        assertFalse(windows.active(id));
        assertFalse(windows.finishCost(id,current,pending));
    }

    @Test void sameSelectionStillRequiresNewReadIdentity() {
        first.setSelectedRecipeId("r");
        var x = first.startPriceRead();
        assertTrue(first.finishPriceRead(x,new CraftingBalances(10,0,0)));
        var y = first.startPriceRead();
        assertNotNull(y);
        assertNotSame(x,y);
        assertFalse(first.finishPriceRead(x,null));
        assertTrue(first.finishPriceRead(y,new CraftingBalances(20,1,1)));
    }

    @Test void closeDoesNotCancelIndependentChatQuoteOrOtherPlayer() {
        var other = UUID.randomUUID();
        var peer = new Peer(other);
        windows.opened(id,current,a,first);
        windows.opened(other,peer,b,second);
        Object token = windows.requestCost(id,current);
        windows.close(id,current,a);
        assertTrue(windows.finishCost(id,current,token));
        windows.quit(id,current);
        assertSame(second,windows.visible(other,peer,b));
    }
}
