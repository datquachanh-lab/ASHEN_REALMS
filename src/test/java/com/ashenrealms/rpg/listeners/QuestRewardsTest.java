package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.ValtheraJournal.RewardHistory;
import com.ashenrealms.rpg.world.valthera.ValtheraQuests.Reward;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class QuestRewardsTest {
    @Test void displayUsesExactAmountsAndOnlyGrantedProofs(){
        var r=new Reward("test",921,Map.of("stone_t6",3,"stone_t2",1),Set.of("celestial_sigil"));
        var s=QuestRewards.describe(7,r);
        assertTrue(s.contains("+921 vàng") && s.contains("+3 đá T6") && s.contains("+1 đá T2"));
        assertTrue(s.contains("Celestial Sigil"));
        assertFalse(s.contains("Ấn") || s.contains("Chìa khóa"));
        var history=List.of(new RewardHistory(7,List.of(r,r)));
        assertTrue(QuestRewards.lines(0,history).get(1).contains("1842 vàng"));
        assertTrue(QuestRewards.lines(7,history).get(3).contains("Bước 2"));
    }
    @Test void emptyAndDisabledAreDistinct(){
        assertTrue(QuestRewards.lines(1,List.of(new RewardHistory(1,List.of()))).getLast().contains("Chưa có"));
        assertTrue(QuestRewards.lines(1,List.of()).getFirst().contains("chưa mở"));
    }
}
