package com.ashenrealms.rpg.listeners;

import com.ashenrealms.rpg.world.valthera.BossFragments;
import com.ashenrealms.rpg.world.valthera.BossFragments.View;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.serializer.gson.GsonComponentSerializer;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class HuntKeyBoardTest {
    private static void collect(Component c,List<String> commands){
        var click=c.clickEvent();
        if(click!=null){
            assertEquals(ClickEvent.Action.RUN_COMMAND,click.action());
            commands.add(click.value());
        }
        c.children().forEach(child->collect(child,commands));
    }
    private static List<String> links(List<Component> lines){
        var result=new ArrayList<String>();
        var codec=GsonComponentSerializer.gson();
        for(var c:lines)collect(codec.deserialize(codec.serialize(c)),result);
        return result;
    }
    private static String text(Component c){return PlainTextComponentSerializer.plainText().serialize(c);}
    @Test void missingPartsRequireDistinctTypesEvenWithExcessStock(){
        var view=new View(3,Set.of(2),Map.of("key_3_1",20L,"key_3_3",1L,"key_4_4",2L,
                "summon_3_1",1L,"summon_3_2",9L,"summon_3_3",3L),"");
        var lines=HuntKeyBoard.bindingLines(view,i->"boss"+i,false);
        assertTrue(text(lines.get(1)).contains("thiếu 2"));
        assertTrue(text(lines.get(2)).contains("đã mở"));
        assertTrue(text(lines.get(5)).contains("Thiếu phần B2, B4"));
        assertEquals(List.of("/ashen hunt bind 3 3","/ashen quest"),links(lines));
    }
    @Test void marketHasExactlyNineReadOnlySearchesAndOneWalletLinkPerFloor(){
        for(int f=1;f<=7;f++){
            var view=new View(f,Set.of(0,1,2,3,4),Map.of("chest_"+f,1L),"");
            var cmds=links(HuntKeyBoard.lines(view,i->"boss"+i,true));
            assertEquals(10,cmds.size());
            for(int i=1;i<=4;i++){
                assertTrue(cmds.contains("/ah find "+BossFragments.key(f,i)));
                assertTrue(cmds.contains("/ah find "+BossFragments.shard(f,i)));
            }
            assertTrue(cmds.contains("/ah find chest_"+f));
            assertTrue(cmds.contains("/ah wallet"));
            assertEquals(List.of("/ashen hunt open "+f,"/ashen quest"),links(HuntKeyBoard.bindingLines(view,i->"boss"+i,false)));
        }
    }
    @Test void fullKeyCanOnlyBeBoundOnceAndOnlyOnTheNamedFloor(){
        for(int f=1;f<=7;f++){
            var assets=new HashMap<String,Long>();
            for(int i=1;i<=4;i++)assets.put(BossFragments.key(f,i),1L);
            var view=new View(f,Set.of(),assets,"");
            assertEquals(List.of("/ashen hunt bind boss "+f,"/ashen quest"),links(HuntKeyBoard.bindingLines(view,i->"boss"+i,false)));
            assertFalse(links(HuntKeyBoard.lines(view,i->"boss"+i,true)).stream().anyMatch(cmd->cmd.startsWith("/ashen")));
        }
    }
    @Test void onlyPositiveCheckIndicatesReadiness(){
        assertTrue(text(HuntKeyBoard.quest(true)).startsWith("Đủ điều kiện"));
        assertFalse(text(HuntKeyBoard.quest(false)).startsWith("Đủ điều kiện"));
        assertTrue(text(HuntKeyBoard.quest(null)).startsWith("Chưa xác minh"));
        assertEquals(List.of("/ashen quest"),links(List.of(HuntKeyBoard.quest(false))));
    }
    @Test void floorAliasesAreSearchOnly(){
        assertEquals(7,MarketSuggestions.auction(new String[]{"find","T"}).size());
        assertTrue(MarketSuggestions.auction(new String[]{"sell","T"}).isEmpty());
        assertTrue(MarketSuggestions.trade(new String[]{"Dawn","t1"},List.of()).isEmpty());
    }
    @Test void openArenaRejectsOldClicksEvenWithFullStock(){
        for(int code=0;code<=4;code++)assertFalse(HuntKeyBoard.walletAction(code));
        assertTrue(HuntKeyBoard.walletAction(-1));
        assertTrue(HuntKeyBoard.walletAction(5));
        for(int f=1;f<=7;f++){
            var stock=new HashMap<String,Long>();
            for(int i=1;i<=4;i++){
                stock.put(BossFragments.key(f,i),1L);
                stock.put(BossFragments.shard(f,i),3L);
            }
            var lines=HuntKeyBoard.lines(new View(f,Set.of(),stock,""),i->"boss"+i,false);
            assertEquals(List.of("/ashen quest"),links(lines));
            assertTrue(text(lines.get(1)).contains("Mảnh ×3 Chìa ×1"));
            assertTrue(text(lines.get(5)).contains("bước 4"));
            assertTrue(GsonComponentSerializer.gson().serialize(lines.get(0)).contains("30% / 55%"));
        }
    }
}
