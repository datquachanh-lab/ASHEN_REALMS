package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.crafting.CraftingConfigLoader;
import com.ashenrealms.rpg.items.Tier;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ValtheraForgeHintsTest {
    @Test void finalFusionIsNotTheLastEquipmentUpgrade() throws Exception {
        var config=CraftingConfigLoader.loadEnhancement(Path.of("src/main/resources/config/enhancement.yml"));
        for(var t:Tier.values())if(t.getValue()<6){
            assertEquals(1,ForgeSources.fusionAdvice(t,config).size());
            assertTrue(ForgeSources.stoneSource(t).contains("Tầng "+t.getValue()));
        }
        var hints=ForgeSources.fusionAdvice(Tier.T6,config);
        assertTrue(hints.getFirst().contains("Draconis")&&hints.getFirst().contains("Aetherion"));
        assertTrue(hints.get(1).contains("T7 chưa dùng"));
        assertTrue(hints.getLast().contains(config.findUpgradeRule(Tier.T6).orElseThrow().stoneCost()+" đá T6"));
        assertEquals("Chỉ ghép đá",ForgeSources.stoneSource(Tier.T7));
    }
}
