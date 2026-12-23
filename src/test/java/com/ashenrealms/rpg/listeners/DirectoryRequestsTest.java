package com.ashenrealms.rpg.listeners;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class DirectoryRequestsTest {
    @Test void openingHuntAllowsImmediateWalletButNotReadSpam(){
        var q=new DirectoryRequests<String>();
        assertTrue(q.board("A",0));
        assertFalse(q.board("A",1));
        assertTrue(q.read("A",1));
        assertTrue(q.current("A",1));
        assertFalse(q.read("A",2_000_000_000L));
        assertFalse(q.board("A",2_000_000_000L));
        assertTrue(q.current("A",1));
        assertTrue(q.read("A",2_000_000_001L));
        assertFalse(q.current("A",1));
    }
    @Test void switchingToBoardInvalidatesLateReplyAndRetiringLifeClearsBothClocks(){
        var q=new DirectoryRequests<String>();
        assertTrue(q.read("A",20));
        assertTrue(q.board("A",2_000_000_020L));
        assertFalse(q.current("A",20));
        assertTrue(q.read("A",2_000_000_021L));
        assertTrue(q.read("B",2_000_000_021L));
        q.remove("A");
        assertFalse(q.current("A",2_000_000_021L));
        assertTrue(q.current("B",2_000_000_021L));
        assertTrue(q.board("A",2_000_000_022L));
        q.clear();
        assertFalse(q.current("B",2_000_000_021L));
        assertTrue(q.board("A",2_000_000_023L));
    }
}
