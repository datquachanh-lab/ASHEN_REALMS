package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.TowerPortal;
import com.ashenrealms.rpg.world.valthera.EternalCouncil.*;
import java.util.Map;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class CouncilGuideTest {
    private String page(Result r){return String.join("\n",CouncilGuide.lines(new Cycle("winter",2),r));}
    @Test void openAndTiedBallotShowAllLecterns(){
        var tally=Map.of(Ending.ETERNAL_SEAL,1,Ending.MORTAL_FREEDOM,1);
        String open=page(new Result(null,null,tally,null,false,false));
        for(var e:Ending.values()){
            assertEquals(e,Altar.at(TowerPortal.FINALE,e.altarX(),100,-12).choice());
            assertTrue(open.contains("X "+e.altarX()+" §f· "+e.title));
        }
        assertTrue(open.contains("Đang hòa") && open.contains("Shift"));
    }
    @Test void priorGenerationNeverGetsAnOfferOrPersonalChoice(){
        var view=new Result(null,null,Map.of(Ending.ETERNAL_SEAL,1),null,false,true);
        assertFalse(view.canVote());
        assertTrue(page(view).contains("Tài khoản đã bỏ phiếu"));
        assertFalse(page(view).contains("Shift") || page(view).contains("Phiếu của bạn"));
    }
    @Test void winnerClosesEvenForAbstainers(){
        var w=Ending.DIVINE_ASCENSION;
        var view=new Result(null,null,Map.of(w,2),w,false,false);
        assertFalse(view.canVote());
        assertTrue(page(view).contains(w.story));
        assertFalse(page(view).contains("Shift"));
        assertTrue(page(view).contains("/ashen tower"));
    }
}
