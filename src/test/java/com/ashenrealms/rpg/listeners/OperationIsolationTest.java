package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.items.WeaponCustody;
import com.ashenrealms.rpg.crafting.TransactionCoordinator.Operation;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class OperationIsolationTest {
    @Test void pendingBelongsOnlyToExactInvocation() {
        UUID owner=UUID.randomUUID(), tx=UUID.randomUUID(), id=UUID.randomUUID();
        var stack=new WeaponCustody(owner,1,8,7,id,"wpn_vanguard_greatsword",2);
        var change=new WeaponCustody.Change(tx,"TIER_UPGRADE",id+"/2",stack);
        var op=new Operation(owner,1,8,tx);
        var entry=new PaperWeapons.Pending(op,change);
        var map=new HashMap<UUID,PaperWeapons.Pending>();
        map.put(owner,entry);
        for(var stale:List.of(new Operation(owner,1,7,UUID.randomUUID()),
                new Operation(owner,1,7,tx),new Operation(owner,1,8,tx),new Operation(owner,2,8,tx))){
            assertNull(PaperWeapons.takePending(map,stale,1,8));
            assertSame(entry,map.get(owner));
            if(!op.equals(stale)) assertThrows(IllegalArgumentException.class,()->new PaperWeapons.Pending(stale,change));
        }
        assertNull(PaperWeapons.takePending(map,op,2,8));
        assertNull(PaperWeapons.takePending(map,op,1,9));
        assertSame(change,PaperWeapons.takePending(map,op,1,8));
        assertNull(PaperWeapons.takePending(map,op,1,8));
    }
}
