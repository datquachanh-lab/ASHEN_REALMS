package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.GuardianTrial.Contribution;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraGuardianHudTest {
    @Test void fractionalCreditDoesNotRoundUpToThreshold(){
        assertEquals("Đóng góp 53/54 · Còn 1 · Hỗ trợ chờ <1",
                GuardianContributionHud.title(new Contribution(53.9999,0.8,54)));
        assertEquals("Đủ đóng góp · Ở lại trong sân",
                GuardianContributionHud.title(new Contribution(54,0,54)));
    }
}
