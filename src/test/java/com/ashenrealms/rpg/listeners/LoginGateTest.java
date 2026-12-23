package com.ashenrealms.rpg.listeners;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
import static com.ashenrealms.rpg.listeners.LoginGate.Action.*;

class LoginGateTest {
    private final LoginGate<String> gate=new LoginGate<>();
    private final String a=new String("same"),b=new String("same");

    @Test void lossDuringLoadCannotResumeEvenIfApiReturnsTrueNextTick(){
        gate.join(a);
        assertFalse(gate.permit(a,()->fail("premature verification"),()->fail("not admitted")));
        gate.signal(a);
        assertEquals(OPEN,gate.check(a,true,true,true));
        assertTrue(gate.permit(a,()->true,()->fail("still verified")));
        var revoked=new java.util.concurrent.atomic.AtomicInteger();
        assertFalse(gate.permit(a,()->false,revoked::incrementAndGet));
        gate.signal(a);
        assertEquals(WAIT,gate.check(a,true,true,true));
        assertFalse(gate.permit(a,()->true,revoked::incrementAndGet));
        assertEquals(1,revoked.get());
    }

    @Test void logoutWhileVerifyingCannotPublishOrCloseTwice(){
        gate.join(a);
        gate.signal(a);
        assertEquals(OPEN,gate.check(a,true,true,true));
        assertFalse(gate.permit(a,()->gate.retire(a),()->fail("already retired")));
        assertFalse(gate.open(a));
    }

    @Test void cachedApiFlagAloneCannotAdmit(){
        gate.join(a);
        for(int i=0;i<400;i++)assertEquals(WAIT,gate.check(a,true,true,true));
        assertFalse(gate.open(a));
    }
    @Test void signalAloneCannotAdmitAndDuplicatesOpenOnlyOnce(){
        gate.join(a);
        gate.signal(a);
        assertEquals(WAIT,gate.check(a,true,true,false));
        assertEquals(OPEN,gate.check(a,true,true,true));
        gate.join(a);
        gate.signal(a);
        assertEquals(KEEP,gate.check(a,true,true,true));
        assertTrue(gate.open(a));
    }
    @Test void retiredConnectionCannotAdmitOrRevokeReplacement(){
        gate.join(a);
        gate.retire(a);
        gate.join(b);
        gate.signal(a);
        assertEquals(WAIT,gate.check(b,true,true,true));
        gate.signal(b);
        assertEquals(OPEN,gate.check(b,true,true,true));
        assertFalse(gate.retire(a));
        assertTrue(gate.open(b));
    }
    @Test void sessionLossRequiresFreshConnection(){
        gate.join(a);
        gate.signal(a);
        assertEquals(OPEN,gate.check(a,true,true,true));
        assertEquals(REVOKE,gate.check(a,true,true,false));
        gate.signal(a);
        assertEquals(WAIT,gate.check(a,true,true,true));
        assertTrue(gate.connections().isEmpty());
    }
    @Test void staleConnectionOrDisabledProviderNeverOpens(){
        gate.join(a);
        gate.join(b);
        gate.signal(a);
        gate.signal(b);
        assertEquals(REVOKE,gate.check(a,false,true,true));
        assertEquals(REVOKE,gate.check(b,true,false,true));
        assertTrue(gate.connections().isEmpty());
    }
}
