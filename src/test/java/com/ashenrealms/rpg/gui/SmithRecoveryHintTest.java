package com.ashenrealms.rpg.gui;

import com.ashenrealms.rpg.crafting.*;
import com.ashenrealms.rpg.crafting.TransactionCoordinator.*;
import com.ashenrealms.rpg.items.*;
import java.nio.file.Path;
import java.util.*;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class SmithRecoveryHintTest {
    SmithRecoveryHintTest() throws java.io.IOException {}
    private final Path dir=Path.of("src/main/resources/config");
    private final ItemRegistry items=ItemConfigLoader.loadFromPaths(dir.resolve("items.yml"),dir.resolve("runes.yml"));
    private final EnhancementConfig config=CraftingConfigLoader.loadEnhancement(dir.resolve("enhancement.yml"));
    private final UUID owner=UUID.randomUUID(), request=UUID.randomUUID();
    private final ItemInstance item=ItemInstance.createNew(UUID.randomUUID(),owner,
            items.requireTemplate("wpn_vanguard_greatsword"),Rarity.COMMON).issuedFor(1);

    private TxOutcome tx(ItemInstance after){
        return new TxOutcome(request,TxStatus.COMMITTED_DELIVERED,null,null,after,"");
    }
    private Optional<Component> hint(ItemInstance before,TxOutcome result,boolean nexus){
        return BlacksmithGui.upgradeMissHint(request,owner,1,before,result,config,items,nexus);
    }
    @Test void quotesNextAttemptAndOnlyReadCommandsForAllUpgrades(){
        for(int n=1;n<=6;n++){
            var before=item.withTier(Tier.fromValue(n));
            var rule=config.findUpgradeRule(before.tier()).orElseThrow();
            for(boolean nexus:List.of(true,false)){
                var line=hint(before,tx(before.withNextRevision()),nexus).orElseThrow();
                var text=PlainTextComponentSerializer.plainText().serialize(line);
                assertTrue(text.contains(rule.goldCost()+" vàng và "+rule.stoneCost()+" đá T"+n));
                assertNull(line.clickEvent());
                assertEquals(nexus?2:1,line.children().size());
                assertEquals(ClickEvent.runCommand("/ashen hunt stone_t"+n),line.children().getFirst().clickEvent());
                if(nexus)assertEquals(ClickEvent.runCommand("/ah find stone_t"+n),line.children().getLast().clickEvent());
            }
        }
    }
    @Test void noHintOnUnconfirmedOrUnrelatedOperations(){
        var after=item.withNextRevision();
        for(var status:TxStatus.values()){
            if(status!=TxStatus.COMMITTED_DELIVERED)
                assertTrue(hint(item,new TxOutcome(request,status,null,null,after,""),true).isEmpty());
        }
        assertTrue(hint(item,null,true).isEmpty());
        assertTrue(hint(item,new TxOutcome(UUID.randomUUID(),TxStatus.COMMITTED_DELIVERED,null,null,after,""),true).isEmpty());
        assertTrue(hint(item,tx(null),true).isEmpty());
        assertTrue(hint(item,tx(after.withTier(Tier.T2)),true).isEmpty());
        assertTrue(hint(item,tx(after.withNextRevision()),true).isEmpty());
        assertTrue(hint(item,tx(after.withOwner(UUID.randomUUID())),true).isEmpty());
        assertTrue(BlacksmithGui.upgradeMissHint(request,owner,2,item,tx(after),config,items,true).isEmpty());
        assertTrue(BlacksmithGui.upgradeMissHint(request,UUID.randomUUID(),1,item,tx(after),config,items,true).isEmpty());
        var max=item.withTier(Tier.T7);
        assertTrue(hint(max,tx(max.withNextRevision()),true).isEmpty());
    }
}
